// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using UnityEngine;

namespace OSIG.Tools.StateMachines {
  using Interpolators;

  [AddComponentMenu("Variable/Texture", order: 101)]
  public class TextureVariableComponent : BasicVariableComponent<Texture2D> {

    protected override VariableBase<Texture2D> CreateVariable(CreateVariableArgs args) {
      return new InterpolatedVariableBase<Texture2D, JumpInterpolator<Texture2D>>(args.KeyframeName, args.LayerName);
    }
  }
}
