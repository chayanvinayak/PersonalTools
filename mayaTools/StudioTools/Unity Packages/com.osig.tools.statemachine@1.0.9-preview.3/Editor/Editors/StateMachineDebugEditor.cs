// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System.Linq;
using UnityEditor;
using OSIG.Tools.Utility;

namespace OSIG.Tools.StateMachines {

  [CanEditMultipleObjects]
  [CustomEditor(typeof(StateMachineDebug))]
  public class StateMachineDebugEditor : EditorBase {

    private const string MSG = "The StateMachineDebug component should be placed on a " +
                               "gameObject with a StateMachine to allow the debugging of " +
                               "that state machine.";

    protected override void OnBeforeInspector() {
      base.OnBeforeInspector();

      if (targets.Cast<StateMachineDebug>().
                  Select(t => t.GetComponents<IStateMachineContainer>()).
                  Any(c => c.Length == 0)) {
        EditorGUILayout.HelpBox(MSG, MessageType.Warning);
      }
    }
  }
}
