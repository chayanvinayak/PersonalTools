using System;

namespace ITK
{
    [Obsolete("BaseController<M> is being phased out. Just [Depend] on your model instead.")]
    public class BaseController<M> : ElementAddOn  where M : DependBehavior
    {
        [Depend(Flags = DependFlags.Sibling | DependFlags.Create)] public M model;
    }
}
