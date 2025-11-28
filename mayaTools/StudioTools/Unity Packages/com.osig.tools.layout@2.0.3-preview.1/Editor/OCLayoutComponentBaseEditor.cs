// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System.Linq;
using OSIG.Tools.Layout.Internals;
using OSIG.Tools.Utility;
using UnityEngine;
using UnityEditor;
using UnityEditor.EditorTools;

namespace OSIG.Tools.Layout {
  [CanEditMultipleObjects]
  [CustomEditor(typeof(OCLayoutComponentBase), editorForChildClasses: true)]
  public class OCLayoutComponentBaseEditor : EditorBase {
    private const float CLIP_RECT_OFFSET_X = -18;
    private const float CLIP_RECT_OFFSET_WIDTH = 22;

    private const string ADD_ATTACH_DATA_BUTTON = "    Add Attach Data    ";
    private const float ADD_ATTACH_DATA_BUTTON_HEIGHT = 21;

    private UnityEditor.Editor _attachDataEditor;

    protected override void OnEnable() {
      base.OnEnable();
      Defer(drawAttachData);
    }

    protected override void OnDisable() {
      base.OnDisable();

      DestroyImmediate(_attachDataEditor);
      _attachDataEditor = null;
    }

    protected virtual void BeforeAttachData() {
    }

    private void drawAttachData() {
      BeforeAttachData();

      OCLayoutAttachData[] attachData = targets.Cast<OCLayoutComponentBase>()
        .Select(j => j.GetComponent<OCLayoutAttachData>()).ToArray();

      bool isAttachDataValidForEditing = attachData.All(a => a != null) &&
                                         attachData.Length > 0 &&
                                         attachData.All(a => a.GetType() == attachData[0].GetType());

      if (isAttachDataValidForEditing) {
        CreateCachedEditor(attachData, null, ref _attachDataEditor);

        EditorGUILayout.Space();

        Rect rect = GUILayoutUtility.GetRect(1, EditorGUIUtility.singleLineHeight);

        Rect clipRect = rect;
        clipRect.x += CLIP_RECT_OFFSET_X;
        clipRect.width += CLIP_RECT_OFFSET_WIDTH;

        GUI.BeginClip(clipRect);

        //We move the title rect up by one to remove that extra separating line, making it
        //feel more like the attach data is part of the main component
        Rect titleRect = clipRect;
        titleRect.x = 0;
        titleRect.y = -1;
        EditorGUI.InspectorTitlebar(titleRect, false, attachData, false);

        GUI.EndClip();

        _attachDataEditor.serializedObject.Update();
        _attachDataEditor.OnInspectorGUI();
      } else if (attachData.All(a => a == null)) {
        EditorGUILayout.Space();

        using (new GUILayout.HorizontalScope()) {
          GUILayout.FlexibleSpace();
          if (GUILayout.Button(ADD_ATTACH_DATA_BUTTON, GUILayout.Height(ADD_ATTACH_DATA_BUTTON_HEIGHT))) {
            AddAttachData();
          }

          GUILayout.FlexibleSpace();
        }
      }
    }

    protected bool HasFrameBounds() {
      return targets.Length != 0;
    }

    protected Bounds OnGetFrameBounds() {
      Bounds b = CalcWorldBounds(targets.First() as OCLayoutComponentBase);
      foreach (var j in targets.Cast<OCLayoutComponentBase>().Skip(1)) {
        b.Encapsulate(CalcWorldBounds(j));
      }

      return b;
    }

    protected Bounds CalcWorldBounds(OCLayoutComponentBase component) {
      Bounds worldBounds = new Bounds(component.transform.position, Vector3.zero);
      for (int dx = -1; dx <= 1; dx += 2) {
        for (int dy = -1; dy <= 1; dy += 2) {
          for (int dz = -1; dz <= 1; dz += 2) {
            Vector3 localCorner = 0.5f * Vector3.Scale(component.CurrentSize, new Vector3(dx, dy, dz));
            Vector3 worldCorner = component.transform.TransformPoint(localCorner);
            worldBounds.Encapsulate(worldCorner);
          }
        }
      }

      return worldBounds;
    }

    protected void AddAttachData() {
      GenericMenu menu = new GenericMenu();

      foreach (var type in TypeCache.GetTypesDerivedFrom<OCLayoutAttachData>().OrderBy(t => t.Name)) {
        menu.AddItem(new GUIContent(type.Name), on: false, func: () => {
          foreach (var target in targets) {
            Undo.AddComponent((target as Component).gameObject, type);
          }
        });
      }

      menu.ShowAsContext();
    }

    #region Handles

    Transform currentTransform;
    float snap = .1f;
    public static float LineDotGaps = 3f;
    LineRect SnappedRect = new LineRect();
    LineRect currentRect;

    protected virtual void OnSceneGUI() {
      if (ToolManager.activeToolType == typeof(LayoutHandlesTool)) {
        DrawSizehandles();
      }
    }

    private void DrawSizehandles() {
      Handles.color = OCLayoutPreferences.HandlesEditColor;
      //window.Repaint();
      foreach (Transform g in Selection.transforms) {
        Transform Xform = g.GetComponent<Transform>();
        if (Xform == null || Xform.parent == null || Xform.localRotation != Quaternion.identity) {
          continue;
        }

        bool isSnapping = Event.current.modifiers == EventModifiers.Shift ? true : false;
        LineRect visualRect = new LineRect(Xform);
        DrawBorderRect(Xform, visualRect, isSnapping);

        //if (Event.current.type == EventType.MouseDown || Event.current.type == EventType.MouseUp)
        if (Event.current.type != EventType.MouseDrag) {
          currentRect = new LineRect(Xform);
        }

        UpdateBorderRect(Xform, currentRect, isSnapping);
        DrawSnaps(Xform, SnappedRect, isSnapping);
        DrawNeighbors(Xform, SnappedRect, isSnapping);
      }
    }

    void DrawBorderRect(Transform Xform, LineRect rectangle, bool isSnapping) {
      Handles.color = OCLayoutPreferences.HandlesEditColor;
      //Handles.DrawLines(rectangle.Rectlines);

      //Draw line with visualization of attach data alignments
      Handles.DrawLine(Xform.parent.TransformPoint(rectangle.Corner1), Xform.parent.TransformPoint(rectangle.Corner2),
        rectangle.LineThicknesses[0]);
      Handles.DrawLine(Xform.parent.TransformPoint(rectangle.Corner2), Xform.parent.TransformPoint(rectangle.Corner3),
        rectangle.LineThicknesses[1]);
      Handles.DrawLine(Xform.parent.TransformPoint(rectangle.Corner3), Xform.parent.TransformPoint(rectangle.Corner4),
        rectangle.LineThicknesses[2]);
      Handles.DrawLine(Xform.parent.TransformPoint(rectangle.Corner4), Xform.parent.TransformPoint(rectangle.Corner1),
        rectangle.LineThicknesses[3]);
      Handles.RectangleHandleCap(0, Xform.parent.TransformPoint(rectangle.Corner1), Xform.rotation,
        HandleUtility.GetHandleSize(Xform.parent.TransformPoint(rectangle.Corner1)) * OCLayoutPreferences.HandlesSize,
        EventType.Repaint);
      Handles.RectangleHandleCap(0, Xform.parent.TransformPoint(rectangle.Corner2), Xform.rotation,
        HandleUtility.GetHandleSize(Xform.parent.TransformPoint(rectangle.Corner2)) * OCLayoutPreferences.HandlesSize,
        EventType.Repaint);
      Handles.RectangleHandleCap(0, Xform.parent.TransformPoint(rectangle.Corner3), Xform.rotation,
        HandleUtility.GetHandleSize(Xform.parent.TransformPoint(rectangle.Corner3)) * OCLayoutPreferences.HandlesSize,
        EventType.Repaint);
      Handles.RectangleHandleCap(0, Xform.parent.TransformPoint(rectangle.Corner4), Xform.rotation,
        HandleUtility.GetHandleSize(Xform.parent.TransformPoint(rectangle.Corner4)) * OCLayoutPreferences.HandlesSize,
        EventType.Repaint);
      Handles.RectangleHandleCap(0, Xform.parent.TransformPoint(rectangle.Center), Xform.rotation,
        HandleUtility.GetHandleSize(Xform.parent.TransformPoint(rectangle.Center)) * OCLayoutPreferences.HandlesSize,
        EventType.Repaint);

      Handles.color = OCLayoutPreferences.HandlesEditColor;
    }

    void DrawSnaps(Transform Xform, LineRect rectangle, bool isSnapping) {
      if (SnappedRect.Rectlines != null) {
        if (Event.current.type == EventType.MouseUp) {
          SnappedRect.CurrentSnaplines = null;
        } else if (SnappedRect.CurrentSnaplines.Count > 1 && isSnapping) {
          Handles.color = OCLayoutPreferences.HandlesSnapColor;
          //Handles.DrawDottedLines(SnappedRect.CurrentSnaplines.ToArray(), LineDotGaps);

          Handles.DrawDottedLine(Xform.parent.TransformPoint(SnappedRect.CurrentSnaplines[0]),
            Xform.parent.TransformPoint(SnappedRect.CurrentSnaplines[1]), LineDotGaps);
          if ((SnappedRect.CurrentSnaplines.Count > 2)) {
            Handles.DrawDottedLine(Xform.parent.TransformPoint(SnappedRect.CurrentSnaplines[2]),
              Xform.parent.TransformPoint(SnappedRect.CurrentSnaplines[3]), LineDotGaps);
          }
        }
      }
    }

    void DrawNeighbors(Transform Xform, LineRect rectangle, bool isSnapping) {
      if (SnappedRect.Neighbors != null) {
        for (int i = 0; i < SnappedRect.Neighbors.Count; i++) {
          Handles.color = OCLayoutPreferences.HandlesNeighborColor;
          LineRect neighborLineRect = SnappedRect.Neighbors[i].NeighborLineRect;
          Transform neighborTransform;
          //Draw rect only if its a sibling neighbor, skipping parent's Neighbor
          if (SnappedRect.Neighbors[i].NeighborLineRect.PairedTransform.parent != null) {
            neighborTransform = SnappedRect.Neighbors[i].NeighborLineRect.PairedTransform.parent;
            Vector3 neighborCorner1 = neighborTransform.TransformPoint(neighborLineRect.Corner1);
            Vector3 neighborCorner2 = neighborTransform.TransformPoint(neighborLineRect.Corner2);
            Vector3 neighborCorner3 = neighborTransform.TransformPoint(neighborLineRect.Corner3);
            Vector3 neighborCorner4 = neighborTransform.TransformPoint(neighborLineRect.Corner4);

            Handles.DrawLine(neighborCorner1, neighborCorner2, neighborLineRect.LineThicknesses[0]);
            Handles.DrawLine(neighborCorner2, neighborCorner3, neighborLineRect.LineThicknesses[1]);
            Handles.DrawLine(neighborCorner3, neighborCorner4, neighborLineRect.LineThicknesses[2]);
            Handles.DrawLine(neighborCorner4, neighborCorner1, neighborLineRect.LineThicknesses[3]);
          }
        }
      }

      if (isSnapping == false) {
        SnappedRect = new LineRect(); //Erase lines drawn on LineRect.Neighbors
      }
    }

    void UpdateBorderRect(Transform Xform, LineRect rectangle, bool isSnapping) {
      float posZ = Xform.position.z;
      bool isChanged = false;

      //Handles for editable corners
      foreach (int cornerInt in rectangle.EditableCorners) {
        EditorGUI.BeginChangeCheck();
        Vector3 handlePos = Xform.parent.TransformPoint((Vector3)rectangle["Corner" + cornerInt.ToString()]);
        Vector3 targetPosition = Handles.Slider2D(handlePos, Xform.forward, Xform.right, Xform.up,
          HandleUtility.GetHandleSize(handlePos) * OCLayoutPreferences.HandlesSize, Handles.DotHandleCap, snap);

        if (EditorGUI.EndChangeCheck()) {
          rectangle.SetCornerByIndex(cornerInt, Xform.parent.InverseTransformPoint(targetPosition));
          isChanged = true;
          if (isSnapping) {
            SnappedRect =
              DSToolUtilities.SnappedLineRect(Xform.transform, rectangle, cornerInt); // draw it and snaplines
          }
        }
      }

      //Handle for positioning
      if (rectangle.LayoutComponent != null) {
        OCInsetAttachData data = rectangle.LayoutComponent.GetAttachData() as OCInsetAttachData;
        if (data != null) {
          EditorGUI.BeginChangeCheck();
          Vector3 centertargetPosition = Handles.Slider2D(Xform.position, Vector3.forward, Vector3.right, Vector3.up,
            HandleUtility.GetHandleSize(Xform.position) * OCLayoutPreferences.HandlesSize, Handles.DotHandleCap, snap);
          if (EditorGUI.EndChangeCheck()) {
            rectangle.Center = Xform.parent.InverseTransformPoint(centertargetPosition);
            isChanged = true;
            if (isSnapping) {
              SnappedRect = DSToolUtilities.SnappedLineRect(Xform.transform, rectangle, 5); // draw it and snaplines
            }
          }
        }
      }

      //Update Component after handles
      if (isChanged == true) {
        LineRect rectToUse = isSnapping ? SnappedRect : rectangle;
        UpdateComponent(Xform, rectToUse);
      }

      Handles.Label(Xform.parent.TransformPoint(rectangle.Corner4),
        DSToolUtilities.PixelLabel(Xform.gameObject, rectangle));
    }

    void UpdateComponent(Transform Xform, LineRect rectangle) {
      OCLayoutComponentBase layoutBase = Xform.GetComponent<OCLayoutComponentBase>();
      OCLayoutComponentBase parentLayoutBase = null;
      Undo.RecordObject(Xform, "Edit Layout Component");

      if (Xform.parent != null) {
        parentLayoutBase = Xform.GetComponent<OCLayoutComponentBase>();
      }

      //if we have a layout and we're not on the root
      if (layoutBase != null
          && Xform.root.transform != Xform.transform
          && parentLayoutBase != null) {
        Undo.RecordObject(layoutBase, "Edit Layout Component");
        OCInsetAttachData data = layoutBase.GetAttachData() as OCInsetAttachData;
        Vector3 localPos;

        localPos = Xform.parent.InverseTransformPoint(rectangle.Center);
        Transform parentRect = Xform.transform.parent;
        if (parentRect != null && data != null) {
          if (data.GetType() != typeof(OCStackAttachData) && data.GetType() != typeof(OCGridAttachData)) {
            Vector3 localTargetPos = rectangle.Center;
            //Debug.Log("localTargetPos" + localTargetPos);
            //Debug.Log("rectangle.Center" + rectangle.Center);

            DSToolUtilities.PositionInLayout(localTargetPos, data, rectangle, parentRect);
          }
        }
      } else //if no layout or on the root, just position based on rectangle
      {
        Xform.position = rectangle.Center;
      }

      DSToolUtilities.SetComponentSize(Xform.gameObject, rectangle);
    }

    #endregion
  }
}
