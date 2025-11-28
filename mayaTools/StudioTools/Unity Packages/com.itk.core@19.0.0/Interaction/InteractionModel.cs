namespace ITK
{

    public enum InteractionModelCasting
    {
        NoPreference,
        ProjectTowardZ,
        ProjectTowardTargetHit,
        None,
    }

    public enum InteractionModelPriority
    {
        Lowest,
        Low,
        Default,
        High,
        Highest,
    }

    // This component should be attached to an Element to provide information to the InteractionController
    // about how the element prefers to be interacted with.  This should be seen as informative only, it's
    // ultimately the job of the InteractionController to decide how to act on this information.
    public class InteractionModel : DependBehavior
    {
        [Depend(Flags = DependFlags.Sibling)] public Element Element;
        public InteractionModelCasting Casting = InteractionModelCasting.NoPreference;
        public InteractionModelPriority FarFieldPriority = InteractionModelPriority.Default;
        public InteractionModelPriority PokePriority = InteractionModelPriority.Default;
    }
}
