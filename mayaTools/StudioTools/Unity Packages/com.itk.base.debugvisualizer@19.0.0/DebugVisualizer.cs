using System;
using System.Collections.Generic;
using System.Linq;
using TMPro;
using UnityEditor;
using UnityEngine;

namespace ITK
{
    public enum DebugText
    {
        Left, Center, Right,
    }

    [AddComponentMenu("ITK/Base/DebugVisualizer/DebugVisualizer")]
    [InspectorHelp("Provides an immediate api for drawing debug visuals in-app (not in-editor)",
                   "In VR, it's often useful to visualize debug information in the HMD, rather than in the editor.\n\n" +
                   "DebugVisualizer makes this easy by providing several DrawX and NotifyX methods for various types of data to visualize.")]
    public class DebugVisualizer : MonoBehaviour
    {
        public GameObject DebugTextVisualizationPrefab;
        public GameObject DebugDistanceVisualizationPrefab;
        public GameObject DebugLineVisualizationPrefab;
        public GameObject DebugPointVisualizationPrefab;
        public GameObject DebugConeVisualizationPrefab;

        public Transform LeftTransform;

        public Transform RightTransform;
        public Transform CenterTransform;
        public Transform EyeTransform;

        public bool LogNotifications = true;
        public bool VisualizeConsoleLogs = false;

        List<string> LeftDebugLines;
        List<string> RightDebugLines;
        List<string> CenterDebugLines;

        List<(string text, Vector3 position, Quaternion rotation, float scale)> FloatingText;

        List<(Vector3[] points, Color color)> Lines;
        List<(Vector3 position, float radius, Color color)> Points;
        List<(Pose pose, Vector3 scale, Color color)> Cones;

        List<(Action callback, float timeRemaining)> activeNotifications;

        List<LineRenderer> lineVisualizers;
        List<Renderer> pointVisualizers;
        List<Renderer> coneVisualizers;

        TextMeshPro leftTextVisualizer;
        TextMeshPro rightTextVisualizer;
        TextMeshPro centerTextVisualizer;

        List<TextMeshPro> floatingTextVisualizers;

        void OnEnable()
        {
            Application.logMessageReceived += NewLogMessage;
        }
        void OnDisable()
        {
            Application.logMessageReceived -= NewLogMessage;
        }
        void NewLogMessage(string condition, string stackTrace, LogType type)
        {
            if (VisualizeConsoleLogs)
            {
                var oldLogNotifications = LogNotifications;
                LogNotifications = false;
                NotifyText(ColorizeText(condition, type == LogType.Assert    ? Color.red :
                                                   type == LogType.Error     ? Color.red :
                                                   type == LogType.Exception ? Color.red :
                                                   type == LogType.Warning   ? Color.yellow :
                                                                               Color.green), DebugText.Center, 8f);
                LogNotifications = oldLogNotifications;
            }
        }
        static public string ColorizeText(string text, Color color)
        {
            return "<color=#" + ColorUtility.ToHtmlStringRGB(color) + ">" + text + "</color>";
        }

        public void DrawText(string text, Color color, DebugText location = DebugText.Center)
        {
            DrawText(ColorizeText(text, color), location);
        }

        public void DrawText(string text, DebugText location = DebugText.Center)
        {
            switch (location)
            {
                case DebugText.Left:
                    if (LeftDebugLines == null) LeftDebugLines = new List<string>();
                    LeftDebugLines.Add(text);
                    break;
                case DebugText.Center:
                    if (CenterDebugLines == null) CenterDebugLines = new List<string>();
                    CenterDebugLines.Add(text);
                    break;
                case DebugText.Right:
                    if (RightDebugLines == null) RightDebugLines = new List<string>();
                    RightDebugLines.Add(text);
                    break;
                default:
                    throw new Exception("Unknown text location");
            }
        }

        public void DrawTextFloating(string text, Vector3 position, float scale = 1f)
        {
            var eye = EyeTransform.position;
            DrawTextFloating(text, position, Quaternion.LookRotation(position - eye, Vector3.up), scale);
        }

        public void DrawTextFloating(string text, Vector3 position, Quaternion rotation, float scale = 1f)
        {
            if (FloatingText == null) FloatingText = new List<(string text, Vector3 position, Quaternion rotation, float scale)>();
            FloatingText.Add((text, position, rotation, scale));
        }

        public void NotifyText(string text, Color color, DebugText location = DebugText.Center, float duration = 4f)
        {
            NotifyText(ColorizeText(text, color), location, duration);
        }

        public void NotifyText(string text, DebugText location = DebugText.Center, float duration = 4f)
        {
            if (LogNotifications)
            {
                Debug.Log(text);
            }
            Notify(() => DrawText(text, location), duration);
        }

        public void DrawPoint(Vector3 point, float radius, Color color)
        {
            if (Points == null) Points = new List<(Vector3 position, float size, Color color)>();
            Points.Add((point, radius, color));
        }

        public void NotifyPoint(Vector3 point, float radius, Color color, float duration = 1f)
        {
            Notify(() => DrawPoint(point, radius, color), duration);
        }

        public void DrawLine(Vector3 start, Vector3 end, Color color)
        {
            if (Lines == null) Lines = new List<(Vector3[] points, Color color)>();
            Lines.Add((new[] { start, end }, color));
        }

        public void NotifyLine(Vector3 start, Vector3 end, Color color, float duration = 1f)
        {
            Notify(() => DrawLine(start, end, color), duration);
        }

        public void DrawPlane(Vector3 point, Vector3 normal, float radius, Color color)
        {
            normal.Normalize();
            var worldup = normal.NormalToUp();
            var right = Vector3.Cross(normal, worldup);
            var up = Vector3.Cross(normal, right);
            var p1 = point + right * radius + up * radius;
            var p2 = point + right * radius - up * radius;
            var p3 = point - right * radius - up * radius;
            var p4 = point - right * radius + up * radius;
            DrawLine(p1, p2, color);
            DrawLine(p2, p3, color);
            DrawLine(p3, p4, color);
            DrawLine(p4, p1, color);
            DrawLine(point, point + normal * radius / 2f, color);
        }

        public void NotifyPlane(Vector3 point, Vector3 normal, float radius, Color color, float duration = 1f)
        {
            Notify(() => DrawPlane(point, normal, radius, color), duration);
        }

        public void DrawBox(Pose pose, Vector3 halfExtents, Color color)
        {
            var p1 = pose.position + pose.right * halfExtents.x + pose.up * halfExtents.y + pose.forward * halfExtents.z;
            var p2 = pose.position + pose.right * halfExtents.x + pose.up * halfExtents.y - pose.forward * halfExtents.z;
            var p3 = pose.position + pose.right * halfExtents.x - pose.up * halfExtents.y + pose.forward * halfExtents.z;
            var p4 = pose.position + pose.right * halfExtents.x - pose.up * halfExtents.y - pose.forward * halfExtents.z;
            var p5 = pose.position - pose.right * halfExtents.x + pose.up * halfExtents.y + pose.forward * halfExtents.z;
            var p6 = pose.position - pose.right * halfExtents.x + pose.up * halfExtents.y - pose.forward * halfExtents.z;
            var p7 = pose.position - pose.right * halfExtents.x - pose.up * halfExtents.y + pose.forward * halfExtents.z;
            var p8 = pose.position - pose.right * halfExtents.x - pose.up * halfExtents.y - pose.forward * halfExtents.z;
            DrawLine(p1, p2, color);
            DrawLine(p1, p3, color);
            DrawLine(p2, p4, color);
            DrawLine(p3, p4, color);
            DrawLine(p5, p6, color);
            DrawLine(p5, p7, color);
            DrawLine(p6, p8, color);
            DrawLine(p7, p8, color);
            DrawLine(p1, p5, color);
            DrawLine(p2, p6, color);
            DrawLine(p3, p7, color);
            DrawLine(p4, p8, color);
        }

        public void NotifyBox(Pose pose, Vector3 halfExtents, Color color, float duration = 1f)
        {
            Notify(() => DrawBox(pose, halfExtents, color), duration);
        }

        public void DrawCircle(Pose pose, float radius, Color color)
        {
            var segments = 20;
            var lastPoint = pose.right * radius;
            var rotation = Quaternion.AngleAxis(360f / segments, pose.forward);
            for (int i = 0; i < segments; ++i)
            {
                var newPoint = rotation * lastPoint;
                DrawLine(pose.position + lastPoint, pose.position + newPoint, color);
                lastPoint = newPoint;
            }
        }

        public void NotifyCircle(Pose pose, float radius, Color color, float duration = 1f)
        {
            Notify(() => DrawCircle(pose, radius, color), duration);
        }

        public void DrawSphere(Pose pose, float radius, Color color)
        {
            DrawSphere(pose, radius, color, color, color);
        }

        public void DrawSphere(Pose pose, float radius, Color color1, Color color2, Color color3)
        {
            DrawCircle(pose, radius, color1);
            DrawCircle(new Pose(pose.position, Quaternion.LookRotation(pose.right, pose.up)), radius, color2);
            DrawCircle(new Pose(pose.position, Quaternion.LookRotation(pose.up, pose.forward)), radius, color3);
        }
        public void NotifySphere(Pose pose, float radius, Color color, float duration = 1f)
        {
            NotifySphere(pose, radius, color, color, color, duration);
        }

        public void NotifySphere(Pose pose, float radius, Color color1, Color color2, Color color3, float duration = 1f)
        {
            Notify(() => DrawSphere(pose, radius, color1, color2, color3), duration);
        }

        public void DrawTransform(Transform transform, Color color, Vector3 offset = new Vector3())
        {
            DrawPoint(transform.position + offset, 0.005f, color);
            DrawLine(transform.position + offset, transform.TransformPoint(Vector3.right * 0.02f) + offset, Color.red);
            DrawLine(transform.position + offset, transform.TransformPoint(Vector3.up * 0.02f) + offset, Color.green);
            DrawLine(transform.position + offset, transform.TransformPoint(Vector3.forward * 0.02f) + offset, Color.blue);
        }

        public void NotifyTransform(Transform transform, Color color, Vector3 offset = new Vector3(), float duration = 1f)
        {
            Notify(() => DrawTransform(transform, color, offset), duration);
        }

        public void DrawPose(Pose pose, Color color)
        {
            DrawPose(pose.position, pose.rotation, color);
        }

        public void DrawPose(Vector3 position, Quaternion rotation, Color color)
        {
            DrawPoint(position, 0.005f, color);
            DrawLine(position, position + rotation * Vector3.right * 0.02f, Color.red);
            DrawLine(position, position + rotation * Vector3.up * 0.02f, Color.green);
            DrawLine(position, position + rotation * Vector3.forward * 0.02f, Color.blue);
        }

        public void DrawHeirarchy(Transform transform, Color color, Vector3 offset = new Vector3())
        {
            DrawTransform(transform, color, offset);

            for (var i = 0; i < transform.childCount; ++i)
            {
                var child = transform.GetChild(i);
                //DrawLine(transform.position + offset, child.transform.position + offset, color);
                DrawHeirarchy(child, color, offset);
            }
        }
        public void DrawRay(Vector3 origin, Vector3 hitPoint, Color color)
        {
            var diff = hitPoint - origin;
            DrawRay(new Ray(origin, diff.normalized), diff.magnitude, color);
        }

        public void DrawRay(Ray ray, float distance, Color color)
        {
            var endpoint = ray.GetPoint(distance);
            DrawLine(ray.origin, endpoint, color);
            DrawPoint(endpoint, 0.005f, color);
        }

        public void NotifyRay(Vector3 origin, Vector3 hitPoint, Color color, float duration = 1f)
        {
            Notify(() => DrawRay(origin, hitPoint, color), duration);
        }

        public void NotifyRay(Ray ray, float distance, Color color, float duration = 1f)
        {
            Notify(() => DrawRay(ray, distance, color), duration);
        }

        public void DrawCone(Pose pose, float radius, float height, Color color)
        {
            Vector3 scale = new Vector3(radius, radius, height);
            DrawCone(pose, scale, color);
        }

        public void DrawCone(Pose pose, Vector3 scale, Color color)
        {
            if (Cones == null) Cones = new List<(Pose pose, Vector3 scale, Color color)>();
            Cones.Add((pose, scale, color));
        }

        public void NotifyCone(Pose pose, float radius, float height, Color color, float duration = 1f)
        {
            Vector3 scale = new Vector3(radius, radius, height);
            Notify(() => DrawCone(pose, scale, color), duration);
        }

        public void Notify(Action action, float duration)
        {
            if (activeNotifications == null) activeNotifications = new List<(Action action, float timeRemaining)>();
            activeNotifications.Add((action, duration));
        }

        public void DrawQuaternionOrtho(Quaternion q, Vector3 position, Vector3 forward, Color color, bool drawPie = false)
        {
            q.ToAngleAxis(out var angle, out var axis);
            var forwardPoint = position + forward;
            var dotP = Vector3.Dot(forward, axis);
            var closestPointOnLine = position + axis * dotP;
            var forward2 = forwardPoint - closestPointOnLine;
            DrawQuaternion(q, closestPointOnLine, forward2, color, drawPie);
        }

        public void DrawQuaternion(Quaternion q, Vector3 position, Vector3 forward, Color color, bool drawPie = false)
        {
            q.ToAngleAxis(out var angle, out var axis);
            DrawLine(position, position + axis, color);
            var segments = Mathf.FloorToInt(Mathf.Abs(Mathf.DeltaAngle(0, angle)) / 5f) + 1;
            var last = position + forward;
            DrawLine(position, last, color * 0.5f);
            var up = Vector3.up;
            DrawLine(last, last + up * 0.1f, color * 0.5f);
            for (var i = 0; i < segments; ++i)
            {
                var progress = (float)(i + 1) / (float)segments;
                var colorProgress = (0.5f + progress / 2.0f);
                var qq = FuncMath.LerpQ(Quaternion.identity, q, progress);
                var current = position + qq * forward;
                if (i == segments - 1) DrawLine(position, current, color * colorProgress);
                DrawLine(last, current, color * colorProgress);
                DrawLine(current, current + qq * up * 0.1f, color * colorProgress);
                last = current;
            }
        }

        public void NotifyQuaternion(Quaternion q, Vector3 position, Vector3 forward, Color color, bool drawPie = false, float duration = 1f)
        {
            Notify(() => DrawQuaternion(q, position, forward, color, drawPie), duration);
        }

        public void NotifyQuaternionOrtho(Quaternion q, Vector3 position, Vector3 forward, Color color, bool drawPie = false, float duration = 1f)
        {
            Notify(() => DrawQuaternionOrtho(q, position, forward, color, drawPie), duration);
        }

        public Vector3 LeftTransformOffset = new Vector3(0, 0, -0.1f);
        public Vector3 RightTransformOffset = new Vector3(0, 0, 0.1f);
        public Vector3 CenterTransformOffset = new Vector3(0, 0.7f, 0);

        void EnsureTextVisualizers()
        {
            if (leftTextVisualizer == null)
                leftTextVisualizer = CreateTextVisualizer(LeftTransform, LeftTransformOffset);
            if (rightTextVisualizer == null)
                rightTextVisualizer = CreateTextVisualizer(RightTransform, RightTransformOffset);
            if (centerTextVisualizer == null)
                centerTextVisualizer = CreateTextVisualizer(CenterTransform, CenterTransformOffset);
        }

        void LateUpdate()
        {

            var hasNotifications = activeNotifications != null && activeNotifications.Count > 0;
            if (hasNotifications)
            {
                foreach (var n in activeNotifications)
                    n.callback();
                activeNotifications = (from n in activeNotifications where n.timeRemaining > Time.deltaTime select (n.callback, n.timeRemaining - Time.deltaTime)).ToList();
            }

            if (LeftDebugLines != null && LeftDebugLines.Count > 0)
            {
                EnsureTextVisualizers();
                leftTextVisualizer.text = string.Join(Environment.NewLine, LeftDebugLines);
                LeftDebugLines.Clear();
            }
            else if (leftTextVisualizer != null) leftTextVisualizer.text = string.Empty;

            if (RightDebugLines != null && RightDebugLines.Count > 0)
            {
                EnsureTextVisualizers();
                rightTextVisualizer.text = string.Join(Environment.NewLine, RightDebugLines);
                RightDebugLines.Clear();
            }
            else if (rightTextVisualizer != null) rightTextVisualizer.text = string.Empty;

            if (CenterDebugLines != null && CenterDebugLines.Count > 0)
            {
                EnsureTextVisualizers();
                centerTextVisualizer.text = string.Join(Environment.NewLine, CenterDebugLines);
                CenterDebugLines.Clear();
            }
            else if (centerTextVisualizer != null) centerTextVisualizer.text = string.Empty;

            if (FloatingText != null)
            {
                UpdateFloatingText();
                FloatingText.Clear();
            }

            if (Points != null)
            {
                UpdatePointVisualizations();
                Points.Clear();
            }

            if (Lines != null)
            {
                UpdateLineVisualizations();
                Lines.Clear();
            }

            if (Cones != null)
            {
                UpdateConeVisualizations();
                Cones.Clear();
            }
        }

        public static T EnsureComponent<T>(GameObject that) where T : Component
        {
            T component = that.GetComponent<T>();
            if (component == null)
            {
                component = that.AddComponent<T>();
            }

            return component;
        }

        TextMeshPro CreateTextVisualizer(Transform target, Vector3 offset)
        {
            var textGO = Instantiate(DebugTextVisualizationPrefab);
            textGO.transform.SetParent(transform, false);

            var follow = EnsureComponent<Follow>(textGO);
            follow.target = target;
            follow.MinDistance = 0.1f;
            follow.MaxDistance = 0.25f;
            follow.MinStrength = 0.2f;
            follow.localOffset = offset;

            var lookAt = EnsureComponent<LookAt>(textGO);
            lookAt.target = EyeTransform;

            var textVisualizer = EnsureComponent<TextMeshPro>(textGO);
            textVisualizer.outlineColor = new Color32(0, 0, 0, 255);
            textVisualizer.outlineWidth = .2f;
            return textVisualizer;
        }

        void AddFloatingTextVisualizer()
        {
            var textGO = Instantiate(DebugTextVisualizationPrefab);
            textGO.transform.SetParent(transform, false);
            var textVisualizer = EnsureComponent<TextMeshPro>(textGO);
            textVisualizer.outlineColor = new Color32(0, 0, 0, 255);
            textVisualizer.outlineWidth = .2f;
            floatingTextVisualizers.Add(textVisualizer);
        }

        void UpdateFloatingText()
        {
            if (floatingTextVisualizers == null) floatingTextVisualizers = new List<TextMeshPro>();
            for (var i = 0; i < FloatingText.Count; ++i)
            {
                if (i >= floatingTextVisualizers.Count)
                {
                    AddFloatingTextVisualizer();
                }
                var ft = FloatingText[i];
                var ftv = floatingTextVisualizers[i];

                ftv.enabled = true;
                ftv.text = ft.text;
                ftv.transform.position = ft.position;
                ftv.transform.rotation = ft.rotation;
                ftv.transform.localScale = Vector3.one * ft.scale;
            }

            for (var i = FloatingText.Count; i < floatingTextVisualizers.Count; ++i)
                floatingTextVisualizers[i].enabled = false;
        }

        void AddPointVisualization()
        {
            var pointVisualizer = Instantiate(DebugPointVisualizationPrefab);
            pointVisualizer.transform.SetParent(transform, false);
            var renderer = EnsureComponent<Renderer>(pointVisualizer);
            pointVisualizers.Add(renderer);
        }

        void UpdatePointVisualizations()
        {
            if (pointVisualizers == null) pointVisualizers = new List<Renderer>();
            for (var i = 0; i < Points.Count; ++i)
            {
                if (i >= pointVisualizers.Count)
                {
                    AddPointVisualization();
                }
                var p = Points[i];
                var pv = pointVisualizers[i];
                pv.enabled = true;

                pv.transform.position = p.position;
                pv.transform.localScale = Vector3.one * p.radius * 2f;
                pv.material.color = p.color;
            }

            for (var i = Points.Count; i < pointVisualizers.Count; ++i)
                pointVisualizers[i].enabled = false;
        }

        void AddLineVisualization()
        {
            var lineVisualizer = Instantiate(DebugLineVisualizationPrefab);
            lineVisualizer.transform.SetParent(transform, false);
            var renderer = EnsureComponent<LineRenderer>(lineVisualizer);
            lineVisualizers.Add(renderer);
        }

        void UpdateLineVisualizations()
        {
            if (lineVisualizers == null) lineVisualizers = new List<LineRenderer>();
            for (var i = 0; i < Lines.Count; ++i)
            {
                if (i >= lineVisualizers.Count)
                {
                    AddLineVisualization();
                }
                var l = Lines[i];
                var lv = lineVisualizers[i];
                lv.enabled = true;

                lv.SetPositions(l.points);
                lv.startColor = lv.endColor = l.color;
            }

            for (var i = Lines.Count; i < lineVisualizers.Count; ++i)
                lineVisualizers[i].enabled = false;
        }

        void AddConeVisualizer()
        {
            var coneVisualizer = Instantiate(DebugConeVisualizationPrefab);
            coneVisualizer.transform.SetParent(transform, false);
            var renderer = EnsureComponent<Renderer>(coneVisualizer);
            coneVisualizers.Add(renderer);
        }

        void UpdateConeVisualizations()
        {
            if (coneVisualizers == null) coneVisualizers = new List<Renderer>();
            for (var i = 0; i < Cones.Count; ++i)
            {
                if (i >= coneVisualizers.Count)
                {
                    AddConeVisualizer();
                }
                var c = Cones[i];
                var cv = coneVisualizers[i];
                cv.enabled = true;

                cv.transform.SetWorldPose(c.pose);
                cv.transform.localScale = c.scale;
                cv.material.color = c.color;
            }

            for (var i = Cones.Count; i < coneVisualizers.Count; ++i)
                coneVisualizers[i].enabled = false;
        }


#if UNITY_EDITOR
        [CustomEditor(typeof(DebugVisualizer))]
        [CanEditMultipleObjects]
        public class Editor : ITKEditor<DebugVisualizer> { }
#endif
    }
}
