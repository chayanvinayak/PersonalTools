// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using UnityEditor;
using OSIG.Tools.Utility;

namespace OSIG.Tools.StateMachines {

  [CustomEditor(typeof(StateMachineDefinitionComponent), editorForChildClasses: true, isFallback = true)]
  public class StateMachineDefinitionComponentEditor : EditorBase {

    protected override void OnEnable() {
      base.OnEnable();

      if (serializedObject.FindProperty("_perStateData") != null) {
        Hide("_perStateData");
      }
    }
  }
}
