// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System;
using System.Collections.Generic;
using UnityEngine;

namespace OSIG.Tools.StateMachines {

  /// <summary>
  /// This class provides a generic way to create a StateMachine Variable driven by KeyFrame
  /// data.  This class is the most generic version, that allows you to separate the type for
  /// the data stored in the definition, the KeyFrame type, and the Variable type.  If your
  /// types are all the same (which is common) you can use a simpler version of BasicVariableComponent
  /// with only one type argument.
  /// </summary>
  public abstract class BasicVariableComponent<StateDataT, KeyFrameT, VariableT> : 
    StateMachineDefinitionComponent<StateDataT>, IWillCreateVariable {

    [SerializeField]
    private LayerRef _layerRef = default;

    [SerializeField]
    private string _variableName;
    public string VariableName {
      get => _variableName;
      set { _variableName = value; }
    }

    public Type VariableType => typeof(VariableT);

    protected virtual string DefaultBindingName => typeof(VariableT).Name + " Variable";

    public override GUIContent PerComponentTitle => new GUIContent(_variableName);

    public BasicVariableComponent() {
      _variableName = DefaultBindingName;
    }

    protected override void OnValidate() {
      base.OnValidate();

      UpdateAllLinkedMachines();
    }

    public override void OnMachineCreated(StateMachineDefinition def, StateMachine machine) {
      base.OnMachineCreated(def, machine);

      var data = machine.GetOrCreateKeyframeData<KeyFrameT>(_variableName);

      for (int i = 0; i < PerStateData.Count; i++) {
        var getValueArgs = new GetKeyframeValueArgs() {
          Def = def,
          Machine = machine,
          StateData = PerStateData,
          Index = i
        };

        //Always use the callback-form for keyframe data
        //This is to guarantee that any changes to the definition always 
        //properly propogate to linked machines
        data.SetKeyframe(def.States[i].Name, () => GetKeyframeValue(getValueArgs));
      }

      var createVarArgs = new CreateVariableArgs() {
        Def = def,
        Machine = machine,
        KeyframeName = _variableName,
        LayerName = def.GetLayerName(_layerRef)
      };

      var variable = CreateVariable(createVarArgs);

      machine.SetVariable(_variableName, variable);
    }

    /// <summary>
    /// This method is called when the StateMachine is created.  It should return a new
    /// instance of a VariableBase.
    /// </summary>
    protected abstract VariableBase<VariableT> CreateVariable(CreateVariableArgs args);

    /// <summary>
    /// This method will be inserted as the KeyFrame value in the StateMachine.  It will
    /// be called at runtime to produce the keyframe value as the StateMachine transitions.
    /// </summary>
    protected abstract KeyFrameT GetKeyframeValue(GetKeyframeValueArgs args);

    protected struct GetKeyframeValueArgs {
      public StateMachineDefinition Def;
      public StateMachine Machine;
      public List<StateDataT> StateData;
      public int Index;
    }

    protected struct CreateVariableArgs {
      public StateMachineDefinition Def;
      public StateMachine Machine;
      public string KeyframeName;
      public string LayerName;
    }
  }

  /// <summary>
  /// A more-constrained version of the base BasicVariableComponent class.
  /// 
  /// This version uses the same type for both the State Data and the KeyFrame Data.
  /// </summary>
  public abstract class BasicVariableComponent<StateDataAndKeyFrameT, VariableT> : 
    BasicVariableComponent<StateDataAndKeyFrameT, StateDataAndKeyFrameT, VariableT> {

    protected override StateDataAndKeyFrameT GetKeyframeValue(GetKeyframeValueArgs args) {
      return args.StateData[args.Index];
    }
  }

  /// <summary>
  /// A more-constrained version of the base BasicVariableComponent class.
  /// 
  /// This version uses the same type for the State Data, KeyFrame Data, and the Variable itself.
  /// This is the most common use-case, and is used for all of the built-in variable components.
  /// </summary>
  public abstract class BasicVariableComponent<VariableT> : BasicVariableComponent<VariableT, VariableT> { }

}
