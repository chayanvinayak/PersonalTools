// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System;
using UnityEngine;

namespace OSIG.Tools.Layout {
  using Internals;
  using UnityEngine.Events;

  public class OCRolodexAttachData : OCInsetAttachData, IAttachData<OCLayoutRolodex.AttachStruct> {

    [SerializeField]
    private RolodexTransitionInType _transitionIn = RolodexTransitionInType.Scroll;
    public RolodexTransitionInType TransitionIn {
      get => _transitionIn;
      set {
        _transitionIn = value;
        SetDirty();
      }
    }

    [SerializeField]
    private RolodexTransitionOutType _transitionOut = RolodexTransitionOutType.Scroll;
    public RolodexTransitionOutType TransitionOut {
      get => _transitionOut;
      set {
        _transitionOut = value;
        SetDirty();
      }
    }

    [SerializeField]
    private RolodexFadeType _fade = RolodexFadeType.FadeOut;
    public RolodexFadeType Fade {
      get => _fade;
      set {
        _fade = value;
        SetDirty();
      }
    }

    [SerializeField]
    private FloatEvent _onFadeUpdated = new FloatEvent();

    [NonSerialized]
    private float _currFade = float.NaN;

    public void UpdateFadeValue(float fadeValue) {
      if (fadeValue == _currFade) {
        return;
      }

      _currFade = fadeValue;
      _onFadeUpdated?.Invoke(fadeValue);
    }

    [Serializable]
    public class FloatEvent : UnityEvent<float> { }

    [NonSerialized]
    private int _prevCallbackCount = -1;

    protected override void OnValidate() {
      base.OnValidate();

      if (_prevCallbackCount != -1 && _onFadeUpdated.GetPersistentEventCount() > _prevCallbackCount) {
        for (int i = _prevCallbackCount; i < _onFadeUpdated.GetPersistentEventCount(); i++) {
          _onFadeUpdated.SetPersistentListenerState(i, UnityEventCallState.EditorAndRuntime);
        }
      }

      _prevCallbackCount = _onFadeUpdated.GetPersistentEventCount();
    }

    public void GetAttachStruct(out OCLayoutRolodex.AttachStruct t) {
      base.GetAttachStruct(out t.InsetStruct);
      t.TransitionIn = _transitionIn;
      t.TransitionOut = _transitionOut;
      t.Fade = _fade;
    }

    public override void CopyTo(OCLayoutAttachData other) {
      if (other is OCRolodexAttachData data) {
        data._transitionIn = _transitionIn;
        data._transitionOut = _transitionOut;
        data._fade = _fade;
      }

      base.CopyTo(other);
    }
  }
}
