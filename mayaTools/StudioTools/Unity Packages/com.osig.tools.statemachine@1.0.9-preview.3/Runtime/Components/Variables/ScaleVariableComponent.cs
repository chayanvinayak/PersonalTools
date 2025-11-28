// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using UnityEngine;

namespace OSIG.Tools.StateMachines {
  using Interpolators;

  [AddComponentMenu("Variable/Scale")]
  public class ScaleVariableComponent : BasicVariableComponent<float, Vector3, Vector3> {

    protected override string DefaultBindingName => "Scale";
    protected override float DefaultStateData => 1;
    public override GUIContent PerComponentTitle => new GUIContent(VariableName, "This value gets multiplied by the base scale to produce the final value.");

    [SerializeField]
    private Vector3 _baseScale = new Vector3(1, 1, 1);

    protected override Vector3 GetKeyframeValue(GetKeyframeValueArgs args) {
      return _baseScale * args.StateData[args.Index];
    }

    protected override VariableBase<Vector3> CreateVariable(CreateVariableArgs args) {
      return new InterpolatedVariableBase<Vector3, Vector3Interpolator>(args.KeyframeName, args.LayerName);
    }
  }
}
