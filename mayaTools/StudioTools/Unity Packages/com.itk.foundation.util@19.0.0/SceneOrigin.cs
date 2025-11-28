using UnityEngine;

namespace ITK
{
    // Unity Scene's annoyingly don't have a single root GameObject, so anything that deals with transform.parent has to accomidate null parent.
    // The SceneOrigin object can stand in as the parent of an object with no parent for transform purposes
    public class SceneOrigin : MonoBehaviour
    {
        static SceneOrigin s_instance;
        public static SceneOrigin Instance
        {
            get
            {
                if (s_instance == null)
                {
                    var obj = new GameObject("SceneOrigin");
                    obj.hideFlags = HideFlags.HideAndDontSave;
                    s_instance = obj.AddComponent<SceneOrigin>();
                }

                return s_instance;
            }
        }

        private void Start()
        {
            transform.SetParent(null, false);
            transform.SetPositionAndRotation(Vector3.zero, Quaternion.identity);
            transform.localScale = Vector3.one;
        }
    }

    public static class SceneOriginExtensions
    {
        public static Transform GetParentOrSceneOrigin(this Transform transform)
        {
            return transform.parent != null ? transform.parent : SceneOrigin.Instance.transform;
        }
    }
}
