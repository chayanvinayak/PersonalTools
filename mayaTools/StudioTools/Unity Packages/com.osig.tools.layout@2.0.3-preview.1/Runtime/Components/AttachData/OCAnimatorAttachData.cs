// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using UnityEngine;

namespace OSIG.Tools.Layout {
  using Internals;

  [AddComponentMenu("")]
  public class OCAnimatorAttachData : OCInsetAttachData, IAttachData<OCLayoutAnimator.AttachStruct> {

    [SerializeField]
    private bool _animationEnabled = true;

    public bool AnimationEnabled {
      get => _animationEnabled;
      set {
        if (_animationEnabled != value) {
          _animationEnabled = value;
          SetDirty();
        }
      }
    }

    public void GetAttachStruct(out OCLayoutAnimator.AttachStruct t) {
      GetAttachStruct(out t.InsetStruct);
      t.AnimationEnabled = _animationEnabled;
    }

    public override void CopyTo(OCLayoutAttachData other) {
      if (other is OCAnimatorAttachData data) {
        data._animationEnabled = _animationEnabled;
      }

      base.CopyTo(other);
    }
  }
}
