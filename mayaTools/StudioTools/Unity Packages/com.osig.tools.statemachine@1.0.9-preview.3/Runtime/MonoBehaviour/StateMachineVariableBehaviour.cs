// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System;
using System.Collections.Generic;
using UnityEngine;
using OSIG.Tools.UnityEventDefinitions;

namespace OSIG.Tools.StateMachines {

  public sealed class StateMachineVariableBehaviour : StateMachineReferenceBehaviourBase {

    public static readonly PropertyNameContainer PropertyNames = new PropertyNameContainer();

    public class PropertyNameContainer {
      public readonly string DATA_AMOUNT = nameof(_dataAmount);
      public readonly string VARIABLE_TYPE = nameof(_variableType);
      public readonly string VARIABLE_DATA = nameof(_variableData);
      public readonly string GLOBAL_VARIABLE = nameof(_globalVariable);
      public readonly string GLOBAL_VARIABLE_NAME = nameof(_globalVariableName);
      public readonly string REFERENCE_STATE = nameof(_referenceState);

      public readonly string BOOL_EVENT = nameof(_boolEvent);
      public readonly string INT_EVENT = nameof(_intEvent);
      public readonly string FLOAT_EVENT = nameof(_floatEvent);
      public readonly string VECTOR2_EVENT = nameof(_vector2Event);
      public readonly string VECTOR3_EVENT = nameof(_vector3Event);
      public readonly string VECTOR4_EVENT = nameof(_vector4Event);
      public readonly string COLOR_EVENT = nameof(_colorEvent);
      public readonly string STRING_EVENT = nameof(_stringEvent);

      public readonly string MATERIAL_EVENT = nameof(_materialEvent);
      public readonly string TEXTURE_EVENT = nameof(_textureEvent);
      public readonly string SPRITE_EVENT = nameof(_spriteEvent);

      public readonly string INCLUDE_CHILDREN_STATES = nameof(_includeChildrenStates);
      public readonly string IN_REFERENCE_STATE = nameof(_inReferenceState);
      public readonly string NOT_IN_REFERENCE_STATE = nameof(_notInReferenceState);
    }

    [SerializeField]
    private StatesRef _referenceState = default;

    [Tooltip("If checked, all children of the selected reference states will also be considered when deciding which of " +
             "the two values to use.")]
    [SerializeField]
    private bool _includeChildrenStates = false;

    [SerializeField]
    private LayerRef _variableLayer = default;

    [Header("Variable Settings")]
    [Tooltip("How to configure the data for this variable.  The options are MultiValue, which allows you to specify a unique " +
             "value per state, or BinaryValue, which allows you to specify two values in reference to a single state.")]
    [SerializeField]
    private DataAmount _dataAmount = DataAmount.MultiValue;

    [SerializeField]
    private VariableType _variableType = VariableType.Color;

    [SerializeField]
    private List<StateData> _variableData = new List<StateData>();

    [Tooltip("The data to use when the machine is IN the reference state or states.")]
    [SerializeField]
    private StateData _inReferenceState = default;

    [Tooltip("The data to use when the machine is NOT IN the reference state or states.")]
    [SerializeField]
    private StateData _notInReferenceState = default;

    [SerializeField]
    private BoolUnityEvent _boolEvent = null;

    [SerializeField]
    private IntUnityEvent _intEvent = null;

    [SerializeField]
    private FloatUnityEvent _floatEvent = null;

    [SerializeField]
    private Vector2UnityEvent _vector2Event = null;

    [SerializeField]
    private Vector3UnityEvent _vector3Event = null;

    [SerializeField]
    private Vector4UnityEvent _vector4Event = null;

    [SerializeField]
    private ColorUnityEvent _colorEvent = null;

    [SerializeField]
    private StringUnityEvent _stringEvent = null;

    [SerializeField]
    private MaterialUnityEvent _materialEvent = null;

    [SerializeField]
    private TextureUnityEvent _textureEvent = null;

    [SerializeField]
    private SpriteUnityEvent _spriteEvent = null;

    [Tooltip("If checked, this variable will be set up with a provided name and be available to all other components that " +
     "work with the same state machine.")]
    [SerializeField]
    private bool _globalVariable = false;

    [SerializeField]
    private string _globalVariableName = "Variable Name";

    private KeyframeData<bool> _boolKeyframes;
    private KeyframeData<int> _intKeyframes;
    private KeyframeData<float> _floatKeyframes;
    private KeyframeData<Vector2> _vector2Keyframes;
    private KeyframeData<Vector3> _vector3Keyframes;
    private KeyframeData<Vector4> _vector4Keyframes;
    private KeyframeData<Color> _colorKeyframes;
    private KeyframeData<string> _stringKeyframes;

    private KeyframeData<Material> _materialKeyframes;
    private KeyframeData<Texture2D> _textureKeyframes;
    private KeyframeData<Sprite> _spriteKeyframes;

    private HashSet<string> _referenceStatesSet = new HashSet<string>();

    protected override void OnValidate() {
      base.OnValidate();

      if (Machine != null && Machine.IsCreated) {
        UpdateStates();
      }
    }

    private void Awake() {
      if (Machine != null) {
        Machine.OnCreated += InitMachine;

        if (Machine.IsCreated) {
          InitMachine();
        }
      }

    }

    private void OnDestroy() {
      if (Machine != null) {
        Machine.OnCreated -= InitMachine;
      }
    }

    private void InitMachine() {
      string varName = CalcVarName();
      string layer = Machine.GetLayer(_variableLayer).Name;

      switch (_variableType) {
        case VariableType.Bool:
          _boolKeyframes = Machine.CreateAndBindKeyframeVariable<bool>(varName, layer, b => _boolEvent?.Invoke(b));
          break;
        case VariableType.Int:
          _intKeyframes = Machine.CreateAndBindKeyframeVariable<int>(varName, layer, i => _intEvent?.Invoke(i));
          break;
        case VariableType.Float:
          _floatKeyframes = Machine.CreateAndBindKeyframeVariable<float>(varName, layer, f => _floatEvent?.Invoke(f));
          break;
        case VariableType.Vector2:
          _vector2Keyframes = Machine.CreateAndBindKeyframeVariable<Vector2>(varName, layer, v2 => _vector2Event?.Invoke(v2));
          break;
        case VariableType.Vector3:
          _vector3Keyframes = Machine.CreateAndBindKeyframeVariable<Vector3>(varName, layer, v3 => _vector3Event?.Invoke(v3));
          break;
        case VariableType.Vector4:
          _vector4Keyframes = Machine.CreateAndBindKeyframeVariable<Vector4>(varName, layer, v4 => _vector4Event?.Invoke(v4));
          break;
        case VariableType.Color:
          _colorKeyframes = Machine.CreateAndBindKeyframeVariable<Color>(varName, layer, c => _colorEvent?.Invoke(c));
          break;
        case VariableType.String:
          _stringKeyframes = Machine.CreateAndBindKeyframeVariable<string>(varName, layer, s => _stringEvent?.Invoke(s));
          break;

        case VariableType.Material:
          _materialKeyframes = Machine.CreateAndBindKeyframeVariable<Material>(varName, layer, m => _materialEvent?.Invoke(m));
          break;
        case VariableType.Texture:
          _textureKeyframes = Machine.CreateAndBindKeyframeVariable<Texture2D>(varName, layer, t => _textureEvent?.Invoke(t));
          break;
        case VariableType.Sprite:
          _spriteKeyframes = Machine.CreateAndBindKeyframeVariable<Sprite>(varName, layer, sp => _spriteEvent?.Invoke(sp));
          break;
      }

      _referenceStatesSet.Clear();
      foreach (var stateRef in _referenceState) {
        _referenceStatesSet.Add(Machine.FindStateName(stateRef));
      }

      UpdateStates();
    }

    private void UpdateStates() {
      if (_dataAmount == DataAmount.MultiValue) {
        foreach (var data in _variableData) {
          SetKeyframe(data.StateName, data);
        }
      } else {
        foreach (var state in Machine.States) {
          StateData toUse;

          bool isInSet = false;
          foreach (var refState in _referenceStatesSet) {
            if (StateUtils.Equals(state.Name, refState, _includeChildrenStates)) {
              isInSet = true;
              break;
            }
          }

          if (isInSet) {
            toUse = _inReferenceState;
          } else {
            toUse = _notInReferenceState;
          }

          SetKeyframe(state.Name, toUse);
        }
      }
    }

    private void SetKeyframe(string state, StateData data) {
      switch (_variableType) {
        case VariableType.Bool:
          _boolKeyframes[state] = data.BoolValue;
          break;
        case VariableType.Int:
          _intKeyframes[state] = data.IntValue;
          break;
        case VariableType.Float:
          _floatKeyframes[state] = data.FloatValue;
          break;
        case VariableType.Vector2:
          _vector2Keyframes[state] = data.Vector2Value;
          break;
        case VariableType.Vector3:
          _vector3Keyframes[state] = data.Vector3Value;
          break;
        case VariableType.Vector4:
          _vector4Keyframes[state] = data.Vector4Value;
          break;
        case VariableType.Color:
          _colorKeyframes[state] = data.ColorValue;
          break;
        case VariableType.String:
          _stringKeyframes[state] = data.StringValue;
          break;

        case VariableType.Material:
          _materialKeyframes[state] = data.MaterialValue;
          break;
        case VariableType.Texture:
          _textureKeyframes[state] = data.TextureValue;
          break;
        case VariableType.Sprite:
          _spriteKeyframes[state] = data.SpriteValue;
          break;
      }
    }

    private string CalcVarName() {
      if (_globalVariable) {
        return _globalVariableName;
      } else {
        string name = "__anonVar " + gameObject.name + " ";
        for (int i = 0; i < 32; i++) {
          name = name + "0123456789ABCDEF"[UnityEngine.Random.Range(0, 16)];
        }
        return name;
      }
    }

    public enum VariableType {
      Bool,
      Int,
      Float,
      Color,
      Vector2,
      Vector3,
      Vector4,
      String,

      Material,
      Texture,
      Sprite
    }

    public enum DataAmount {
      MultiValue,
      BinaryValue
    }

    [Serializable]
    public struct StateData {
      public string StateName;

      public bool BoolValue;
      public int IntValue;
      public float FloatValue;
      public Vector2 Vector2Value;
      public Vector3 Vector3Value;
      public Vector4 Vector4Value;
      public Color ColorValue;
      public string StringValue;

      public Material MaterialValue;
      public Texture2D TextureValue;
      public Sprite SpriteValue;
    }
  }
}
