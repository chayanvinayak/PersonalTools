// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System;

namespace OSIG.Tools.StateMachines {

  /// <summary>
  /// This attribute can be used to suppress variant animation automatically for neighboring
  /// properties of a specific type.  This is useful when a given component drives another.
  /// You can suppress the animation of the neighboring driven component to ensure that the
  /// variant animation does not conflict with your own property driving.
  /// 
  /// You must specify the type of the component you want to suppress, as well as the full
  /// serialized property path to the property you want to suppress.
  /// </summary>
  [AttributeUsage(AttributeTargets.Class, AllowMultiple = true, Inherited = true)]
  public class SuppressVariantAnimationAttribute : Attribute {

    public readonly Type ComponentType;
    public readonly string PropertyPath;

    public SuppressVariantAnimationAttribute(Type componentType, string propertyPath) {
      ComponentType = componentType;
      PropertyPath = propertyPath;
    }
  }
}
