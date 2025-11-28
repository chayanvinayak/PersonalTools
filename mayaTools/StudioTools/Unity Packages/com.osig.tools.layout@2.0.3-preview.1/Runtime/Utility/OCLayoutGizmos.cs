// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System.Linq;
using System.Reflection;
using UnityEngine;
using UnityEngine.Profiling;
#if UNITY_EDITOR
using UnityEditor;
#endif

namespace OSIG.Tools.Layout.Internals {

  public class OCLayoutGizmos : MonoBehaviour {

    [SerializeField]
    private Color _color = new Color(1.0f, 1.0f, 1.0f, 0.18f);
    public Color Color {
      get => _color;
      set { _color = value; }
    }

    [SerializeField]
    private bool _drawChildren = true;
    public bool DrawChildren {
      get => _drawChildren;
      set { _drawChildren = value; }
    }

    [SerializeField]
    private bool _showUpdateDecay = false;
    public bool ShowUpdateDecay {
      get => _showUpdateDecay;
      set { _showUpdateDecay = value; }
    }

    private void Start() { }

    void OnDrawGizmos() {
      if (!enabled) {
        return;
      }

      if (_drawChildren) {
        foreach (var component in GetComponentsInChildren<OCLayoutComponentBase>()) {
          drawGizmo(component);
        }
      } else {
        var single = GetComponent<OCLayoutComponentBase>();
        if (single != null) {
          drawGizmo(single);
        }
      }
    }

    private void drawGizmo(OCLayoutComponentBase component) {
      float multiplier = 1;
#if UNITY_EDITOR
      if (_showUpdateDecay) {
        multiplier = 1 / (1 + Time.realtimeSinceStartup - component.DebugData.LastUpdateTime);
      }
#endif

      Gizmos.color = _color * multiplier;
      Gizmos.matrix = component.transform.localToWorldMatrix;
      Gizmos.DrawWireCube((component.CurrentMax + component.CurrentMin) * 0.5f, component.CurrentMax - component.CurrentMin);
    }

#if UNITY_EDITOR

    private static Mesh _mesh;
    private static Vector3[] _verts = new Vector3[0];
    private static Color32[] _colors = new Color32[0];
    private static int[] _lines = new int[0];

    private static MethodInfo _applyLineMaterialMethod;

    [InitializeOnLoadMethod]
    private static void InitSceneGizmos() {
      _applyLineMaterialMethod = typeof(HandleUtility).
                                 GetMethods(BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Static).
                                 Where(m => m.Name == "ApplyWireMaterial").
                                 Where(m => m.GetParameters().Length == 0).
                                 FirstOrDefault();

      SceneView.duringSceneGui += OnSceneView;
    }

    private static void OnSceneView(SceneView view) {
      if (!OCLayoutPreferences.SelectionGizmoEnabled) {
        return;
      }

      var toDraw = Selection.gameObjects.Where(g => g.scene != null).
                                         Select(g => g.GetComponent<OCLayoutComponentBase>()).
                                         Where(c => c != null).
                                         ToList();

      var drawAttachData = OCLayoutPreferences.SelectionGizmoDrawsAttachSize;
      var fillColor = OCLayoutPreferences.SelectionGizmoFillColor;
      var edgeColor = OCLayoutPreferences.SelectionGizmoEdgeColor;
      var attachColor = OCLayoutPreferences.SelectionGizmoAttachColor;

      foreach (var layout in toDraw) {
        if (drawAttachData && layout.transform.parent?.GetComponent<OCLayoutComponentBase>() != null) {
          Handles.matrix = layout.transform.parent.localToWorldMatrix;
          Handles.color = attachColor;
          Handles.DrawWireCube((layout.DebugData.AttachMaxCorner + layout.DebugData.AttachMinCorner) * 0.5f, layout.DebugData.AttachMaxCorner - layout.DebugData.AttachMinCorner);
        }

        Handles.matrix = layout.transform.localToWorldMatrix;

        Handles.color = edgeColor;
        Handles.DrawWireCube((layout.CurrentMin + layout.CurrentMax) * 0.5f, layout.CurrentMax - layout.CurrentMin);
      }

      if (OCLayoutPreferences.SelectionGizmoDrawsChildren) {
        var children = toDraw.SelectMany(r => r.GetComponentsInChildren<OCLayoutComponentBase>()).
                       Distinct().
                       Except(toDraw).
                       ToList();

        if (_mesh == null) {
          _mesh = new Mesh();
          _mesh.name = "Layout Child Gizmo Mesh";
          _mesh.indexFormat = UnityEngine.Rendering.IndexFormat.UInt32;
          _mesh.MarkDynamic();
        }

        int linesLength = children.Count * 24;
        if (_lines.Length != linesLength) {
          _lines = new int[linesLength];

          int lineIndex = 0;
          int vertIndex = 0;
          for (int i = 0; i < children.Count; i++) {
            _lines[lineIndex++] = vertIndex + 0;
            _lines[lineIndex++] = vertIndex + 1;
            _lines[lineIndex++] = vertIndex + 1;
            _lines[lineIndex++] = vertIndex + 2;
            _lines[lineIndex++] = vertIndex + 2;
            _lines[lineIndex++] = vertIndex + 3;
            _lines[lineIndex++] = vertIndex + 3;
            _lines[lineIndex++] = vertIndex + 0;

            _lines[lineIndex++] = vertIndex + 0;
            _lines[lineIndex++] = vertIndex + 4;
            _lines[lineIndex++] = vertIndex + 1;
            _lines[lineIndex++] = vertIndex + 5;
            _lines[lineIndex++] = vertIndex + 2;
            _lines[lineIndex++] = vertIndex + 6;
            _lines[lineIndex++] = vertIndex + 3;
            _lines[lineIndex++] = vertIndex + 7;

            vertIndex += 4;

            _lines[lineIndex++] = vertIndex + 0;
            _lines[lineIndex++] = vertIndex + 1;
            _lines[lineIndex++] = vertIndex + 1;
            _lines[lineIndex++] = vertIndex + 2;
            _lines[lineIndex++] = vertIndex + 2;
            _lines[lineIndex++] = vertIndex + 3;
            _lines[lineIndex++] = vertIndex + 3;
            _lines[lineIndex++] = vertIndex + 0;

            vertIndex += 4;
          }
        }

        int vertsLength = children.Count * 8;
        bool needsToReFillColors = _colors.Length > 0 && OCLayoutPreferences.SelectionGizmoChildColor != _colors[0];

        if (vertsLength != _verts.Length) {
          _verts = new Vector3[vertsLength];
          _colors = new Color32[vertsLength];
          needsToReFillColors = true;
        }

        if (needsToReFillColors) {
          Color32 childrenColor = OCLayoutPreferences.SelectionGizmoChildColor;
          for (int i = 0; i < _colors.Length; i++) {
            _colors[i] = childrenColor;
          }
        }

        Profiler.BeginSample("Build Lines");
        {
          int vertIndex = 0;
          foreach (var child in children) {
            Matrix4x4 matrix = child.transform.localToWorldMatrix;
            Vector3 center = (child.CurrentMin + child.CurrentMax) * 0.5f;
            Vector3 extent = (child.CurrentMax - child.CurrentMin) * 0.5f;

            _verts[vertIndex++] = matrix.MultiplyPoint3x4(center + new Vector3(+extent.x, +extent.y, +extent.z));
            _verts[vertIndex++] = matrix.MultiplyPoint3x4(center + new Vector3(+extent.x, -extent.y, +extent.z));
            _verts[vertIndex++] = matrix.MultiplyPoint3x4(center + new Vector3(-extent.x, -extent.y, +extent.z));
            _verts[vertIndex++] = matrix.MultiplyPoint3x4(center + new Vector3(-extent.x, +extent.y, +extent.z));
            _verts[vertIndex++] = matrix.MultiplyPoint3x4(center + new Vector3(+extent.x, +extent.y, -extent.z));
            _verts[vertIndex++] = matrix.MultiplyPoint3x4(center + new Vector3(+extent.x, -extent.y, -extent.z));
            _verts[vertIndex++] = matrix.MultiplyPoint3x4(center + new Vector3(-extent.x, -extent.y, -extent.z));
            _verts[vertIndex++] = matrix.MultiplyPoint3x4(center + new Vector3(-extent.x, +extent.y, -extent.z));
          }
        }
        Profiler.EndSample();

        Profiler.BeginSample("Build Mesh");

        _mesh.vertices = _verts;
        _mesh.colors32 = _colors;
        _mesh.SetIndices(_lines, MeshTopology.Lines, 0);
        Profiler.EndSample();

        Profiler.BeginSample("Draw Mesh");
        _applyLineMaterialMethod.Invoke(null, null);
        Graphics.DrawMeshNow(_mesh, Matrix4x4.identity);
        Profiler.EndSample();

        _mesh.Clear();
      }
    }
#endif
  }
}
