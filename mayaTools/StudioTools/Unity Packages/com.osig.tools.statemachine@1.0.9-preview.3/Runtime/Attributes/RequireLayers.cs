// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System;
using System.Linq;

namespace OSIG.Tools.StateMachines {

  [AttributeUsage(AttributeTargets.Field, AllowMultiple = false)]
  public class RequireLayers : StateMachineRequirementAttribute {

    public readonly string[] Layers;

    public RequireLayers(params string[] layers) {
      Layers = layers;
    }

#if UNITY_EDITOR
    public override bool IsSatisfied(StateMachineDefinition definition, out string message) {
      var missingLayers = Layers.Except(definition.Layers.Select(l => l.Name)).ToList();

      switch (missingLayers.Count) {
        case 0:
          message = null;
          return true;
        case 1:
          message = $"Requires the layer {missingLayers.First()}.";
          return false;
        default:
          message = $"Requires the layers {string.Join(", ", missingLayers.Take(missingLayers.Count - 1))}, and {missingLayers.Last()}.";
          return false;
      }
    }

    public override void OnCreateSatisfactoryMachine(StateMachineDefinition definition) {
      foreach (var layer in Layers) {
        if (!definition.Layers.Any(l => l.Name == layer)) {
          definition.AddLayer(layer);
        }
      }
    }
#endif
  }
}
