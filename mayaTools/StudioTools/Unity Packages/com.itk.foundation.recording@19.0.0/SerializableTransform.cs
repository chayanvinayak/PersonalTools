using System;
using UnityEngine;

[Serializable]
public class SerializedTransform
{
    public Vector3 p;
    public Quaternion r;
    public Vector3 s;
    // g = true means global position and rotation. Unity is weird about scale.
    public bool g = false;

    public static SerializedTransform From (Transform transform, bool global = false)
    {
        var t = new SerializedTransform();
        t.g = global;

        if (t.g)
        {
            t.p = transform.position;
            t.r = transform.rotation;
            t.s = transform.localScale; // KTODO: Record lossyScale and try to apply it in To()?
        }
        else
        {
            t.p = transform.localPosition;
            t.r = transform.localRotation;
            t.s = transform.localScale;
        }
        return t;
    }

    public void To (Transform transform)
    {
        if (g)
        {
            transform.position = p;
            transform.rotation = r;
            transform.localScale = s;
        }
        else
        {
            transform.localPosition = p;
            transform.localRotation = r;
            transform.localScale = s;
        }
    }
}
