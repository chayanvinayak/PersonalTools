// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using UnityEditor;
using OSIG.Tools.Utility;

namespace OSIG.Tools.StateMachines {

  [CanEditMultipleObjects]
  [CustomEditor(typeof(StateMachineReferenceBehaviourBase), editorForChildClasses: true)]
  public class StateMachineReferenceBehaviourBaseEditor : EditorBase {

    private SerializedProperty componentProp;

    protected override void OnEnable() {
      base.OnEnable();

      componentProp = serializedObject.FindProperty(StateMachineReferenceBehaviourBase.TARGET_COMPONENT_PROPERTY_NAME);
    }

    protected override void OnBeforeInspector() {
      base.OnBeforeInspector();

      if (!componentProp.hasMultipleDifferentValues &&
          componentProp.objectReferenceValue is IStateMachineContainer beh &&
          beh.Machine is StateMachine machine) {
        StateRef.PushContext(machine.StateRefContext);
        LayerRef.PushContext(machine.LayerRefContext);
      } else {
        StateRef.PushContext(null);
        LayerRef.PushContext(null);
      }
    }

    protected override void OnAfterInspector(bool anyPropertiesModified) {
      base.OnAfterInspector(anyPropertiesModified);

      StateRef.PopContext();
      LayerRef.PopContext();
    }
  }
}
