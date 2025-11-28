using UnityEngine;

namespace ITK
{
    public class RealtimeGraph : MonoBehaviour
    {
        public static readonly int Samples = 60 * 3; //~3sec
        public LineRenderer LineRenderer = null;
        public Vector2 Area = new Vector2(1, 0.5f);
        public float Min = 0;
        public float Max = 1;

        Vector3[] positions = new Vector3[Samples];
        float[] values = new float[Samples];
        int head = 0;
        Vector2 positionDelta;

        public void AddValue(float value)
        {
            values[head] = value;
            head = ++head % values.Length; // inc and wrap
        }

        // Update is called once per frame
        void Update()
        {
            // don't produce infinite delta
            if (Max - Min < 0.00001f) Max = Min + 0.00001f;

            // map values to positions
            positionDelta = new Vector2(Area.x / (values.Length - 1), Area.y / (Max - Min));
            for (var i = 0; i < values.Length; ++i)
            {
                positions[i] = GetLocalPosition(i);
            }
            LineRenderer.positionCount = values.Length;
            LineRenderer.SetPositions(positions);
        }

        public Vector2 GetLocalPosition(int i)
        {
            var vi = (head + i) % values.Length;
            var v = values[vi];
            return new Vector2(i * positionDelta.x, (Mathf.Clamp(v, Min, Max) - Min) * positionDelta.y);
        }
    }
}

