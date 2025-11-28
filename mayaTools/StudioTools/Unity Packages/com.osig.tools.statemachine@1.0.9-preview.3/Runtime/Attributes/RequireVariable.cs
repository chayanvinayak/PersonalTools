// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System;
using System.Linq;
using UnityEngine;

namespace OSIG.Tools.StateMachines {

  [AttributeUsage(AttributeTargets.Field, AllowMultiple = true)]
  public class RequireVariable : StateMachineRequirementAttribute {

    public readonly string Name;
    public readonly Type Type;
    public readonly Type PreferredComponentType;

    public RequireVariable(string name, Type type, Type preferredComponentType = null) {
      Name = name;
      Type = type;
      PreferredComponentType = preferredComponentType;
    }

#if UNITY_EDITOR
    public override bool IsSatisfied(StateMachineDefinition definition, out string message) {
      if (definition.Components.OfType<IWillCreateVariable>().
                               Any(v => v.VariableName == Name && v.VariableType == Type)) {
        message = null;
        return true;
      } else {
        message = $"Requires a variable of type {Type.FullName} named {Name}";
        return false;
      }
    }

    public override void OnCreateSatisfactoryMachine(StateMachineDefinition definition) {
      StateMachineDefinitionComponent component = null;
      if (PreferredComponentType != null) {
        component = definition.AddComponent(PreferredComponentType);
      } else {
        if (Type == typeof(float)) {
          component = definition.AddComponent(typeof(FloatVariableComponent));
        } else if (Type == typeof(Color)) {
          component = definition.AddComponent(typeof(ColorVariableComponent));
        } else if (Type == typeof(Vector3)) {
          component = definition.AddComponent(typeof(Vector3VariableComponent));
        }
      }

      if (component is IWillCreateVariable variableComponent) {
        variableComponent.VariableName = Name;
      }
    }
#endif
  }
}
