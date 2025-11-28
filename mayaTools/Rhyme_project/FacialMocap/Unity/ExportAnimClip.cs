using UnityEditor;
using UnityEngine;
using System.Collections.Generic;
using System.IO;
using System.Threading.Tasks;

public class ExportAnimClip : EditorWindow
{
    public AnimationClip animClip;
    public string exportFilePath;

    [MenuItem("CVG Tools/Export Anim Clip")]
    public static void ShowWindow()
    {
        EditorWindow.GetWindow(typeof(ExportAnimClip));
    }

    void OnGUI()
    {
        animClip = (AnimationClip)EditorGUI.ObjectField(new Rect(3, 5, position.width - 6, 20), "Animation Clip", animClip, typeof(AnimationClip));
        //GUILayout.Label("Base Settings", EditorStyles.boldLabel);
        int exportFPS = 30;
        exportFilePath = EditorGUI.TextField(new Rect(3, 30, position.width - 6, 20), "Export file path", exportFilePath);
        //EditorGUILayout.PropertyField()
        if (GUI.Button(new Rect(0, 55, position.width, 30), "Export Clip!"))
        {
            Debug.Log("Connect button pressed");
            WriteAnimValues(exportFPS, exportFilePath, animClip);
        }

        
        
    }

    void WriteAnimValues(int exportFPS, string exportFilePath, AnimationClip animClip)
    {
        // Read Keyframes and Curve values 
        Debug.Log(animClip.name);
        EditorCurveBinding[] curveBindings = AnimationUtility.GetCurveBindings(animClip);
        AnimationEvent[] animEvents = AnimationUtility.GetAnimationEvents(animClip);
        //Dictionary<string, Keyframe[]> property_and_keyFrames = new Dictionary<string, Keyframe[]>();
        string[] propertyNames = new string[curveBindings.Length];

        int totalNumberOfFrames = (int)(animClip.frameRate * animClip.length);

        List<float[]> arrayKeyFrames = new List<float[]>();
        int frameIncrement = exportFPS == 30 ? 2 : 1;

        for (int i = 0; i < curveBindings.Length; i++)
        {
            float[] keys = new float[totalNumberOfFrames];
            int counter = 0;
            for (int j = 0; j < totalNumberOfFrames; j += frameIncrement)
            {
                AnimationCurve animCurve = AnimationUtility.GetEditorCurve(animClip, curveBindings[i]);
                Debug.Log(j + " : " + animCurve.Evaluate(j / animClip.frameRate));
                keys[counter] = animCurve.Evaluate(j / animClip.frameRate);
                counter++;
            }
            arrayKeyFrames.Add(keys);
        }

        // Write collected values to a file
        /*  line1 : frame0-curve0, frame0-curve1, frame0-curve2....
         *  line2 : frame1-curve0, frame1-curve1, frame1-curve2....
         * 
         * 
         *
         */
        string content = "";
        int numLines = 0;
        for (int i = 0; i < totalNumberOfFrames/ frameIncrement; i++)
        {
            string line = "";
            for (int j = 0; j < arrayKeyFrames.Count; j++)
            {
                //Debug.Log(propertyNames[j] + " : " + arrayKeyFrames[j][i].value + " : " + arrayKeyFrames[j][i].time);
                float val = 0f;
                try
                {
                    val = arrayKeyFrames[j][i];
                }
                catch
                {
                    Debug.Log(i + " : " + j);
                    Debug.Log(arrayKeyFrames[j][i]);
                }
                line += (val).ToString() + ",";
            }
            content += line.Substring(0, line.Length - 1) + "\n";
            numLines += 1;
        }
        File.WriteAllText(@"" + exportFilePath, content);
        Debug.Log(numLines);
        Debug.Log(arrayKeyFrames[0].Length);

        /*

        for (int i = 0; i < curveBindings.Length; i++)
        {
            propertyNames[i] = curveBindings[i].propertyName;
            AnimationCurve animCurve = AnimationUtility.GetEditorCurve(animClip, curveBindings[i]);
            Debug.Log("curve> " + i + " " + curveBindings[i].path + ", " + curveBindings[i].propertyName);
            arrayKeyFrames[i] = animCurve.keys;
            Debug.Log(animCurve.length);
        }

        
        string content = "";
        int numLines = 0;
        for (int i = 0; i < arrayKeyFrames[0].Length; i++)
        {
            string line = "";
            for (int j = 0; j < arrayKeyFrames.Length; j++)
            {
                //Debug.Log(propertyNames[j] + " : " + arrayKeyFrames[j][i].value + " : " + arrayKeyFrames[j][i].time);
                float val = 0f;
                try
                {
                    val = arrayKeyFrames[j][i].value;
                }
                catch
                {
                    Debug.Log(i + " : " + j);
                    Debug.Log(arrayKeyFrames[j][i].value);
                }
                line += (val).ToString() + ",";
                
                
            }
            content += line.Substring(0, line.Length - 1) + "\n";
            numLines += 1;
        }
        File.WriteAllText(@"" + exportFilePath, content);
        Debug.Log(numLines);
        Debug.Log(arrayKeyFrames[0].Length);*/
    }

}