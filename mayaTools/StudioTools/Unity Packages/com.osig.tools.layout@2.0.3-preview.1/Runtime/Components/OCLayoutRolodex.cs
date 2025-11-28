// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using UnityEngine;

namespace OSIG.Tools.Layout {
  using OSIG.Tools.Layout.Internals;
  using Units;

  public enum RolodexTransitionInType {
    Scroll,
    Sticky
  }

  public enum RolodexTransitionOutType {
    Scroll,
    Sticky,
    Scale,
    MoveBack
  }

  public enum RolodexFadeType {
    None,
    FadeIn,
    FadeOut,
    FadeInAndOut
  }

  [AddComponentMenu("OC Layout/OC Layout Rolodex")]
  public class OCLayoutRolodex : OCLayoutComponentGeneric<OCLayoutRolodex.AttachStruct, OCLayoutInset.AttachLogic<OCLayoutRolodex.AttachStruct>, OCRolodexAttachData> {

    [SerializeField]
    private OCValue _moveBackDistance = 100.AsPixels();

    [Tooltip("The amount to scroll this rolodex.")]
    [SerializeField]
    private OCValue _scrollDistance;

    private float _pageHeight = 0;

    public void SetScrollDistance(float pixels) {
      SetScrollDistance(pixels.AsPixels());
    }

    public void SetScrollDistance(string value) {
      SetScrollDistance(OCValue.Parse(value));
    }

    public void SetScrollDistance(OCValue value) {
      _scrollDistance = value;
      SetDirty();
    }

    public OCValue GetScrollDistance() {
      return _scrollDistance;
    }

    public void SetScrollPercent(float percent) {
      SetPage(percent * (Children.Count - 1));
    }

    public float GetScrollPercent() {
      if (Children.Count <= 1) {
        return 0;
      } else {
        return GetPage() / (Children.Count - 1);
      }
    }

    public void SetPage(float percent) {
      _scrollDistance.SetFromMeters(UnitsContext, percent * _pageHeight);
      SetDirty();
    }

    public float GetPage() {
      if (Mathf.Approximately(_pageHeight, 0)) {
        return 0;
      } else {
        return _scrollDistance.GetMeters(UnitsContext) / _pageHeight;
      }
    }

    public void SetMoveBackDistance(float pixels) {
      SetMoveBackDistance(pixels.AsPixels());
    }

    public void SetMoveBackDistance(string value) {
      SetMoveBackDistance(OCValue.Parse(value));
    }

    public void SetMoveBackDistance(OCValue value) {
      _moveBackDistance = value;
      SetDirty();
    }

    public OCValue GetMoveBackDistance() {
      return _moveBackDistance;
    }

    public float GetTotalScrollLength() {
      return _pageHeight;
    }

    public override void LayoutPass1(Pass1Data<AttachStruct> children, out Vector3 minSize, out Vector3 maxSize) {
      minSize = maxSize = Vector3.zero;
      for (int i = 0; i < children.Length; i++) {
        minSize = Vector3.Max(minSize, children.MinSizes[i]);
        maxSize = Vector3.Max(maxSize, children.MaxSizes[i]);
      }
    }

    public override void LayoutPass2(Pass2Data<AttachStruct> children, Vector3 minSize, Vector3 maxSize, Vector3 proposedSize) {
      for (int i = 0; i < children.Length; i++) {
        children.ProposedSizes[i] = proposedSize;
      }
    }

    public override void LayoutPass3(Pass3Data<AttachStruct> children, Vector3 minSize, Vector3 maxSize, Vector3 proposedSize, out Vector3 finalSize) {
      finalSize = Vector3.zero;
      for (int i = 0; i < children.Length; i++) {
        finalSize = Vector3.Max(finalSize, children.FinalSizes[i]);
      }
    }

    public override void LayoutPass4(Pass4Data<AttachStruct> children, Vector3 minSize, Vector3 maxSize, Vector3 proposedSize, Vector3 finalSize, ref LayoutTransform transform) {
      Vector2 size = transform.MaxCorner - transform.MinCorner;
      _pageHeight = size.y;
      float minSide = Mathf.Min(size.x, size.y);

      float offset = _scrollDistance.GetMeters(UnitsContext);

      var attachChildren = AttachChildren;

      for (int i = 0; i < children.Length; i++) {
        float pageStartTransitionIn = (i - 1) * _pageHeight;
        float pageEndTransitionIn = (i + 0) * _pageHeight;
        float pageStartTransitionOut = (i + 0) * _pageHeight;
        float pageEndTransitionOut = (i + 1) * _pageHeight;

        float transitionInPercent = Mathf.InverseLerp(pageStartTransitionIn, pageEndTransitionIn, offset);
        float transitionOutPercent = Mathf.InverseLerp(pageStartTransitionOut, pageEndTransitionOut, offset);

        float fadeValue = 0;
        switch (children.Data[i].Fade) {
          case RolodexFadeType.None:
            fadeValue = 1;
            break;
          case RolodexFadeType.FadeIn:
            fadeValue = transitionInPercent;
            break;
          case RolodexFadeType.FadeOut:
            fadeValue = 1 - transitionOutPercent;
            break;
          case RolodexFadeType.FadeInAndOut:
            fadeValue = Mathf.Min(transitionInPercent, 1 - transitionOutPercent);
            break;
        }

        if (transitionInPercent == 0 || transitionOutPercent == 1) {
          fadeValue = 0;
        }

        attachChildren[i].UpdateFadeValue(fadeValue);

        var childTransform = new LayoutTransform() {
          MinCorner = transform.MinCorner - transform.LocalPosition,
          MaxCorner = transform.MaxCorner - transform.LocalPosition
        };

        if (transitionOutPercent > 0) {
          switch (children.Data[i].TransitionOut) {
            case RolodexTransitionOutType.Scroll:
              childTransform.MinCorner.y += Mathf.Lerp(0, _pageHeight, transitionOutPercent);
              childTransform.MaxCorner.y += Mathf.Lerp(0, _pageHeight, transitionOutPercent);
              break;
            case RolodexTransitionOutType.Scale:
              childTransform.MinCorner += new Vector3(0.5f, 0.5f, 0) * minSide * transitionOutPercent;
              childTransform.MaxCorner -= new Vector3(0.5f, 0.5f, 0) * minSide * transitionOutPercent;
              break;
            case RolodexTransitionOutType.MoveBack:
              float moveBackMeters = _moveBackDistance.GetMeters(UnitsContext);
              childTransform.MinCorner.z += Mathf.Lerp(0, moveBackMeters, transitionOutPercent);
              childTransform.MaxCorner.z += Mathf.Lerp(0, moveBackMeters, transitionOutPercent);
              break;
          }
        } else {
          switch (children.Data[i].TransitionIn) {
            case RolodexTransitionInType.Scroll:
              childTransform.MinCorner.y -= Mathf.Lerp(_pageHeight, 0, transitionInPercent);
              childTransform.MaxCorner.y -= Mathf.Lerp(_pageHeight, 0, transitionInPercent);
              break;
          }
        }

        children.Transforms[i] = childTransform;
      }
    }

    public struct AttachStruct : IAttachStruct, IAttachData<OCLayoutInset.AttachStruct> {
      public OCLayoutInset.AttachStruct InsetStruct;
      public RolodexTransitionInType TransitionIn;
      public RolodexTransitionOutType TransitionOut;
      public RolodexFadeType Fade;

      public void GetAttachStruct(out OCLayoutInset.AttachStruct t) {
        t = InsetStruct;
      }
    }
  }
}
