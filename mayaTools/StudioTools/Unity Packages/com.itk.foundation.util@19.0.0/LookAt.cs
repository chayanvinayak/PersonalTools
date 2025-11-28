using UnityEngine;

namespace ITK
{
    public class LookAt : MonoBehaviour
    {
        public Transform target;
        public bool facingZNegative = true;
        public float Strength = 5f;
        public Vector3 Offset = Vector3.zero;


        void Update()
        {
            if (target == null) return;

            var currentPosition = transform.position;
            var targetPosition = target.position;
            var desiredRotation = Quaternion.LookRotation(targetPosition + Offset - currentPosition) * (facingZNegative ? Quaternion.Euler(0, 180, 0) : Quaternion.identity);
            transform.rotation = Quaternion.SlerpUnclamped(transform.rotation, desiredRotation, Strength * Time.deltaTime);
        }
    }
}
