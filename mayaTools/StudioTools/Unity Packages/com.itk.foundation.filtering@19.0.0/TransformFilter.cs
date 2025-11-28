using System;
using UnityEngine;

namespace ITK
{
    public class TransformFilter: MonoBehaviour
    {
        public Filter<Vector3> PositionFilter;
        public Filter<Quaternion> RotationFilter;
        public FilterParameters PositionParameters;
        public FilterParameters RotationParameters;

        private void Start()
        {
            PositionFilter = PositionParameters.CreateFilter<Vector3>();
            RotationFilter = RotationParameters.CreateFilter<Quaternion>();
        }

        void LateUpdate()
        {
            var dt = Mathf.Max(1f / 200f, Time.deltaTime);
            transform.position = PositionFilter(transform.position, dt);
            transform.rotation = RotationFilter(transform.rotation, dt);
        }
    }
}
