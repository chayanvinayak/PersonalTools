using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace ITK
{
    public class Follow : MonoBehaviour
    {
        public Transform target;
        public Vector3 localOffset = Vector3.zero;
        public bool followX = true;
        public bool followY = true;
        public bool followZ = true;
        public float MinDistance = 0.1f;
        public float MaxDistance = 0.5f;
        public float MinStrength = 0.3f;
        public float MaxStrength = 3f;
        
        void Update()
        {
            if (target == null) return;
            var currentPosition = transform.position;
            var targetPosition = target.position + target.TransformVector(localOffset);
            var desiredPosition = currentPosition;
            if (followX) desiredPosition.x = targetPosition.x;
            if (followY) desiredPosition.y = targetPosition.y;
            if (followZ) desiredPosition.z = targetPosition.z;
            var distance = Vector3.Distance(desiredPosition, currentPosition);
            var lerpFactor = Mathf.Lerp(MinStrength, MaxStrength, Mathf.InverseLerp(MinDistance, MaxDistance, distance));
            transform.position = Vector3.Lerp(currentPosition, desiredPosition, lerpFactor * Time.fixedDeltaTime);
        }
    }

}
