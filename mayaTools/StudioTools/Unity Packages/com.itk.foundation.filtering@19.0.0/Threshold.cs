namespace ITK
{
    public class ThresholdHysteresis
    {
        public float LowerThreshold;
        public float UpperThreshold;

        public ThresholdHysteresis(float lower, float upper)
        {
            LowerThreshold = lower;
            UpperThreshold = upper;
        }

        public bool LessThanThreshold;
        public bool GreaterThanThreshold => !LessThanThreshold;

        public bool Update(float value)
        {
            return LessThanThreshold = value < (LessThanThreshold ? UpperThreshold : LowerThreshold);
        }
    }
}
