// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System;
using Unity.Burst;
using Unity.Jobs;
using UnityEngine;
using UnityEngine.Serialization;
#if UNITY_EDITOR
using UnityEditor;
#endif

namespace OSIG.Tools.Layout {
  using Internals;

  [AddComponentMenu("OC Layout/OC Layout Proportional")]
  public class OCLayoutProportional : OCLayoutComponentGeneric<OCLayoutProportional.Logic, OCLayoutInset.AttachStruct, OCLayoutInset.AttachLogic<OCLayoutInset.AttachStruct>, OCProportionalAttachData> {

    public const string ProportionalWidthPropertyName = nameof(_widthRange);
    public const string ProportionalHeightPropertyName = nameof(_heightRange);
    public const string ProportionalDepthPropertyName = nameof(_depthRange);

    [SerializeField]
    [FormerlySerializedAs("WidthRange")]
    private ProportionalRange _widthRange = ProportionalRange.Default;

    [SerializeField]
    [FormerlySerializedAs("HeightRange")]
    private ProportionalRange _heightRange = ProportionalRange.Default;

    [SerializeField]
    [FormerlySerializedAs("DepthRange")]
    private ProportionalRange _depthRange = ProportionalRange.Default;

    [Obsolete("The WidthRange property is deprecated, use ProportionalWidth instead.", error: false)]
    public ref ProportionalRange WidthRange {
      get {
        SetDirty();
        return ref _widthRange;
      }
    }
    [Obsolete("The HeightRange property is deprecated, use ProportionalHeight instead.", error: false)]
    public ref ProportionalRange HeightRange {
      get {
        SetDirty();
        return ref _heightRange;
      }
    }
    [Obsolete("The DepthRange property is deprecated, use ProportionalDepth instead.", error: false)]
    public ref ProportionalRange DepthRange {
      get {
        SetDirty();
        return ref _depthRange;
      }
    }

    public ProportionalRange ProportionalWidth {
      get {
        return _widthRange;
      }
      set {
        _widthRange = value;
        SetDirty();
      }
    }

    public ProportionalRange ProportionalHeight {
      get => _heightRange;
      set {
        _heightRange = value;
        SetDirty();
      }
    }

    public ProportionalRange ProportionalDepth {
      get => _depthRange;
      set {
        _depthRange = value;
        SetDirty();
      }
    }

    #region SETTERS

    public void SetWidthMin(float value) {
      _widthRange.Min = value;
      SetDirty();
    }

    public void SetWidthMax(float value) {
      _widthRange.Max = value;
      SetDirty();
    }

    public void SetHeightMin(float value) {
      _heightRange.Min = value;
      SetDirty();
    }

    public void SetHeightMax(float value) {
      _heightRange.Max = value;
      SetDirty();
    }

    public void SetDepthMin(float value) {
      _depthRange.Min = value;
      SetDirty();
    }

    public void SetDepthMax(float value) {
      _depthRange.Max = value;
      SetDirty();
    }

    #endregion

    public override void OnCreateDefaultAttachData(OCLayoutAttachData data) {
      if (data is OCInsetAttachData inset) {
        inset.Set3DAlignment(OCLayoutPadding.Alignment.CenterFill);
      }
    }

    public override LayoutRoutineDelegate GetLayoutRoutine() {
      return arg => new PassJob() { Args = arg }.Run();
    }

#if LAYOUT_BURST_PRESENT
    [BurstCompile]
#endif
    public unsafe struct PassJob : IJob {
      public LayoutRoutineArgs Args;
      public void Execute() => LayoutRoutine(Args);
    }

    protected override void OnUpdateLogic(ref Logic logic, ref OCLayoutInset.AttachLogic<OCLayoutInset.AttachStruct> attachLogic) {
      logic.WidthRange = _widthRange;
      logic.HeightRange = _heightRange;
      logic.DepthRange = _depthRange;
    }

    public struct Logic : ILayoutLogic<OCLayoutInset.AttachStruct> {

      public OCLayoutInset.Logic InsetLogic;
      public ProportionalRange WidthRange;
      public ProportionalRange HeightRange;
      public ProportionalRange DepthRange;

      public void LayoutPass1(Pass1Data<OCLayoutInset.AttachStruct> children, out Vector3 minSize, out Vector3 maxSize) {
        InsetLogic.LayoutPass1(children, out minSize, out maxSize);
      }

      public void LayoutPass2(Pass2Data<OCLayoutInset.AttachStruct> children, Vector3 minSize, Vector3 maxSize, Vector3 proposedSize) {
        InsetLogic.LayoutPass2(children, minSize, maxSize, proposedSize);
      }

      public void LayoutPass3(Pass3Data<OCLayoutInset.AttachStruct> children, Vector3 minSize, Vector3 maxSize, Vector3 proposedSize, out Vector3 finalSize) {
        InsetLogic.LayoutPass3(children, minSize, maxSize, proposedSize, out finalSize);
      }

      public void LayoutPass4(Pass4Data<OCLayoutInset.AttachStruct> children, Vector3 minSize, Vector3 maxSize, Vector3 proposedSize, Vector3 finalSize, ref LayoutTransform transform) {
        Vector3 newMin, newMax;

        newMin.x = Mathf.Lerp(transform.MinCorner.x, transform.MaxCorner.x, WidthRange.Min);
        newMin.y = Mathf.Lerp(transform.MinCorner.y, transform.MaxCorner.y, HeightRange.Min);
        newMin.z = Mathf.Lerp(transform.MinCorner.z, transform.MaxCorner.z, DepthRange.Min);

        newMax.x = Mathf.Lerp(transform.MinCorner.x, transform.MaxCorner.x, WidthRange.Max);
        newMax.y = Mathf.Lerp(transform.MinCorner.y, transform.MaxCorner.y, HeightRange.Max);
        newMax.z = Mathf.Lerp(transform.MinCorner.z, transform.MaxCorner.z, DepthRange.Max);

        transform.MinCorner = newMin;
        transform.MaxCorner = newMax;

        InsetLogic.LayoutPass4(children, minSize, maxSize, proposedSize, finalSize, ref transform);
      }
    }

    [Serializable]
    public struct ProportionalRange {
      public static readonly ProportionalRange Default = new ProportionalRange() { Min = 0.0f, Max = 1.0f };

      public float Min, Max;

#if UNITY_EDITOR
      [CustomPropertyDrawer(typeof(ProportionalRange))]
      public class Drawer : PropertyDrawer {

        private const float VALUE_WIDTH = 50;
        private const float VALUE_PADDING = 8;

        public override void OnGUI(Rect position, SerializedProperty property, GUIContent label) {
          var minProp = property.FindPropertyRelative(nameof(Min));
          var maxProp = property.FindPropertyRelative(nameof(Max));

          EditorGUI.BeginProperty(position, label, property);
          MinMaxSlider.Draw(position, label, minProp, maxProp, 0.0f, 1.0f);
          EditorGUI.EndProperty();
        }

        private void drawFloatValue(Rect rect, SerializedProperty prop, out float value, float defaultValue) {
          if (prop.hasMultipleDifferentValues) {
            EditorGUI.showMixedValue = true;
            value = defaultValue;
          } else {
            value = prop.floatValue;
          }

          EditorGUI.BeginChangeCheck();
          value = EditorGUI.FloatField(rect, value);
          if (EditorGUI.EndChangeCheck()) {
            prop.floatValue = value;
          }

          EditorGUI.showMixedValue = false;
        }
      }
#endif
    }
  }
}
