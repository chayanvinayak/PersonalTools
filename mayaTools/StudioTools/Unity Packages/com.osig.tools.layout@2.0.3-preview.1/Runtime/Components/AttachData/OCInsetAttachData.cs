// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System;
using UnityEngine;

namespace OSIG.Tools.Layout {
  using Units;
  using Internals;
  using UnityEngine.Serialization;

  [AddComponentMenu("")]
  public class OCInsetAttachData : OCLayoutAttachData, IAttachData<OCLayoutInset.AttachStruct> {

    [SerializeField]
    [FormerlySerializedAs("Padding")]
    private OCLayoutPadding _padding = OCLayoutPadding.Default;

    [Obsolete("The Padding property is deprecated, use the various setters instead.")]
    public ref OCLayoutPadding Padding {
      get {
        SetDirty();
        return ref _padding;
      }
    }

    #region PADDING GETTERS AND SETTERS

    public void SetPaddingX(float pixels) {
      SetPaddingX(pixels.AsPixels());
    }

    public void SetPaddingX(string value) {
      SetPaddingX(OCValue.Parse(value));
    }

    public void SetPaddingX(OCValue value) {
      _padding.Type = OCLayoutPadding.PaddingType.Relative;
      _padding.X.PaddingNeg = value;
      _padding.Y.PaddingPos = value;
      SetDirty();
    }

    public void SetPaddingY(float pixels) {
      SetPaddingY(pixels.AsPixels());
    }

    public void SetPaddingY(string value) {
      SetPaddingY(OCValue.Parse(value));
    }

    public void SetPaddingY(OCValue value) {
      _padding.Type = OCLayoutPadding.PaddingType.Relative;
      _padding.Y.PaddingNeg = value;
      _padding.Y.PaddingPos = value;
      SetDirty();
    }

    public void SetPaddingZ(float pixels) {
      SetPaddingZ(pixels.AsPixels());
    }

    public void SetPaddingZ(string value) {
      SetPaddingZ(OCValue.Parse(value));
    }

    public void SetPaddingZ(OCValue value) {
      _padding.Type = OCLayoutPadding.PaddingType.Relative;
      _padding.Z.PaddingNeg = value;
      _padding.Z.PaddingPos = value;
      SetDirty();
    }

    public void SetPaddingLeft(float pixels) {
      SetPaddingLeft(pixels.AsPixels());
    }

    public void SetPaddingLeft(string value) {
      SetPaddingLeft(OCValue.Parse(value));
    }

    public void SetPaddingLeft(OCValue value) {
      _padding.Type = OCLayoutPadding.PaddingType.Relative;
      _padding.X.PaddingNeg = value;
      SetDirty();
    }

    public OCValue GetPaddingLeft() {
      return _padding.X.PaddingNeg;
    }

    public float GetPixelPaddingLeft() {
      return _padding.X.PaddingNeg.GetPixels(UnitsContext);
    }

    public void SetPaddingRight(float pixels) {
      SetPaddingRight(pixels.AsPixels());
    }

    public void SetPaddingRight(string value) {
      SetPaddingRight(OCValue.Parse(value));
    }

    public void SetPaddingRight(OCValue value) {
      _padding.Type = OCLayoutPadding.PaddingType.Relative;
      _padding.X.PaddingPos = value;
      SetDirty();
    }

    public OCValue GetPaddingRight() {
      return _padding.X.PaddingPos;
    }

    public float GetPixelPaddingRight() {
      return _padding.X.PaddingPos.GetPixels(UnitsContext);
    }

    public void SetPaddingBottom(float pixels) {
      SetPaddingBottom(pixels.AsPixels());
    }

    public void SetPaddingBottom(string value) {
      SetPaddingBottom(OCValue.Parse(value));
    }

    public void SetPaddingBottom(OCValue value) {
      _padding.Type = OCLayoutPadding.PaddingType.Relative;
      _padding.Y.PaddingNeg = value;
      SetDirty();
    }

    public OCValue GetPaddingBotom() {
      return _padding.Y.PaddingNeg;
    }

    public float GetPixelPaddingBottom() {
      return _padding.Y.PaddingNeg.GetPixels(UnitsContext);
    }

    public void SetPaddingTop(float pixels) {
      SetPaddingTop(pixels.AsPixels());
    }

    public void SetPaddingTop(string value) {
      SetPaddingTop(OCValue.Parse(value));
    }

    public void SetPaddingTop(OCValue value) {
      _padding.Type = OCLayoutPadding.PaddingType.Relative;
      _padding.Y.PaddingPos = value;
      SetDirty();
    }

    public OCValue GetPaddingTop() {
      return _padding.Y.PaddingPos;
    }

    public float GetPixelPaddingTop() {
      return _padding.Y.PaddingPos.GetPixels(UnitsContext);
    }

    public void SetPaddingFront(float pixels) {
      SetPaddingFront(pixels.AsPixels());
    }

    public void SetPaddingFront(string value) {
      SetPaddingFront(OCValue.Parse(value));
    }

    public void SetPaddingFront(OCValue value) {
      _padding.Type = OCLayoutPadding.PaddingType.Relative;
      _padding.Z.PaddingNeg = value;
      SetDirty();
    }

    public OCValue GetPaddingFront() {
      return _padding.Z.PaddingNeg;
    }

    public float GetPixelPaddingFront() {
      return _padding.Z.PaddingNeg.GetPixels(UnitsContext);
    }

    public void SetPaddingBack(float pixels) {
      SetPaddingBack(pixels.AsPixels());
    }

    public void SetPaddingBack(string value) {
      SetPaddingBack(OCValue.Parse(value));
    }

    public void SetPaddingBack(OCValue value) {
      _padding.Type = OCLayoutPadding.PaddingType.Relative;
      _padding.Z.PaddingPos = value;
      SetDirty();
    }

    public OCValue GetPaddingBack() {
      return _padding.Z.PaddingPos;
    }

    public float GetPixelPaddingBack() {
      return _padding.Z.PaddingPos.GetPixels(UnitsContext);
    }

    public void SetPadding2D(float pixels) {
      SetPaddingX(pixels);
      SetPaddingY(pixels);
    }

    public void SetPadding2D(string value) {
      SetPaddingX(value);
      SetPaddingY(value);
    }

    public void SetPadding2D(OCValue value) {
      SetPaddingX(value);
      SetPaddingY(value);
    }

    #endregion

    #region ALIGNMENT GETTERS AND SETTERS

    public void Set3DAlignment(OCLayoutPadding.Alignment alignment) {
      _padding.X.Alignment = alignment;
      _padding.Y.Alignment = alignment;
      _padding.Z.Alignment = alignment;
      SetDirty();
    }

    public void Set2DAlignment(OCLayoutPadding.Alignment alignment) {
      _padding.X.Alignment = alignment;
      _padding.Y.Alignment = alignment;
      SetDirty();
    }

    public void SetXAlignment(OCLayoutPadding.Alignment alignment) {
      _padding.X.Alignment = alignment;
      SetDirty();
    }

    public OCLayoutPadding.Alignment GetXAlignment() {
      return _padding.X.Alignment;
    }

    public void SetYAlignment(OCLayoutPadding.Alignment alignment) {
      _padding.Y.Alignment = alignment;
      SetDirty();
    }

    public OCLayoutPadding.Alignment GetYAlignment() {
      return _padding.Y.Alignment;
    }

    public void SetZAlignment(OCLayoutPadding.Alignment alignment) {
      _padding.Z.Alignment = alignment;
      SetDirty();
    }

    public OCLayoutPadding.Alignment GetZAlignment() {
      return _padding.Z.Alignment;
    }

    public void SetPaddingType(OCLayoutPadding.PaddingType type) {
      _padding.Type = type;
      SetDirty();
    }

    public OCLayoutPadding.PaddingType GetPaddingType() {
      return _padding.Type;
    }

    #endregion

    #region OFFSET GETTERS AND SETTERS

    public void Set3DOffset(float pixels) {
      Set3DOffset(pixels.AsPixels());
    }

    public void Set3DOffset(string value) {
      Set3DOffset(OCValue.Parse(value));
    }

    public void Set3DOffset(OCValue value) {
      _padding.Type = OCLayoutPadding.PaddingType.Absolute;
      _padding.X.Offset = value;
      _padding.Y.Offset = value;
      _padding.Z.Offset = value;
      SetDirty();
    }

    public void Set2DOffset(float pixels) {
      Set2DOffset(pixels.AsPixels());
    }

    public void Set2DOffset(string value) {
      Set2DOffset(OCValue.Parse(value));
    }

    public void Set2DOffset(OCValue value) {
      _padding.Type = OCLayoutPadding.PaddingType.Absolute;
      _padding.X.Offset = value;
      _padding.Y.Offset = value;
      SetDirty();
    }

    public void SetXOffset(float pixels) {
      SetXOffset(pixels.AsPixels());
    }

    public void SetXOffset(string value) {
      SetXOffset(OCValue.Parse(value));
    }

    public void SetXOffset(OCValue value) {
      _padding.Type = OCLayoutPadding.PaddingType.Absolute;
      _padding.X.Offset = value;
      SetDirty();
    }

    public OCValue GetXOffset() {
      return _padding.X.Offset;
    }

    public void SetYOffset(float pixels) {
      SetYOffset(pixels.AsPixels());
    }

    public void SetYOffset(string value) {
      SetYOffset(OCValue.Parse(value));
    }

    public void SetYOffset(OCValue value) {
      _padding.Type = OCLayoutPadding.PaddingType.Absolute;
      _padding.Y.Offset = value;
      SetDirty();
    }

    public OCValue GetYOffset() {
      return _padding.Y.Offset;
    }

    public void SetZOffset(float pixels) {
      SetZOffset(pixels.AsPixels());
    }

    public void SetZOffset(string value) {
      SetZOffset(OCValue.Parse(value));
    }

    public void SetZOffset(OCValue value) {
      _padding.Type = OCLayoutPadding.PaddingType.Absolute;
      _padding.Z.Offset = value;
      SetDirty();
    }

    public OCValue GetZOffset() {
      return _padding.Z.Offset;
    }

    #endregion

    #region PIVOT GETTERS AND SETTERS

    public void Set3DPivot(float value) {
      _padding.Type = OCLayoutPadding.PaddingType.Absolute;
      _padding.X.Pivot = value;
      _padding.Y.Pivot = value;
      _padding.Z.Pivot = value;
      SetDirty();
    }

    public void Set2DPivot(float value) {
      _padding.Type = OCLayoutPadding.PaddingType.Absolute;
      _padding.X.Pivot = value;
      _padding.Y.Pivot = value;
      SetDirty();
    }

    public void SetXPivot(float value) {
      _padding.Type = OCLayoutPadding.PaddingType.Absolute;
      _padding.X.Pivot = value;
      SetDirty();
    }

    public float GetXPivot(float value) {
      return _padding.X.Pivot = value;
    }

    public void SetYPivot(float value) {
      _padding.Type = OCLayoutPadding.PaddingType.Absolute;
      _padding.Y.Pivot = value;
      SetDirty();
    }

    public float GetYPivot(float value) {
      return _padding.Y.Pivot = value;
    }

    public void SetZPivot(float value) {
      _padding.Type = OCLayoutPadding.PaddingType.Absolute;
      _padding.Z.Pivot = value;
      SetDirty();
    }

    public float GetZPivot(float value) {
      return _padding.Z.Pivot = value;
    }

    #endregion

    public void GetAttachStruct(out OCLayoutInset.AttachStruct t) {
      t = new OCLayoutInset.AttachStruct() {
        Padding = _padding,
        Ctx = UnitsContext
      };
    }

    public override void CopyTo(OCLayoutAttachData other) {
      if (other is OCInsetAttachData data) {
        data._padding = _padding;
      }

      base.CopyTo(other);
    }
  }
}
