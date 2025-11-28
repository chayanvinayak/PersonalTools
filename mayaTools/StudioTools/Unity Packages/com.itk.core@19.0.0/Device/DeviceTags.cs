using System;

namespace ITK
{
    [Flags]
    public enum DeviceTags
    {
        None       = 0,
        Left       = 1 << 0,
        Right      = 1 << 1,
        Hand       = 1 << 2,
        Head       = 1 << 3,
        Body       = 1 << 4,
        Foot       = 1 << 5,
        Attachable = 1 << 6,
        BodyPart   = 1 << 7,
        All        = ~None,
    }
}
