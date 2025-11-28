using UnityEditor;


namespace ITK
{
    [InspectorHelp("Adds a global score value for global command handlers.",
   "Must be using the GlobalCommandReceiverFinder to use this ranking component")]
    public class GlobalCommandRanking : CommandReceiverRanking
    {
        [Depend(Flags = DependFlags.Sibling)] public GlobalCommandReceiverFinder GlobalCommandFinder;

        public override float Rank(PotentialCommandReceiver receiver)
        {
            if (GlobalCommandFinder.GlobalHandlers.Contains(receiver.ReceivingElement))
                return 0.0001f;
            return 0;
        }
#if UNITY_EDITOR
        [CustomEditor(typeof(GlobalCommandRanking))]
        [CanEditMultipleObjects]
        public class Editor : ITKEditor<GlobalCommandRanking> { }
#endif
    }
}