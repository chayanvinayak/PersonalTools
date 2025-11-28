// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using UnityEngine;
using UnityEngine.Serialization;

namespace OSIG.Tools.Layout {
  using Internals;

  [AddComponentMenu("")]
  public class OCStackAttachData : OCInsetAttachData, IAttachData<OCLayoutStack.AttachStruct> {

    [Range(0, 1)]
    [SerializeField]
    [FormerlySerializedAs("FillExtraSpace")]
    private float _fillExtraSpace = 1;

    public float FillExtraSpace {
      get => _fillExtraSpace;
      set {
        _fillExtraSpace = value;
        SetDirty();
      }
    }

    public void GetAttachStruct(out OCLayoutStack.AttachStruct t) {
      GetAttachStruct(out t.InsetData);
      t.FillExtraSpace = _fillExtraSpace;
    }

    public override void CopyTo(OCLayoutAttachData other) {
      if (other is OCStackAttachData data) {
        data._fillExtraSpace = _fillExtraSpace;
      }

      base.CopyTo(other);
    }
  }
}
