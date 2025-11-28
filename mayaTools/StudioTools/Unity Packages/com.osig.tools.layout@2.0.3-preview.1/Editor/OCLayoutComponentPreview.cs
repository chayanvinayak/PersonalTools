// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

#if UNITY_EDITOR
using UnityEngine;
using UnityEditor;

namespace OSIG.Tools.Layout.Internals {

  [CustomPreview(typeof(GameObject))]
  public class OCLayoutComponentPreview : ObjectPreview {

    private GUIContent _title;
    private GUIStyle _style;

    public override void Initialize(Object[] targets) {
      base.Initialize(targets);

      _style = new GUIStyle(EditorStyles.label);
      _style.normal.textColor = new Color(0.7f, 0.7f, 0.7f, 1);
    }

    public override GUIContent GetPreviewTitle() {
      if (_title == null) {
        _title = new GUIContent("Layout Debug Info");
      }
      return _title;
    }

    public override bool HasPreviewGUI() {
      GameObject go = target as GameObject;
      if (go == null) {
        return false;
      }

      OCLayoutComponentBase jc = go.GetComponent<OCLayoutComponentBase>();
      if (jc == null) {
        return false;
      }

      return true;
    }

    public override void OnPreviewGUI(Rect r, GUIStyle background) {
      if (Event.current.type != EventType.Repaint)
        return;

      OCLayoutComponentBase jc = (target as GameObject).GetComponent<OCLayoutComponentBase>();
      OCLayoutAttachData jad = (target as GameObject).GetComponent<OCLayoutAttachData>();

      Rect line = r;
      r.height = EditorGUIUtility.singleLineHeight;

      EditorGUI.LabelField(r, "Layout Data:", _style);
      r.y += EditorGUIUtility.singleLineHeight;

      showValue(ref r, "Min Size", jc.DebugData.MinimumSize);
      showValue(ref r, "Max Size", jc.DebugData.MaxumumSize);
      showValue(ref r, "Proposed Size", jc.DebugData.ProposedSize);
      showValue(ref r, "Final Size", jc.DebugData.FinalSize);
      showValue(ref r, "Min Extent", jc.CurrentMin);
      showValue(ref r, "Max Extent", jc.CurrentMax);

      if (jad != null) {
        r.y += EditorGUIUtility.singleLineHeight;
        EditorGUI.LabelField(r, "Attach Data:", _style);
        r.y += EditorGUIUtility.singleLineHeight;

        showValue(ref r, "Min Size", jc.DebugData.AttachMinimumSize);
        showValue(ref r, "Max Size", jc.DebugData.AttachMaximumSize);
        showValue(ref r, "Proposed Size", jc.DebugData.AttachProposedSize);
        showValue(ref r, "Final Size", jc.DebugData.AttachFinalSize);
      }
    }


    private void showValue(ref Rect r, string title, int value) {
      Rect quarter = r;
      quarter.width /= 4;

      EditorGUI.LabelField(quarter, title, _style);
      quarter.x += quarter.width;

      EditorGUI.LabelField(quarter, value.ToString(), _style);
      quarter.x += quarter.width;

      r.y += EditorGUIUtility.singleLineHeight;
    }

    private void showValue(ref Rect r, string title, Vector3 value) {
      Rect quarter = r;
      quarter.width /= 4;

      EditorGUI.LabelField(quarter, title, _style);
      quarter.x += quarter.width;

      EditorGUI.LabelField(quarter, value.x.ToString(), _style);
      quarter.x += quarter.width;

      EditorGUI.LabelField(quarter, value.y.ToString(), _style);
      quarter.x += quarter.width;

      EditorGUI.LabelField(quarter, value.z.ToString(), _style);
      quarter.x += quarter.width;

      r.y += EditorGUIUtility.singleLineHeight;
    }
  }
}
#endif
