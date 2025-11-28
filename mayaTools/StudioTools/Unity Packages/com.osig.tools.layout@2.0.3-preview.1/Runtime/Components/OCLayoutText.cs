// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using UnityEngine;
using UnityEngine.Profiling;
using TMPro;

namespace OSIG.Tools.Layout {
  using Units;
  using Internals;

  [AddComponentMenu("OC Layout/OC Layout Text")]
  public class OCLayoutText : OCLayoutComponentGeneric<NullAttachStruct, IdentityAttachLogic<NullAttachStruct>, OCNullAttachData> {

    [SerializeField]
    private OCLayoutSize.SizeOverride _x;
    public OCLayoutSize.SizeOverride X {
      get { return _x; }
      set {
        _x = value;

        _textPropertiesDirty = true;
        SetDirty();
      }
    }

    [SerializeField]
    private OCLayoutSize.SizeOverride _y;
    public OCLayoutSize.SizeOverride Y {
      get { return _y; }
      set {
        _y = value;

        _textPropertiesDirty = true;
        SetDirty();
      }
    }

    [SerializeField]
    private OCLayoutSize.SizeOverride _z;
    public OCLayoutSize.SizeOverride Z {
      get { return _z; }
      set {
        _z = value;

        _textPropertiesDirty = true;
        SetDirty();
      }
    }

    public TMP_Text Text {
      get {
        return GetComponent<TMP_Text>();
      }
    }

    #region SETTERS

    public void SetWidth(float pixels) {
      SetWidth(pixels.AsPixels());
    }

    public void SetWidth(string value) {
      SetWidth(OCValue.Parse(value));
    }

    public void SetWidth(OCValue value) {
      _textPropertiesDirty = true;
      _x.Size = value;

      if (_x.Mode == OCLayoutSize.SizeMode.Auto) {
        _x.Mode = OCLayoutSize.SizeMode.Override;
      }

      SetDirty();
    }

    public void SetHeight(float pixels) {
      SetHeight(pixels.AsPixels());
    }

    public void SetHeight(string value) {
      SetHeight(OCValue.Parse(value));
    }

    public void SetHeight(OCValue value) {
      _textPropertiesDirty = true;
      _y.Size = value;

      if (_y.Mode == OCLayoutSize.SizeMode.Auto) {
        _y.Mode = OCLayoutSize.SizeMode.Override;
      }

      SetDirty();
    }

    public void SetDepth(float pixels) {
      SetDepth(pixels.AsPixels());
    }

    public void SetDepth(string value) {
      SetDepth(OCValue.Parse(value));
    }

    public void SetDepth(OCValue value) {
      _textPropertiesDirty = true;
      _z.Size = value;

      if (_z.Mode == OCLayoutSize.SizeMode.Auto) {
        _z.Mode = OCLayoutSize.SizeMode.Override;
      }

      SetDirty();
    }

    #endregion

    private const string TMP_PREFERRED_VALUES_KEY = "TMP.GetPreferredValues";

    private bool _textPropertiesDirty = true;
    private Vector3 _cachedMaxSize = Vector3.zero;
    private float _cachedProposedWidth = 0;
    private float _cachedFinalHeight = 0;

    protected void Reset() {
      _textPropertiesDirty = true;
      SetDirty();
    }

    protected override void OnValidate() {
      base.OnValidate();

      _textPropertiesDirty = true;
      SetDirty();
    }

    protected override void OnEnable() {
      base.OnEnable();

      if (Text != null) {
        Text.RegisterDirtyLayoutCallback(OnTextLayoutDirtied);
      }
    }

    protected override void OnDisable() {
      base.OnDisable();

      if (Text != null) {
        Text.UnregisterDirtyLayoutCallback(OnTextLayoutDirtied);
      }
    }

    private void OnTextLayoutDirtied() {
      if (OCLayoutSingletonDriver.IsPerformingLayoutUpdate) {
        return;
      }

      SetDirty();
      _textPropertiesDirty = true;
    }

    public override void LayoutPass1(Pass1Data<NullAttachStruct> Children, out Vector3 minSize, out Vector3 maxSize) {
      minSize = maxSize = Vector3.zero;

      if (Text == null) {
        return;
      }

      if (_textPropertiesDirty) {
        _cachedMaxSize = Vector3.zero;

        if (X.Mode == OCLayoutSize.SizeMode.Override) {
          _cachedMaxSize.x = X.Size.GetMeters(UnitsContext);
        } else {
          Profiler.BeginSample(TMP_PREFERRED_VALUES_KEY);
          _cachedMaxSize.x = Text.GetPreferredValues(float.MaxValue, 0.0f).x;
          Profiler.EndSample();

          X.Constrain(UnitsContext, ref _cachedMaxSize.x);
        }

        if (_y.Mode == OCLayoutSize.SizeMode.Override) {
          _cachedMaxSize.y = _y.Size.GetMeters(UnitsContext);
        } else {
          Profiler.BeginSample(TMP_PREFERRED_VALUES_KEY);
          _cachedMaxSize.y = Text.GetPreferredValues(0.0f, float.MaxValue).y;
          Profiler.EndSample();

          Y.Constrain(UnitsContext, ref _cachedMaxSize.y);
        }

        Z.Constrain(UnitsContext, ref _cachedMaxSize.z);
      }

      maxSize = _cachedMaxSize;

      X.Constrain(UnitsContext, ref minSize.x);
      Y.Constrain(UnitsContext, ref minSize.y);
      Z.Constrain(UnitsContext, ref minSize.z);
    }

    public override void LayoutPass2(Pass2Data<NullAttachStruct> Children, Vector3 minSize, Vector3 maxSize, Vector3 proposedSize) {
      for (int i = 0; i < Children.Length; i++) {
        Children.ProposedSizes[i] = proposedSize;
      }
    }

    public override void LayoutPass3(Pass3Data<NullAttachStruct> Children, Vector3 minSize, Vector3 maxSize, Vector3 proposedSize, out Vector3 finalSize) {
      finalSize = proposedSize;

      _x.Constrain(UnitsContext, ref finalSize.x);
      _z.Constrain(UnitsContext, ref finalSize.z);

      if (!Mathf.Approximately(_cachedProposedWidth, proposedSize.x) || _textPropertiesDirty) {
        if (_y.Mode == OCLayoutSize.SizeMode.Override) {
          _cachedFinalHeight = _y.Size.GetMeters(UnitsContext);
        } else {
          Profiler.BeginSample(TMP_PREFERRED_VALUES_KEY);
          _cachedFinalHeight = Text.GetPreferredValues(proposedSize.x, float.MaxValue).y;
          Profiler.EndSample();

          _y.Constrain(UnitsContext, ref _cachedFinalHeight);
        }
      }

      finalSize.y = _cachedFinalHeight;

      _textPropertiesDirty = false;
    }

    public override void LayoutPass4(Pass4Data<NullAttachStruct> Children, Vector3 minSize, Vector3 maxSize, Vector3 proposedSize, Vector3 finalSize, ref LayoutTransform transform) {
      for (int i = 0; i < Children.Length; i++) {
        Children.Transforms[i] = new LayoutTransform() {
          MinCorner = transform.MinCorner,
          MaxCorner = transform.MaxCorner
        };
      }
    }
  }
}
