// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System;
using System.Linq;
using System.Collections.Generic;
using Unity.Collections;
using UnityEngine;
#if UNITY_EDITOR
using UnityEditor;
#endif

namespace OSIG.Tools.Layout {
  using Units;
  using Internals;
  using UnityEngine.Serialization;

  [SelectionBase]
  [AddComponentMenu("OC Layout/OC Layout Grid")]
  public class OCLayoutGrid : OCLayoutComponentGeneric<OCLayoutGrid.Logic, OCLayoutGrid.AttachStruct, OCLayoutInset.AttachLogic<OCLayoutGrid.AttachStruct>, OCGridAttachData> {

    private const string AXIS_RANGE_EXCEPTION_MESSAGE = "Axis must be 0, 1 or 2.";

    [SerializeField]
    [FormerlySerializedAs("Widths")]
    private List<GridSize> _widths = new List<GridSize>();

    [SerializeField]
    [FormerlySerializedAs("Heights")]
    private List<GridSize> _heights = new List<GridSize>();

    [SerializeField]
    [FormerlySerializedAs("Depths")]
    private List<GridSize> _depths = new List<GridSize>();

    public IReadOnlyList<GridSize> Widths => _widths;
    public IReadOnlyList<GridSize> Heights => _heights;
    public IReadOnlyList<GridSize> Depths => _depths;

    internal List<GridSize> GetSizes(int axis) {
      switch (axis) {
        case 0:
          return _widths;
        case 1:
          return _heights;
        case 2:
          return _depths;
        default:
          throw new ArgumentOutOfRangeException(AXIS_RANGE_EXCEPTION_MESSAGE);
      }
    }

    public void Insert(int axis, int atIndex, GridSize size) {
      var sizes = GetSizes(axis);

      sizes.Insert(atIndex, size);

      foreach (var child in AttachChildren) {
        ref var range = ref child[axis];

        if (range.Min >= atIndex) {
          range.Min++;
        }
        if (range.Max > atIndex) {
          range.Max++;
        }
      }

      SetDirty();
    }

    public void SetWidth(int atIndex, GridSize size) {
      SetSizeAlongAxis(0, atIndex, size);
    }

    public void SetHeight(int atIndex, GridSize size) {
      SetSizeAlongAxis(1, atIndex, size);
    }

    public void SetDepth(int atIndex, GridSize size) {
      SetSizeAlongAxis(2, atIndex, size);
    }

    public void SetSizeAlongAxis(int axis, int atIndex, GridSize size) {
      var list = GetSizes(axis);
      list[atIndex] = size;
      SetDirty();
    }

    public int GetAxisA(int viewAxis) {
      switch (viewAxis) {
        case 0:
          return 2;
        case 1:
          return 2;
        case 2:
          return 0;
        default:
          throw new ArgumentOutOfRangeException(AXIS_RANGE_EXCEPTION_MESSAGE);
      }
    }

    public int GetAxisB(int viewAxis) {
      switch (viewAxis) {
        case 0:
          return 1;
        case 1:
          return 0;
        case 2:
          return 1;
        default:
          throw new ArgumentOutOfRangeException(AXIS_RANGE_EXCEPTION_MESSAGE);
      }
    }

    public void GetEdgeA(int viewAxis, int viewSign, int index, out Vector3 l0, out Vector3 l1) {
      int axisA = GetAxisA(viewAxis);
      int axisB = GetAxisB(viewAxis);

      float posA = GetSizes(axisA).Take(index).Sum(w => w.CachedFinalSize) + CurrentMin[axisA];
      float posB0 = CurrentMin[axisB];
      float posB1 = CurrentMax[axisB];
      float posC = viewSign == 1 ? CurrentMin[viewAxis] : CurrentMax[viewAxis];

      l0 = Vector3.zero;
      l0[axisA] = posA;
      l0[axisB] = posB0;
      l0[viewAxis] = posC;
      l0 = transform.TransformPoint(l0);

      l1 = Vector3.zero;
      l1[axisA] = posA;
      l1[axisB] = posB1;
      l1[viewAxis] = posC;
      l1 = transform.TransformPoint(l1);
    }

    public void GetEdgeB(int viewAxis, int viewSign, int index, out Vector3 l0, out Vector3 l1) {
      int axisA = GetAxisA(viewAxis);
      int axisB = GetAxisB(viewAxis);

      float posB = GetSizes(axisB).Take(index).Sum(w => w.CachedFinalSize) + CurrentMin[axisB];
      float posA0 = CurrentMin[axisA];
      float posA1 = CurrentMax[axisA];
      float posC = viewSign == 1 ? CurrentMin[viewAxis] : CurrentMax[viewAxis];

      l0 = Vector3.zero;
      l0[axisA] = posA0;
      l0[axisB] = posB;
      l0[viewAxis] = posC;
      l0 = transform.TransformPoint(l0);

      l1 = Vector3.zero;
      l1[axisA] = posA1;
      l1[axisB] = posB;
      l1[viewAxis] = posC;
      l1 = transform.TransformPoint(l1);
    }

    [Serializable]
    public struct GridSize {

      public GridSizeMode Mode;

      [SerializeField]
      private OCValue _value;
      public OCValue Value {
        get => _value;
        set => _value = value;
      }

      [NonSerialized]
      internal float CachedMeters;
      [NonSerialized]
      internal float CachedProposedSize;
      [NonSerialized]
      internal float CachedFinalSize;

      public GridSize(GridSizeMode mode, OCValue value) {
        Mode = mode;
        _value = value;

        CachedMeters = 0;
        CachedProposedSize = 0;
        CachedFinalSize = 0;

#if UNITY_EDITOR
        HasEditorOverride = false;
        EditorOverride = default;
#endif
      }

      public static GridSize Explicit(OCValue size) {
        return new GridSize(GridSizeMode.Explicit, size);
      }

      public static GridSize Fractional(OCValue fraction) {
        return new GridSize(GridSizeMode.Fractional, fraction);
      }

#if UNITY_EDITOR
      //Measured in meters, used at edit time when adjusting the grid span values so that
      //the serialized value is not being written to constantly
      [NonSerialized]
      internal bool HasEditorOverride;
      [NonSerialized]
      internal float EditorOverride;
#endif

      internal GridSize WithCached<T>(T context) where T : IOCUnitsContext {
        var size = this;
#if UNITY_EDITOR
        if (HasEditorOverride) {
          size.CachedMeters = EditorOverride;
        } else
#endif
                {
          size.CachedMeters = _value.GetMeters(context);
        }
        return size;
      }

      public float MinSize {
        get {
          switch (Mode) {
            default:
            case GridSizeMode.Fractional:
              return 0;
            case GridSizeMode.Explicit:
              return CachedMeters;
          }
        }
      }

#if UNITY_EDITOR
      [CustomPropertyDrawer(typeof(GridSize))]
      public class Drawer : PropertyDrawer {

        public override void OnGUI(Rect position, SerializedProperty property, GUIContent label) {
          Rect left, right;

          left = position;
          left.width -= 100;

          right = position;
          right.x = position.xMax - 100;
          right.width = 100;

          EditorGUI.PropertyField(left, property.FindPropertyRelative(nameof(_value)), label);
          EditorGUI.PropertyField(right, property.FindPropertyRelative(nameof(Mode)), GUIContent.none);
        }

        public override float GetPropertyHeight(SerializedProperty property, GUIContent label) {
          return EditorGUIUtility.singleLineHeight;
        }
      }
#endif
    }

    public enum GridSizeMode {
      Explicit,
      Fractional
    }

    protected virtual void Reset() {
#if UNITY_EDITOR
      _widths.Add(new GridSize() { Value = 100.AsPixels() });
      _heights.Add(new GridSize() { Value = 100.AsPixels() });
#endif
    }

    protected override void OnValidate() {
#if UNITY_EDITOR
      void ValidateSizes(List<GridSize> sizes) {
        for (int i = 0; i < sizes.Count; i++) {
          var size = sizes[i];
          size.Value = size.Value < 0 ? new OCValue(0, size.Value.Units) : size.Value;
          size.EditorOverride = size.EditorOverride < 0 ? 0 : size.EditorOverride;
          sizes[i] = size;
        }
      }

      ValidateSizes(_widths);
      ValidateSizes(_heights);
      ValidateSizes(_depths);
#endif

      base.OnValidate();
    }

    protected override void OnDestroyLogic(ref Logic logic, ref OCLayoutInset.AttachLogic<AttachStruct> attachLogic) {
      base.OnDestroyLogic(ref logic, ref attachLogic);

      if (logic.Widths.IsCreated) {
        logic.Widths.Dispose();
      }
      if (logic.Heights.IsCreated) {
        logic.Heights.Dispose();
      }
      if (logic.Depths.IsCreated) {
        logic.Depths.Dispose();
      }
    }

    protected override void OnUpdateLogic(ref Logic logic, ref OCLayoutInset.AttachLogic<AttachStruct> attachLogic) {
      void Update(ref NativeArray<GridSize> array, List<GridSize> list) {
        if (array.Length != list.Count) {
          if (array.IsCreated) {
            array.Dispose();
          }

          array = new NativeArray<GridSize>(list.Count, Allocator.Persistent);
        }

        for (int i = 0; i < array.Length; i++) {
          array[i] = list[i];
        }
      }

      Update(ref logic.Widths, _widths);
      Update(ref logic.Heights, _heights);
      Update(ref logic.Depths, _depths);

      logic.Ctx = UnitsContext;
    }

    protected internal override void OnLayoutUpdate() {
      base.OnLayoutUpdate();

      void CopyBack(NativeArray<GridSize> src, List<GridSize> list) {
        for (int i = 0; i < src.Length; i++) {
          list[i] = src[i];
        }
      }

      var logic = LogicInstance;
      CopyBack(logic.Widths, _widths);
      CopyBack(logic.Heights, _heights);
      CopyBack(logic.Depths, _depths);
    }

    public struct Logic : ILayoutLogic<AttachStruct> {

      public NativeArray<GridSize> Widths;
      public NativeArray<GridSize> Heights;
      public NativeArray<GridSize> Depths;
      public OCUnitsContext.Native Ctx;

      public void LayoutPass1(Pass1Data<AttachStruct> children, out Vector3 minSize, out Vector3 maxSize) {
        minSize = maxSize = Vector3.zero;

        for (int i = 0; i < Widths.Length; i++) {
          Widths[i] = Widths[i].WithCached(Ctx);

          minSize.x += Widths[i].MinSize;
          maxSize.x += Widths[i].CachedMeters;
        }

        for (int i = 0; i < Heights.Length; i++) {
          Heights[i] = Heights[i].WithCached(Ctx);

          minSize.y += Heights[i].MinSize;
          maxSize.y += Heights[i].CachedMeters;
        }

        for (int i = 0; i < Depths.Length; i++) {
          Depths[i] = Depths[i].WithCached(Ctx);

          minSize.z += Depths[i].MinSize;
          maxSize.z += Depths[i].CachedMeters;
        }
      }

      public void LayoutPass2(Pass2Data<AttachStruct> children, Vector3 minSize, Vector3 maxSize, Vector3 proposedSize) {
        float totalWidthWeight = 0.0f;
        float totalHeightWeight = 0.0f;
        float totalDepthWeight = 0.0f;

        for (int i = 0; i < Widths.Length; i++) {
          if (Widths[i].Mode == GridSizeMode.Fractional) {
            totalWidthWeight += Widths[i].CachedMeters;
          }
        }

        for (int i = 0; i < Heights.Length; i++) {
          if (Heights[i].Mode == GridSizeMode.Fractional) {
            totalHeightWeight += Heights[i].CachedMeters;
          }
        }

        for (int i = 0; i < Depths.Length; i++) {
          if (Depths[i].Mode == GridSizeMode.Fractional) {
            totalDepthWeight += Depths[i].CachedMeters;
          }
        }

        if (totalWidthWeight <= 0) totalWidthWeight = 1.0f;
        if (totalHeightWeight <= 0) totalHeightWeight = 1.0f;
        if (totalDepthWeight <= 0) totalDepthWeight = 1.0f;

        float availableWidth = Mathf.Max(0, proposedSize.x - minSize.x);
        float availableHeight = Mathf.Max(0, proposedSize.y - minSize.y);
        float availableDepth = Mathf.Max(0, proposedSize.z - minSize.z);

        void CalculateProposedSizes(NativeArray<GridSize> sizes, float availableSize, float totalWeight) {
          for (int i = 0; i < sizes.Length; i++) {
            var size = sizes[i];
            switch (size.Mode) {
              case GridSizeMode.Explicit:
                size.CachedProposedSize = size.CachedMeters;
                break;
              case GridSizeMode.Fractional:
                size.CachedProposedSize = availableSize * size.CachedMeters / totalWeight;
                break;
            }
            sizes[i] = size;
          }
        }

        CalculateProposedSizes(Widths, availableWidth, totalWidthWeight);
        CalculateProposedSizes(Heights, availableHeight, totalHeightWeight);
        CalculateProposedSizes(Depths, availableDepth, totalDepthWeight);

        for (int i = 0; i < children.Length; i++) {
          float CalcProposedForChild(NativeArray<GridSize> sizes, OCGridAttachData.GridRange range) {
            float sum = 0;
            for (int j = range.Min; j < range.Max; j++) {
              sum += sizes[j].CachedProposedSize;
            }
            return sum;
          }

          Vector3 childProposed;
          childProposed.x = CalcProposedForChild(Widths, children.Data[i].XRange);
          childProposed.y = CalcProposedForChild(Heights, children.Data[i].YRange);
          childProposed.z = CalcProposedForChild(Depths, children.Data[i].ZRange);

          children.ProposedSizes[i] = childProposed;
        }
      }

      public void LayoutPass3(Pass3Data<AttachStruct> children, Vector3 minSize, Vector3 maxSize, Vector3 proposedSize, out Vector3 finalSize) {
        finalSize = minSize;
      }

      public void LayoutPass4(Pass4Data<AttachStruct> children, Vector3 minSize, Vector3 maxSize, Vector3 proposedSize, Vector3 finalSize, ref LayoutTransform transform) {
        float totalWidthWeight = Widths.Where(w => w.Mode == GridSizeMode.Fractional).Sum(w => w.CachedMeters);
        float totalHeightWeight = Heights.Where(w => w.Mode == GridSizeMode.Fractional).Sum(w => w.CachedMeters);
        float totalDepthWeight = Depths.Where(w => w.Mode == GridSizeMode.Fractional).Sum(w => w.CachedMeters);

        if (totalWidthWeight <= 0) totalWidthWeight = 1.0f;
        if (totalHeightWeight <= 0) totalHeightWeight = 1.0f;
        if (totalDepthWeight <= 0) totalDepthWeight = 1.0f;

        float extraWidth = Mathf.Max(0, (transform.MaxCorner - transform.MinCorner).x - minSize.x);
        float extraHeight = Mathf.Max(0, (transform.MaxCorner - transform.MinCorner).y - minSize.y);
        float extraDepth = Mathf.Max(0, (transform.MaxCorner - transform.MinCorner).z - minSize.z);

        void CalculateCellSizes(NativeArray<GridSize> sizes, float extraSize, float totalWeight) {
          for (int i = 0; i < sizes.Length; i++) {
            var size = sizes[i];
            switch (size.Mode) {
              case GridSizeMode.Explicit:
                size.CachedFinalSize = size.CachedMeters;
                break;
              case GridSizeMode.Fractional:
                size.CachedFinalSize = extraSize * size.CachedMeters / totalWeight;
                break;
            }
            sizes[i] = size;
          }
        }

        CalculateCellSizes(Widths, extraWidth, totalWidthWeight);
        CalculateCellSizes(Heights, extraHeight, totalHeightWeight);
        CalculateCellSizes(Depths, extraDepth, totalDepthWeight);

        for (int i = 0; i < children.Length; i++) {
          float CalcSum(NativeArray<GridSize> sizes, int bound) {
            float sum = 0;
            for (int j = 0; j < bound; j++) {
              sum += sizes[j].CachedFinalSize;
            }
            return sum;
          }

          Vector3 childProposedMin;
          Vector3 childProposedMax;
          childProposedMin.x = CalcSum(Widths, children.Data[i].XRange.Min);
          childProposedMin.y = CalcSum(Heights, children.Data[i].YRange.Min);
          childProposedMin.z = CalcSum(Depths, children.Data[i].ZRange.Min);

          childProposedMax.x = CalcSum(Widths, children.Data[i].XRange.Max);
          childProposedMax.y = CalcSum(Heights, children.Data[i].YRange.Max);
          childProposedMax.z = CalcSum(Depths, children.Data[i].ZRange.Max);

          Vector3 childMin = childProposedMin + transform.MinCorner - transform.LocalPosition;
          Vector3 childMax = childProposedMax + transform.MinCorner - transform.LocalPosition;

          children.Transforms[i] = new LayoutTransform() {
            MinCorner = childMin,
            MaxCorner = childMax
          };
        }
      }
    }

    public struct AttachStruct : IAttachStruct, IAttachData<OCLayoutInset.AttachStruct> {
      public OCLayoutInset.AttachStruct InsetData;
      public OCGridAttachData.GridRange XRange;
      public OCGridAttachData.GridRange YRange;
      public OCGridAttachData.GridRange ZRange;

      public void GetAttachStruct(out OCLayoutInset.AttachStruct t) {
        t = InsetData;
      }
    }
  }
}
