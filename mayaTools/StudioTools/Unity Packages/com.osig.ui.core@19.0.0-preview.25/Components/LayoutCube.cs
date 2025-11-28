using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using OSIG.Tools.Layout;

[ExecuteAlways]
public class LayoutCube : MonoBehaviour, IOCLayoutListener {
    private MeshFilter meshFilterCache;
    private MeshFilter meshFilter {
        get {
            if (meshFilterCache == null) meshFilterCache = gameObject.GetComponent<MeshFilter>();
            if (meshFilterCache == null) meshFilterCache = gameObject.AddComponent<MeshFilter>();
            return meshFilterCache;
        }
    }

    public Mesh mesh { get; private set; }
    private Vector3[] vertexPoints;
    private int[] triangles;
    Vector2 uv00 = new Vector2(0f, 0f);
    Vector2 uv10 = new Vector2(1f, 0f);
    Vector2 uv01 = new Vector2(0f, 1f);
    Vector2 uv11 = new Vector2(1f, 1f);
    private Vector2[] uvs;

    private void OnEnable() {
        UpdateMesh();
    }

	public void OnApplyLayout(IOCLayoutComponent layoutComponent) {
        var layout = (OCLayoutComponentBase)layoutComponent;
        var min = layout.CurrentMin;
        var max = layout.CurrentMax;
        UpdateMesh(min.x, max.x, min.y, max.y, min.z, max.z);
    }

    private void UpdateMesh(float xMin = -0.5f, float xMax = 0.5f, float yMin = -0.5f, float yMax = 0.5f, float zMin = -0.5f, float zMax = 0.5f) {
        if (vertexPoints == null) vertexPoints = new Vector3[8];

        vertexPoints[0] = new Vector3(xMin, yMin, zMax);
        vertexPoints[1] = new Vector3(xMax, yMin, zMax);
        vertexPoints[2] = new Vector3(xMax, yMin, zMin);
        vertexPoints[3] = new Vector3(xMin, yMin, zMin);

        vertexPoints[4] = new Vector3(xMin, yMax, zMax);
        vertexPoints[5] = new Vector3(xMax, yMax, zMax);
        vertexPoints[6] = new Vector3(xMax, yMax, zMin);
        vertexPoints[7] = new Vector3(xMin, yMax, zMin);

        var vertices = new Vector3[24] {
            vertexPoints[0], vertexPoints[1], vertexPoints[2], vertexPoints[3], // Bottom
	        vertexPoints[7], vertexPoints[4], vertexPoints[0], vertexPoints[3], // Left
	        vertexPoints[4], vertexPoints[5], vertexPoints[1], vertexPoints[0], // Front
	        vertexPoints[6], vertexPoints[7], vertexPoints[3], vertexPoints[2], // Back
	        vertexPoints[5], vertexPoints[6], vertexPoints[2], vertexPoints[1], // Right
	        vertexPoints[7], vertexPoints[6], vertexPoints[5], vertexPoints[4]  // Top
        };

        if (triangles == null) {
            triangles = new int[] {
                3, 1, 0,        3, 2, 1,        // Bottom	
	            7, 5, 4,        7, 6, 5,        // Left
	            11, 9, 8,       11, 10, 9,      // Front
	            15, 13, 12,     15, 14, 13,     // Back
	            19, 17, 16,     19, 18, 17,	    // Right
	            23, 21, 20,     23, 22, 21,	    // Top
            };
        }
        if (uvs == null) {
            uvs = new Vector2[]
            {
                uv11, uv01, uv00, uv10, // Bottom
	            uv11, uv01, uv00, uv10, // Left
	            uv11, uv01, uv00, uv10, // Front
	            uv11, uv01, uv00, uv10, // Back	        
	            uv11, uv01, uv00, uv10, // Right 
	            uv11, uv01, uv00, uv10  // Top
            };
        }

        if (mesh == null) mesh = new Mesh();
        mesh.Clear();
        mesh.vertices = vertices;
        mesh.triangles = triangles;
        mesh.uv = uvs;
        mesh.name = "Layout Cube";
        mesh.RecalculateNormals();
        mesh.RecalculateBounds();
        mesh.Optimize();
        meshFilter.sharedMesh = mesh;
    }
}
