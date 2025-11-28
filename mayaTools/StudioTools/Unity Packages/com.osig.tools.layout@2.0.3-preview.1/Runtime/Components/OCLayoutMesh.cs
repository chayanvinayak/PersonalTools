// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using UnityEngine;
using UnityEngine.Serialization;

namespace OSIG.Tools.Layout {
  using Internals;

  [AddComponentMenu("OC Layout/OC Layout Mesh")]
  [RequireComponent(typeof(MeshFilter))]
  public class OCLayoutMesh : OCLayoutComponentGeneric<NullAttachStruct, IdentityAttachLogic<NullAttachStruct>, OCNullAttachData> {

    [Tooltip("Scale the mesh and transform to fit the layout bounds.")]
    [FormerlySerializedAs("ScaleToFit")]
    [SerializeField]
    private bool _scaleToFit = true;

    public bool ScaleToFit {
      get => _scaleToFit;
      set {
        if (_scaleToFit != value) {
          _scaleToFit = value;
          SetDirty();
        }
      }
    }

    private Vector3 _maxSize;

    public override void LayoutPass1(Pass1Data<NullAttachStruct> Children, out Vector3 minSize, out Vector3 maxSize) {
      var filter = GetComponent<MeshFilter>();
      Bounds meshBounds;
      if (filter != null && filter.sharedMesh != null) {
        meshBounds = filter.sharedMesh.bounds;
      } else {
        meshBounds = new Bounds(Vector3.zero, Vector3.zero);
      }

      if (_scaleToFit) {
        minSize = Vector3.zero;
        maxSize = Vector3.one * (meshBounds.size.magnitude);
      } else {
        Vector3 worldMin = transform.TransformPoint(meshBounds.min);
        Vector3 worldMax = transform.TransformPoint(meshBounds.max);
        minSize = maxSize = Vector3.one * (worldMax - worldMin).magnitude;
      }

      _maxSize = maxSize;
    }

    public override void LayoutPass2(Pass2Data<NullAttachStruct> Children, Vector3 minSize, Vector3 maxSize, Vector3 proposedSize) {
      for (int i = 0; i < Children.Length; i++) {
        Children.ProposedSizes[i] = proposedSize;
      }
    }

    public override void LayoutPass3(Pass3Data<NullAttachStruct> Children, Vector3 minSize, Vector3 maxSize, Vector3 proposedSize, out Vector3 finalSize) {
      if (_scaleToFit) {
        float minComponent = Mathf.Min(proposedSize.x, proposedSize.y, proposedSize.z);
        finalSize = new Vector3(minComponent, minComponent, minComponent);
      } else {
        finalSize = maxSize;
      }
    }

    public override void LayoutPass4(Pass4Data<NullAttachStruct> Children, Vector3 minSize, Vector3 maxSize, Vector3 proposedSize, Vector3 finalSize, ref LayoutTransform transform) {
      for (int i = 0; i < Children.Length; i++) {
        Children.Transforms[i] = new LayoutTransform() {
          MinCorner = transform.MinCorner,
          MaxCorner = transform.MaxCorner
        };
      }
    }

    protected override void OnApplyTransform() {
      var filter = GetComponent<MeshFilter>();
      Bounds meshBounds;
      if (filter != null && filter.sharedMesh != null) {
        meshBounds = filter.sharedMesh.bounds;
      } else {
        meshBounds = new Bounds(Vector3.zero, Vector3.zero);
      }

      Vector3 localMeshCenter = meshBounds.center;

      if (_scaleToFit) {
        float minC = Mathf.Min(CurrentSize.x, Mathf.Min(CurrentSize.y, CurrentSize.z));
        float scale = minC / _maxSize.x;
        transform.localScale = Vector3.one * scale;
      }

      transform.localPosition = Vector3.zero;

      Matrix4x4 localToParent;
      if (transform.parent == null) {
        localToParent = transform.localToWorldMatrix;
      } else {
        localToParent = transform.parent.worldToLocalMatrix * transform.localToWorldMatrix;
      }

      transform.localPosition = CurrentPosition - localToParent.MultiplyPoint3x4(localMeshCenter);
      //TODO: rotation and scale?
    }
  }
}
