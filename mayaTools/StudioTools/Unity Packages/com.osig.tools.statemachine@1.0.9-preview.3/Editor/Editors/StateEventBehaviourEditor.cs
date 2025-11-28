// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using UnityEditor;

namespace OSIG.Tools.StateMachines {

  [CanEditMultipleObjects]
  [CustomEditor(typeof(StateEventBehaviour))]
  public class StateEventBehaviourEditor : StateMachineReferenceBehaviourBaseEditor {

    protected override void OnEnable() {
      base.OnEnable();

      Draw(StateEventBehaviour.INCLUDE_CHILDREN_STATES_PROPERTY_NAME, prop => {
        if (StateUtils.AnyStateHasChildren(StateRef.Context)) {
          EditorGUILayout.PropertyField(prop);
        }
      });
    }
  }
}
