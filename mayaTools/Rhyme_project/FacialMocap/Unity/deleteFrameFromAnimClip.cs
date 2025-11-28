using UnityEngine;
using UnityEditor;
using System.Collections.Generic;

public class DeleteFramesFromAnimClip : EditorWindow
{
    private AnimationClip animationClip;

    [MenuItem("CVG Tools/Delete Every Other Keyframe")]
    public static void ShowWindow()
    {
        GetWindow<DeleteFramesFromAnimClip>("Delete Every Other Keyframe");
    }

    private void OnGUI()
    {
        GUILayout.Label("Delete Every Other Keyframe", EditorStyles.boldLabel);

        animationClip = (AnimationClip)EditorGUILayout.ObjectField("Animation Clip", animationClip, typeof(AnimationClip), false);

        if (animationClip != null && GUILayout.Button("Delete Keyframes"))
        {
            DeleteEveryOtherKeyframe(animationClip);
        }
    }

    private void DeleteEveryOtherKeyframe(AnimationClip clip)
    {
        if (clip == null)
        {
            Debug.LogError("No animation clip selected.");
            return;
        }

        // Get all animation curves
        EditorCurveBinding[] curveBindings = AnimationUtility.GetCurveBindings(clip);
        foreach (EditorCurveBinding binding in curveBindings)
        {
            // Get the curve for each binding
            AnimationCurve curve = AnimationUtility.GetEditorCurve(clip, binding);

            if (curve == null || curve.keys.Length < 2)
            {
                continue;
            }

            List<Keyframe> newKeyframes = new List<Keyframe>();
            
            // Iterate through keyframes and keep every other one
            for (int i = 0; i < curve.keys.Length; i++)
            {
                if (i % 2 == 0)  // Keep every other keyframe
                {
                    newKeyframes.Add(curve.keys[i]);
                }
            }

            // Set the new keyframes to the curve
            curve.keys = newKeyframes.ToArray();
            
            // Apply the modified curve back to the animation clip
            AnimationUtility.SetEditorCurve(clip, binding, curve);
        }

        Debug.Log("Deleted every other keyframe for all curves in the animation.");
        AssetDatabase.SaveAssets();
    }
}