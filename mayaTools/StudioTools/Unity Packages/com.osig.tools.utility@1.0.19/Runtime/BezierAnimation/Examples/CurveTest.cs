// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System.Collections.Generic;
using UnityEngine;
#if UNITY_EDITOR
using UnityEditor;
#endif

public class CurveTest : MonoBehaviour {

  public BezierAnimationCurve BezierCurve;

  public GameObject Obj1;
  public GameObject Obj2;
  public GameObject Obj3;
  public float Duration = 1f;
  [Range(0f, 1f)] public float Range = 0f;

  private float time = 0;
  private bool play = false;

  public void Awake() {
    Restart();

    Obj1.GetComponent<MeshRenderer>().material.color = Color.red;
    Obj1.GetComponent<TrailRenderer>().startColor = Obj1.GetComponent<TrailRenderer>().endColor = Color.red;

    Obj2.GetComponent<MeshRenderer>().material.color = Color.blue;
    Obj2.GetComponent<TrailRenderer>().startColor = Obj2.GetComponent<TrailRenderer>().endColor = Color.blue;

    Obj3.GetComponent<MeshRenderer>().material.color = Color.green;
    Obj3.GetComponent<TrailRenderer>().startColor = Obj3.GetComponent<TrailRenderer>().endColor = Color.green;
  }

  private void FixedUpdate() {
    if (play) {
      if (time > Duration) return;

      float t = time / Duration;
      Evaluate(t);

      time += Time.deltaTime;
    } else {
      Evaluate(Range);
    }
  }

  private void Evaluate(float t) {
    var t1 = t;
    var e1 = BezierCurve.AnimationCurve.Evaluate(t);
    Obj1.transform.localPosition = new Vector3(t1, e1, 0f);

    var t2 = t;
    float e2 = 0;
    BezierCurve.Evaluate(t, out e2);
    Obj2.transform.localPosition = new Vector3(0f, e2, 0f);

    var te3 = Vector2.zero;
    BezierCurve.Evaluate(t, out te3);
    Obj3.transform.localPosition = new Vector3(te3.x, te3.y, 0f);
  }

  public void Play() {
    play = true;
  }

  public void Restart() {
    play = false;
    time = 0;
    Range = 0;
  }
}

#if UNITY_EDITOR
[CanEditMultipleObjects]
[CustomEditor(typeof(CurveTest))]
public class CurveTestEditor : Editor {
  public override void OnInspectorGUI() {
    base.DrawDefaultInspector();

    if (GUILayout.Button("Play")) {
      foreach (var t in targets) {
        (t as CurveTest).Play();
      }
    }
    if (GUILayout.Button("Restart")) {
      foreach (var t in targets) {
        (t as CurveTest).Restart();
      }
    }
  }
}
#endif
