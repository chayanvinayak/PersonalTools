// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System.Linq;
using UnityEditor;
using OSIG.Tools.Utility;

namespace OSIG.Tools.StateMachines {

  [CanEditMultipleObjects]
  [CustomEditor(typeof(StateMachineBehaviour))]
  public class StateMachineBehaviourEditor : EditorBase {

    protected override void OnBeforeInspector() {
      base.OnBeforeInspector();

      var machine = targets.OfType<StateMachineBehaviour>().
                            Select(t => t.Machine).
                            Distinct().
                            SingleOrDefault();

      StateRef.PushContext(machine?.StateRefContext);
    }

    protected override void OnAfterInspector(bool anyPropertiesModified) {
      base.OnAfterInspector(anyPropertiesModified);

      StateRef.PopContext();
    }
  }
}
