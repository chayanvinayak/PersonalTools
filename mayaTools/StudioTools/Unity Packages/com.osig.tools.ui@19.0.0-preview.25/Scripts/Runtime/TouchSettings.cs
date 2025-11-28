using OSIG.Tools.Units;
using UnityEngine;
[CreateAssetMenu(fileName = "TouchSettings", menuName = "Protokit UI/Touch Settings")]
public class TouchSettings : ScriptableObject
{

    public OCValue ContactDepth = new OCValue(0.1f, OCUnits.Meters);

    [Tooltip("Depth required to trigger poke action")]
    public OCValue TouchDownDepth = new OCValue(0.007f, OCUnits.Meters); // aka ActivationDepth, only in world coordinates

    [Tooltip("Depth required to release poke action")]
    public OCValue TouchUpDepth = new OCValue(0.003f, OCUnits.Meters); // should be smaller than PokeTriggerDepth

    [Tooltip("How far can a button travel before it bottoms out, worldspace in meters")]
    public OCValue TouchLimiterDepth = new OCValue(0.007f, OCUnits.Meters); // should be at least as big as PokeTriggerDepth
}
