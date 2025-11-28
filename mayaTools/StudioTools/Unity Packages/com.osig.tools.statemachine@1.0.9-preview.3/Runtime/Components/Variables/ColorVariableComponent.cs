// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using UnityEngine;

namespace OSIG.Tools.StateMachines {
  using Interpolators;

  [AddComponentMenu("Variable/Color")]
  public class ColorVariableComponent : BasicVariableComponent<Color> {

    protected override Color DefaultStateData => Color.white;

    protected override VariableBase<Color> CreateVariable(CreateVariableArgs args) {
      return new InterpolatedVariableBase<Color, ColorInterpolator>(args.KeyframeName, args.LayerName);
    }
  }
}
