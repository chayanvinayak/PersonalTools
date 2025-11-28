using System;

namespace ITK
{
    public enum ManipulatorAction
    {
        None,
        Press,
        Grab,
    }
    
    [Flags]
    public enum ManipulatorActions
    {

        None  = 0b_0000_0000,
        Press = 0b_0000_0010,
        Grab  = 0b_0000_0100,
    }

    public enum ManipulatorButton
    {
        None,
        Primary,
        Secondary,
        Tertiary,
    }

    [Flags]
    public enum ManipulatorButtons
    {
        None      = 0b_0000_0000,
        Primary   = 0b_0000_0001,
        Secondary = 0b_0000_0010,
        Tertiary  = 0b_0000_0100,
    }
}
