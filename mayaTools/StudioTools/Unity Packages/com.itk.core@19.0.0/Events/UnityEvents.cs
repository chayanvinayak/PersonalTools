using System;
using UnityEngine;
using UnityEngine.Events;

namespace ITK
{
    [Serializable]
    public class UnityEventOfInt : UnityEvent<int> { }

    [Serializable]
    public class UnityEventOfBool : UnityEvent<bool> { }

    [Serializable]
    public class UnityEventOfFloat : UnityEvent<float> { }

    [Serializable]
    public class UnityEventOfString : UnityEvent<string> { }

    [Serializable]
    public class UnityEventOfVector2 : UnityEvent<Vector2> { }

    [Serializable]
    public class UnityEventOfDirection2D : UnityEvent<Direction2D> { }

    [Serializable]
    public class UnityEventOfVector3 : UnityEvent<Vector3> { }

    [Serializable]
    public class UnityEventOfPose : UnityEvent<Pose> { }

    [Serializable]
    public class UnityEventOfNullablePose : UnityEvent<Pose?> { }

    [Serializable]
    public class UnityEventOfKeyCode : UnityEvent<KeyCode> { }

    [Serializable]
    public class UnityEventOfElement : UnityEvent<Element> { }

    [Serializable]
    public class UnityEventOfManipulator : UnityEvent<Manipulator> { }

    [Serializable]
    public class UnityEventOfDigit : UnityEvent<Digit> { }

    [Serializable]
    public class UnityEventOfCommand : UnityEvent<ITKCommand> { }
}
