using System.Collections.Generic;
using UnityEngine;

namespace ITK
{
    [InspectorHelp("A list of commands, used by Command Handlers to specify what they can listen for", "")]
    public class CommandSet : ScriptableObject
    {
        public List<ITKCommand> Commands;
    }
}
