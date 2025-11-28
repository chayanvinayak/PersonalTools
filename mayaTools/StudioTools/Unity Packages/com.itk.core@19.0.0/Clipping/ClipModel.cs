using UnityEngine;
using System;
using System.Collections.Generic;
using UnityEditor;
using System.Linq;
using UnityEngine.Events;

namespace ITK
{
    // Remember this - the positive side of a clip disc/plane is the side that's clipped away.
    [AddComponentMenu("ITK/Core/ClipModel")]
    [InspectorHelp("A data model for clipping planes.",
                   "Clipping planes divide space into clipped and unclipped sides.\n" +
                   "The clipped side is typically not rendered, and can't be interacted with.\n" +
                   "By defining multiple clip planes you can create convex clipping areas.\n\n" +
                   "Local clipping planes can be defined using this model.\n" +
                   "When the ClipManager updates, ansestor clips planes are merged in world space.")]
    public class ClipModel : ExecuteAlwaysDependBehavior, IClipProvider
    {
        public static int MaxClipPlanes = 8;
        [Depend] public ClipManager ClipManager;
        [Depend(Flags = DependFlags.Ancestor | DependFlags.Optional, FilterMethodName = nameof(FilterEnabled))] public ClipModel ClipParent; // will get refreshed every frame.

        [InspectorProperty]
        [Group(InspectorGroups.Debugging)]
        public bool HasBoundsSet { get; private set; }
        [Group(InspectorGroups.Bounds)] public Bounds UnclippedLocalHitBounds;
        [Group(InspectorGroups.Bounds)] public Bounds ClippedLocalHitBounds;

        bool isFullyClipped = false;

        [InspectorProperty]
        [Group(InspectorGroups.Debugging)]
        public bool IsFullyClipped
        {
            get { return HasBoundsSet && isFullyClipped; }
            private set
            {
                if (isFullyClipped != value)
                {
                    //Debug.Log("IsFullyClipped changed");
                    isFullyClipped = value;
                    if (HasBoundsSet)
                        FullyClippedChanged.Invoke(isFullyClipped);
                }
            }
        }

        public static string[] ClipPlaneNames =
        {
            "clipPlane0",
            "clipPlane1",
            "clipPlane2",
            "clipPlane3",
            "clipPlane4",
            "clipPlane5",
            "clipPlane6",
            "clipPlane7",
            "clipPlane8",
        };

        public static bool FilterEnabled(ClipModel cm) => cm.enabled == true;

        [Flags]
        public enum DebugVisualizerFlags
        {
            None = 0,
            Bounds = 1 << 0,
            Discs = 1 << 1,
        }
        [EnumFlag][Group(InspectorGroups.Debugging)] public DebugVisualizerFlags DebugVisualization;
        [Group(InspectorGroups.Events)] public UnityEvent ClipChanged;
        [Group(InspectorGroups.Events)] public UnityEventOfBool FullyClippedChanged; // only fires if HasLocalBounds is true
        public bool SmartEditorClippingEnabled = true;

        [InspectorProperty]
        [Group(InspectorGroups.Debugging)]
        public bool IsLocalClippingEnabled => enabled && ClipToBounds && (Application.isPlaying || !SmartEditorClippingEnabled || !IsSelectionWithin);

        public void ResetBounds()
        {
            HasBoundsSet = false;
            IsFullyClipped = false;
        }

        public void SetLocalBounds(Bounds localHitBounds, Bounds localClippingBounds)
        {
            // Debug.Log($"{nameof(SetLocalBounds)}: {this}");
            HasBoundsSet = true;
            LocalClippingBounds = localClippingBounds;
            UnclippedLocalHitBounds = localHitBounds;
            ClippedLocalHitBounds = ConservativeClipLocalBounds(transform, UnclippedLocalHitBounds);
            IsFullyClipped = ClippedLocalHitBounds.size == Vector3.zero;
        }

        public Bounds ConservativeClipLocalBounds(Transform localSpace, Bounds localBounds)
        {
#if UNITY_EDITOR
            // care has to be taken due to ExecuteAlways
            lock (DependHelper)
            {
                DependHelper.Flush(this);
#else
            {
#endif
                if (WorldClipDiscs == null) return localBounds;

                for (int i = 0; i < WorldClipDiscs.Count; ++i)
                {
                    var localDisc = WorldClipDiscs[i].InverseTransform(localSpace);
                    localDisc.ConservativeClip(ref localBounds);
                }
                return localBounds;
            }
        }

        [InspectorProperty]
        [Group(InspectorGroups.Debugging)]
        public bool HasParentClipping => ClipParent && ClipParent.WorldClipDiscs != null && ClipParent.WorldClipDiscs.Count > 0;

        [InspectorProperty]
        [Group(InspectorGroups.Debugging)]
        public bool HasClipping => ClipPlaneCount > 0;

        [InspectorProperty]
        [Group(InspectorGroups.Debugging)]
        public int ClipPlaneCount => WorldClipDiscs == null ? 0 : WorldClipDiscs.Count;

        public bool IsSelectionWithin
        {
            get
            {
#if UNITY_EDITOR
                foreach (var go in Selection.gameObjects)
                {
                    if (go.GetComponentsInParent<Transform>().Contains(transform))
                        return true;
                }

#endif
                return false;
            }
        }

        public bool ClipToBounds = true;
        [Group(InspectorGroups.Bounds)] public Bounds LocalClippingBounds;
        public bool ClipZ = true;

        int lastGeneration;
        int oldHash;

        protected override void StartCore()
        {
            lastGeneration = 0;
            ClipManager.RegisterProvider(this);
        }

        protected override void OnDestroyCore()
        {
            if (ClipManager) ClipManager.UnregisterProvider(this);
        }

        void EnsureEmptyWorldClipDiscs()
        {
            if (WorldClipDiscs == null)
            {
                WorldClipDiscs = new List<Disc>(MaxClipPlanes);
            }

            WorldClipDiscs.Clear();
        }

        void OnTransformParentChanged()
        {
            // find clip parent in case it's changed
            ClipParent = Depend.OnComponent<ClipModel>(this, nameof(ClipParent), null, DependFlags.Ancestor | DependFlags.Optional, FilterEnabled);
        }

        public List<Disc> WorldClipDiscs { get; private set; }

        public void OnUpdateClip(int generation, ClipPhase phase)
        {
#if UNITY_EDITOR
            // care has to be taken due to ExecuteAlways
            lock (DependHelper)
            {
                DependHelper.Flush(this);
#else
            {
#endif
                if (lastGeneration < generation) // note the generation is incremented between phases
                {
                    // the order in which this message is received is not determanistic
                    lastGeneration = generation;
                    if (ClipParent) ClipParent.OnUpdateClip(generation, phase); // ensure it's updated for this generation
                    CalculateClipPlanes();

                    var hash = CalculateClipHash();
                    //Debug.Log($"{nameof(OnUpdateClip)}: {this} {hash}");
                    if (oldHash != hash)
                    {
                        oldHash = hash;
                        ClipChanged?.Invoke();
                    }
                }
            }
        }

        void CalculateClipPlanes()
        {
            // TODO optimize this to reuse parent clip planes instead of copying them

            EnsureEmptyWorldClipDiscs();
            AddParentClipPlanes();
            if (IsLocalClippingEnabled && HasBoundsSet)
            {
                WorldClipDiscs.Add(GetDiscFromLocalClippingBounds(BoxFace.Left));
                WorldClipDiscs.Add(GetDiscFromLocalClippingBounds(BoxFace.Right));
                WorldClipDiscs.Add(GetDiscFromLocalClippingBounds(BoxFace.Bottom));
                WorldClipDiscs.Add(GetDiscFromLocalClippingBounds(BoxFace.Top));
                if (ClipZ)
                {
                    WorldClipDiscs.Add(GetDiscFromLocalClippingBounds(BoxFace.Front));
                    WorldClipDiscs.Add(GetDiscFromLocalClippingBounds(BoxFace.Back));
                }

                ConsolidateClipPlanes();
            }
        }

        int CalculateClipHash()
        {
            var pos = transform.position;
            var rot = transform.rotation.eulerAngles;
            var scale = transform.lossyScale;

            // I tried a touple based hash code, but it didn't change when pos.x changed, so lets do something custom
            var clipHash = 17;
            if (WorldClipDiscs.Count > 0)
            {
                clipHash = clipHash * 23 + pos.x.GetHashCode();
                clipHash = clipHash * 23 + pos.y.GetHashCode();
                clipHash = clipHash * 23 + pos.z.GetHashCode();
                clipHash = clipHash * 23 + rot.x.GetHashCode();
                clipHash = clipHash * 23 + rot.y.GetHashCode();
                clipHash = clipHash * 23 + rot.z.GetHashCode();
                clipHash = clipHash * 23 + scale.x.GetHashCode();
                clipHash = clipHash * 23 + scale.y.GetHashCode();
                clipHash = clipHash * 23 + scale.z.GetHashCode();
            }

            for (int i = 0; i < WorldClipDiscs.Count; ++i)
            {
                var disc = WorldClipDiscs[i];

                clipHash = clipHash * 23 + disc.Normal.x.GetHashCode();
                clipHash = clipHash * 23 + disc.Normal.y.GetHashCode();
                clipHash = clipHash * 23 + disc.Normal.z.GetHashCode();
                clipHash = clipHash * 23 + disc.Position.x.GetHashCode();
                clipHash = clipHash * 23 + disc.Position.y.GetHashCode();
                clipHash = clipHash * 23 + disc.Position.z.GetHashCode();
                clipHash = clipHash * 23 + disc.Radius.GetHashCode();
            }
            return clipHash;
        }

        void AddParentClipPlanes()
        {
            if (HasParentClipping)
            {
                for (int i = 0; i < ClipParent.WorldClipDiscs.Count; ++i)
                {
                    WorldClipDiscs.Add(ClipParent.WorldClipDiscs[i]);
                }
            }
        }

        void ConsolidateClipPlanes()
        {
            // TODO: find redundant clip planes and remove them
            // TODO: shrink large discs based on intersections

            if (WorldClipDiscs.Count > MaxClipPlanes)
            {
                WorldClipDiscs.RemoveRange(MaxClipPlanes, WorldClipDiscs.Count - MaxClipPlanes);
            }
        }


        Disc GetDiscFromLocalClippingBounds(BoxFace face)
        {
            return transform.TransformDisc(LocalClippingBounds.GetDisc(face));
        }

        public bool IsPointClipped(Vector3 worldPoint)
        {
            if (WorldClipDiscs == null) return false;

            for (int i = 0; i < WorldClipDiscs.Count; ++i)
            {
                if (WorldClipDiscs[i].Plane.GetDistanceToPoint(worldPoint) > 0.0001f)
                    return true;
            }
            return false;
        }

        public bool ClosestPoint(ref Vector3 worldPoint)
        {
            if (WorldClipDiscs == null) return true;
            for (int i = 0; i < WorldClipDiscs.Count; ++i)
            {
                var plane = WorldClipDiscs[i].Plane;
                if (plane.GetDistanceToPoint(worldPoint) > 0f)
                    worldPoint = plane.ClosestPointOnPlane(worldPoint);
            }
            return !IsPointClipped(worldPoint);
        }

#if UNITY_EDITOR
        [CustomEditor(typeof(ClipModel))]
        [CanEditMultipleObjects]
        public class Editor : ITKEditor<ClipModel>
        {
            protected virtual void OnSceneGUI()
            {
                if (Event.current.type == EventType.Repaint)
                {
                    // care has to be taken due to ExecuteAlways
                    lock (Target.DependHelper)
                    {
                        Target.DependHelper.Flush(Target);

                        if (Target.ClipToBounds && (Target.DebugVisualization & DebugVisualizerFlags.Bounds) != 0)
                        {
                            Handles.matrix = Target.transform.localToWorldMatrix; // to world space
                            Handles.color = new Color(1, 1, 1, 0.5f);
                            Handles.DrawWireCube(Target.LocalClippingBounds.center, Target.LocalClippingBounds.size);
                        }

                        if ((Target.DebugVisualization & DebugVisualizerFlags.Discs) != 0)
                        {
                            Handles.matrix = Matrix4x4.identity; // world space
                            foreach (var clipDisc in Target.WorldClipDiscs)
                            {
                                var handleSize = HandleUtility.GetHandleSize(clipDisc.Position);
                                Handles.color = new Color(1, 1, 1, 0.025f);
                                Handles.DrawSolidDisc(clipDisc.Position, clipDisc.Normal, clipDisc.Radius);
                                Handles.color = new Color(1, 1, 1, 0.1f);
                                Handles.ArrowHandleCap(0, clipDisc.Position, Quaternion.LookRotation(clipDisc.Normal, Camera.main.transform.up), handleSize, EventType.Repaint);
                            }
                        }
                    }
                }
            }
        }
#endif
    }
}
