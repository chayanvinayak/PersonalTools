namespace ProtoKitUI {
    using ITK;
    using System;
    using System.Reflection;
    using OSIG.Tools.Layout;
    using UnityEngine;
    using OSIG.Tools.Units;
#if UNITY_EDITOR
    using UnityEditor;

#endif

    [InspectorHelp("This is a helper class for Element that generates and assigns Colliders")]
    [RequireComponent(typeof(RectTransform))]
    public class BoxElement : Element, IOCUnitsContextCache, IOCLayoutListener {
        [HideInInspector]
        public ColliderInflation HitInflation = new ColliderInflation(0.AsPixels(), 0.AsMeters(), 0.1f.AsMeters());

        [HideInInspector] public ColliderInflation HoverInflation =
            new ColliderInflation(50.AsPixels(), 0.1f.AsMeters(), 0.1f.AsMeters());

        [HideInInspector] public ColliderInflation ProximityInflation =
            new ColliderInflation(50.AsPixels(), 0.1f.AsMeters(), 0.1f.AsMeters());

        //[Group(InspectorGroups.Colliders)] public bool ColliderClippingEnabled = true;

        [SerializeField] private ClipModel _clipModel;

        public ClipModel ClipModel {
            get { return _clipModel; }
            set {
                if (value == _clipModel) {
                    return;
                }

                if (_clipModel != null) {
                    _clipModel.ClipChanged.RemoveListener(OnClipChanged);
                }

                _clipModel = value;
                if (value != null) {
                    _clipModel.ClipChanged.AddListener(OnClipChanged);
                }

                UpdateColliders();
            }
        }

        [SerializeField] private CollidersMask collidersMask = CollidersMask.Hit;

        [Serializable]
        public struct ColliderInflation {
            public OCValue Out;
            public OCValue Front;
            public OCValue Back;

            public ColliderInflation(OCValue Out, OCValue Front, OCValue Back) {
                this.Out = Out;
                this.Front = Front;
                this.Back = Back;
            }

            public Vector4 Inflate(OCUnitsContext ctx, Vector4 extents) {
                float outM = Out.GetMeters(ctx);
                float frontM = Front.GetMeters(ctx);
                float backM = Back.GetMeters(ctx);

                extents.x += outM;
                extents.y += outM;
                extents.z -= frontM;
                extents.w += backM;

                return extents;
            }

            public Bounds Inflate(OCUnitsContext ctx, Bounds bounds) {
                float outM = Out.GetMeters(ctx);
                float frontM = Front.GetMeters(ctx);
                float backM = Back.GetMeters(ctx);

                Vector3 min = bounds.min;
                Vector3 max = bounds.max;

                min.x -= outM;
                min.y -= outM;
                min.z -= frontM;

                max.x += outM;
                max.y += outM;
                max.z += backM;

                return new Bounds((max + min) * 0.5f, max - min);
            }

#if UNITY_EDITOR
            [CustomPropertyDrawer(typeof(ColliderInflation))]
            public class Drawer : PropertyDrawer {
                public override void OnGUI(Rect position, SerializedProperty property, GUIContent label) {
                    using (new EditorGUI.PropertyScope(position, label, property)) {
                        Rect labelRect = position;
                        labelRect.width = EditorGUIUtility.labelWidth;
                        labelRect.height = EditorGUIUtility.singleLineHeight;

                        Rect contentRect = position;
                        contentRect.x += labelRect.width;
                        contentRect.width -= labelRect.width;
                        contentRect.height = EditorGUIUtility.singleLineHeight;

                        Rect outRect = contentRect;
                        Rect frontRect = contentRect;
                        Rect backRect = contentRect;

                        if (EditorGUIUtility.wideMode) {
                            outRect.width /= 3;

                            frontRect.width /= 3;
                            frontRect.x += outRect.width;

                            backRect.width /= 3;
                            backRect.x += outRect.width * 2;
                        }
                        else {
                            frontRect.y += outRect.height;
                            backRect.y += outRect.height * 2;
                        }

                        EditorGUI.LabelField(labelRect, label);

                        var prevLabelWidth = EditorGUIUtility.labelWidth;
                        EditorGUIUtility.labelWidth = 35;
                        EditorGUI.PropertyField(outRect, property.FindPropertyRelative(nameof(Out)));
                        EditorGUI.PropertyField(frontRect, property.FindPropertyRelative(nameof(Front)));
                        EditorGUI.PropertyField(backRect, property.FindPropertyRelative(nameof(Back)));
                        EditorGUIUtility.labelWidth = prevLabelWidth;
                    }
                }

                public override float GetPropertyHeight(SerializedProperty property, GUIContent label) {
                    if (EditorGUIUtility.wideMode) {
                        return EditorGUIUtility.singleLineHeight;
                    }
                    else {
                        return EditorGUIUtility.singleLineHeight * 3;
                    }
                }
            }
#endif
        }

        [Flags]
        public enum CollidersMask {
            None = 0,
            Hit = 1 << 0,
            Hover = 1 << 1,
            Proximity = 1 << 2,
            All = ~0,
        }

        private GameObject _colliderRoot;
        private BoxCollider _proximityCollider;
        private BoxCollider _proximityHysteresisCollider;
        private BoxCollider _hoverCollider;
        private BoxCollider _hoverHysteresisCollider;
        private BoxCollider _hitCollider;
        private BoxCollider _hitHysteresisCollider;

        private OCUnitsContext _unitsContext;
        public OCUnitsContext UnitsContext {
            get {
                if (_unitsContext == null) {
                    _unitsContext = new OCUnitsContext(gameObject);
                }

                return _unitsContext;
            }
        }

        private Rect _rect => GetComponent<RectTransform>().rect;

        public Bounds BaseBounds => new Bounds(_rect.center, _rect.size);

        public Bounds HitBounds {
            get {
                var hitbounds = HitInflation.Inflate(UnitsContext, BaseBounds);
                if (ClipModel != null) {
                    return ClipModel.ConservativeClipLocalBounds(transform, hitbounds);
                }
                return hitbounds;
            }
        }

        public Bounds HoverBounds => HoverInflation.Inflate(UnitsContext, BaseBounds);
        public Bounds ProximityBounds => HoverInflation.Inflate(UnitsContext, BaseBounds);

        protected virtual void OnEnable() {
            UpdateColliders();
            InteropWithITKClipping();
        }

        protected virtual void OnDisable() {
            InteropWithITKClipping();
        }

        protected virtual void OnTransformParentChanged() {
            EnsureCollidersCreated();
            InteropWithITKClipping();
        }

        private void InteropWithITKClipping() {
            ClipModel = transform.parent?.GetComponentInParent<ClipModel>();
        }

        private void OnClipChanged() {
            UpdateColliders();
        }

        protected virtual void OnRectTransformDimensionsChange() {
            UpdateColliders();
        }

        public void OnUnitsContextDirtied() {
            _unitsContext = null;
        }

        public void OnApplyLayout(IOCLayoutComponent layoutComponent) {
            if (Application.isPlaying) {
                UpdateColliders();
            }
        }

        public void UpdateColliders() {
            EnsureCollidersCreated();


            if (_colliderRoot != null) {
                _colliderRoot.transform.localPosition = _rect.center;
            }


            bool shouldEnableColliders = Mathf.Min(HitBounds.size.x, HitBounds.size.y) > Mathf.Epsilon;

            void UpdateCollider(Bounds bounds, BoxCollider box) {
                box.enabled = shouldEnableColliders;
                box.center = bounds.center;
                box.size = bounds.size;
            }

            void UpdateColliders(Bounds bounds, BoxCollider box, BoxCollider boxHysteresis) {
                if (box != null && boxHysteresis != null) {
                    UpdateCollider(bounds, box);
                    UpdateCollider(bounds, boxHysteresis); //TODO : Implement hysteresis
                }
            }

            if ((collidersMask & CollidersMask.Hit) != 0) {
                UpdateColliders(HitBounds, _hitCollider, _hitHysteresisCollider);
            }

            if ((collidersMask & CollidersMask.Hover) != 0) {
                UpdateColliders(HoverBounds, _hoverCollider, _hoverHysteresisCollider);
            }

            if ((collidersMask & CollidersMask.Proximity) != 0) {
                UpdateColliders(ProximityBounds, _proximityCollider, _proximityHysteresisCollider);
            }
        }

        private void EnsureCollidersCreated() {
            if ((collidersMask & CollidersMask.Proximity) != 0) {
                EnsureCollider("<Proximity>", "proximityCollider", ref _proximityCollider);
                EnsureCollider("<Proximity Hysteresis>", "proximityHysteresisCollider",
                    ref _proximityHysteresisCollider);
            }

            if ((collidersMask & CollidersMask.Hover) != 0) {
                EnsureCollider("<Hover>", "hoverCollider", ref _hoverCollider);
                EnsureCollider("<Hover Hysteresis>", "hoverHysteresisCollider", ref _hoverHysteresisCollider);
            }

            if ((collidersMask & CollidersMask.Hit) != 0) {
                EnsureCollider("<Hit>", "hitCollider", ref _hitCollider);
                EnsureCollider("<Hit Hysteresis>", "hitHysteresisCollider", ref _hitHysteresisCollider);
            }
        }

        private void EnsureCollider(string name, string field, ref BoxCollider box) {
            if (box != null) {
                return;
            }

            if (_colliderRoot == null) {
                _colliderRoot = new GameObject("<Colliders>");
                _colliderRoot.transform.parent = transform;
                _colliderRoot.transform.localPosition = Vector3.zero;
                _colliderRoot.transform.localRotation = Quaternion.identity;
                _colliderRoot.transform.localScale = Vector3.one;
            }

            GameObject obj = new GameObject(name);

            obj.transform.parent = _colliderRoot.transform;
            obj.transform.localPosition = Vector3.zero;
            obj.transform.localRotation = Quaternion.identity;
            obj.transform.localScale = Vector3.one;

            box = obj.AddComponent<BoxCollider>();

            typeof(Element).GetField(field, BindingFlags.NonPublic | BindingFlags.Instance).SetValue(this, box);
        }
    }
}
