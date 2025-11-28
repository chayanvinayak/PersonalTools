// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using UnityEngine;

namespace OSIG.Tools.Layout.SmartPlacement {

  [RequireComponent(typeof(OCLayoutStack))]
  public class OCStackSmartPlacement : OCLayoutSmartPlacementBehaviourBase<OCStackAttachData> {

    private OCLayoutStack _stack;

    protected override void Awake() {
      base.Awake();

      _stack = GetComponent<OCLayoutStack>();
    }

    protected override void OnUpdatePlacement() {
      base.OnUpdatePlacement();

      //The stack layout component does not drive rotation, and so if the smart placement
      //requests rotation, we will simply directly apply it to the component
      if (Target.HasSetRotation) {
        Target.Component.transform.localRotation = Target.LocalRotation;
      }

      var children = _stack.Children;
      var axis = _stack.Axis;

      //Nothing to do if target is the only one in the stack
      if (children.Count <= 1) {
        return;
      }

      int targetIndex = Target.Component.transform.GetSiblingIndex();
      bool isNegToPos = _stack.IsNegativeToPositive;

      //Index of the youngest child that should come after us
      int nextChildIndex = -1;

      for (int i = 0; i < children.Count; i++) {
        if (Target.Component == children[i]) {
          continue;
        }

        var child = children[i];
        var childCenter = child.CurrentPosition + (child.CurrentMin + child.CurrentMax) * 0.5f;
        if (childCenter[axis] > Target.LocalPosition[axis] == isNegToPos) {
          nextChildIndex = i;
          break;
        }
      }

      //Index to insert ourselves into
      int insertionIndex;
      if (nextChildIndex == -1) {
        //If there is no child greater than us, we should come last
        //insert ourselves after the last child
        insertionIndex = children[children.Count - 1].transform.GetSiblingIndex() + 1;
      } else {
        //Otherwise, insert ourselves right before the next child
        //this will shift the next child over by 1
        insertionIndex = children[nextChildIndex].transform.GetSiblingIndex();
      }

      //If our current index is less than the insertion index, we shift it up by 1
      //When we remove the target in prep to insert, this will shift all higher indices
      //so we need to account for that
      if (targetIndex < insertionIndex) {
        insertionIndex--;
      }

      if (insertionIndex != targetIndex) {
        Target.Component.transform.SetSiblingIndex(insertionIndex);
      }
    }
  }
}
