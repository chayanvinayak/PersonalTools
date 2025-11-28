// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using UnityEditor;

namespace OSIG.Tools.StateMachines {
  using Conditions = StateEnableDisableBehaviour.Conditions;

  [CanEditMultipleObjects]
  [CustomEditor(typeof(StateEnableDisableBehaviour))]
  public class StateMachineEnableDisableBehaviourEditor : StateMachineReferenceBehaviourBaseEditor {

    protected override void OnEnable() {
      base.OnEnable();

      var props = StateEnableDisableBehaviour.PropertyNames;

      Draw(props.INCLUDE_CHILD_STATES, DrawIncludeChildStates);

      Draw(props.ENABLE_WHEN, DrawEnableWhen);
    }

    private void DrawIncludeChildStates(SerializedProperty prop) {
      if (StateUtils.AnyStateHasChildren(StateRef.Context)) {
        EditorGUILayout.PropertyField(prop);
      }
    }

    private void DrawEnableWhen(SerializedProperty prop) {
      prop.intValue = (int)(Conditions)EditorGUILayout.EnumFlagsField(prop.displayName, (Conditions)prop.intValue);
    }
  }
}
