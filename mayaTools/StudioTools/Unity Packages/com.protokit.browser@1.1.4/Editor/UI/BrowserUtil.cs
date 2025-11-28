// (c) Facebook, Inc. and its affiliates. Confidential and proprietary.

using UnityEngine;
using UnityEditor;

namespace Protokit.Browser {

  public static class BrowserUtil {

    /// <summary>
    /// A static pre-allocated array with a single option of GUILayout.ExpandWidth(false).
    /// You can use this in GUILayout calls to avoid the automatic allocation of a params
    /// array when passing in this specific gui layout option.
    /// </summary>
    public static readonly GUILayoutOption[] NoExpandWidth = new GUILayoutOption[] {
        GUILayout.ExpandWidth(false)
    };

    /// <summary>
    /// Draws a loading spinner.  Participates in the automatic GUILayout process.
    /// </summary>
    public static void LoadingSpinnerOnGUI() {
      int frame = (int)(Time.realtimeSinceStartup * 15 % 12);
      var spinContent = EditorGUIUtility.IconContent($"d_WaitSpin{frame.ToString().PadLeft(2, '0')}");
      GUILayout.Box(spinContent, GUIStyle.none);
    }
  }
}
