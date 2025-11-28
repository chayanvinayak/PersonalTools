using UnityEngine;
using UnityEditor;
using System.Collections;
using System.IO;

[InitializeOnLoad]
public class Previewer : MonoBehaviour {
	//static string sceneName = Path.GetFileNameWithoutExtension(EditorApplication.currentScene);
	
	// Use this for initialization
	
	[MenuItem("Window/Preview Asset")]
	void previewAsset () {
		//Debug.Log(sceneName.ToString());
		EditorApplication.OpenProject("C:/StarTs/Tools");
		string name = EditorApplication.currentScene;
		EditorApplication.OpenScene("Assets/scene.unity");
		//AssetDatabase.Refresh(ImportAssetOptions.ForceUpdate);
		Debug.Log(name);

	}
	void Start (){
		
	}
	// Update is called once per frame
	void Update () {
		
	}
}




/*
static Autorun()
{
EditorApplication.update += RunOnce;
}
 
static void RunOnce()
{
Debug.Log("RunOnce!");
EditorApplication.update -= RunOnce;
}
*/
