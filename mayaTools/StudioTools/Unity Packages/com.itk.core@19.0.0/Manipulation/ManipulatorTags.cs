using System;
using UnityEngine;

namespace ITK
{
    // TODO: make this user extensible similar to Unity layers
    // A manipulator can be tagged with zero or more of these.
    // An element can filter manipulators based on a mask.
    // A controller can make logic decisions based on the tags a manipulator has.
    [System.Flags]
    public enum ManipulatorTags
    {
        None     = 0,

        Ray      = 1 << 0,
        Unused1  = 1 << 1,

        Poke     = 1 << 2,
        Pinch    = 1 << 3,

        Left     = 1 << 4,
        Right    = 1 << 5,
        
        Cursor   = 1 << 10,

        Thumb    = 1 << 11,
        Index    = 1 << 12,
        Middle   = 1 << 13,
        Ring     = 1 << 14,
        Pinky    = 1 << 15,

        Gaze     = 1 << 16,

        All      = ~0,
    }
}
