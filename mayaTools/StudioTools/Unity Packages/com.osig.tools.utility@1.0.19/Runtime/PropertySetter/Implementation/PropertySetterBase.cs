// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using UnityEngine;

namespace OSIG.Tools.PropertySetter {

  public abstract class PropertySetterBase {

    [SerializeField]
    internal Component Target = null;

    [SerializeField]
    internal string Name = null;

    [SerializeField]
    internal SetterType Setter = SetterType.Method;

    internal enum SetterType {
      Property,
      Method
    }
  }
}
