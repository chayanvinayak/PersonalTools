using System;
using UnityEngine;

namespace ITK
{
    // Derived types should do the following (unfortunately C#'s type system isn't quite powerful enough to express these through generic type constrains):
    //   1) Implement the models event interface
    //   2) Add a [RequireComponent(typeof(<<Derived Model Type>>))]
    [Obsolete("BaseView<M> is being phased out. Just [Depend] on your model instead.")]
    public class BaseView<M> : ElementAddOn where M : DependBehavior
    {
        [Depend(Flags = DependFlags.Sibling | DependFlags.Create)] public M model;
    }
}
