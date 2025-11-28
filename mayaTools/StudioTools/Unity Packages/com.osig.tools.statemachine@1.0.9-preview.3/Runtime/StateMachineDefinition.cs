// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System;
using System.Collections.Generic;
using UnityEngine;
#if UNITY_EDITOR
using UnityEditor;
#endif

namespace OSIG.Tools.StateMachines {

  [CreateAssetMenu]
  public class StateMachineDefinition : ScriptableObject, ISubAssetOwner, ICanBakeData {

    public const string STATES_PROP = nameof(_states);
    public const string LAYERS_PROP = nameof(_layers);
    public const string NEXT_STATE_ID_PROP = nameof(_nextStateId);
    public const string NEXT_LAYER_ID_PROP = nameof(_nextLayerId);
    public const string SHOW_STATE_DATA_PROP = nameof(_showStateData);

    [SerializeField]
    private List<StateDefinition> _states = new List<StateDefinition>();
    public IReadOnlyList<StateDefinition> States => _states;

    [SerializeField]
    private List<StateMachineDefinitionComponent> _components = new List<StateMachineDefinitionComponent>();
    public List<StateMachineDefinitionComponent> Components => _components;

    [SerializeField]
    private List<StateMachineLayerDefinition> _layers = new List<StateMachineLayerDefinition>() {
      new StateMachineLayerDefinition() {
        Name = "Main",
        Id = 0,
        DefaultTransition = InterpolationSettings.Default(),
        TransitionOverrides = new List<TransitionOverrideDefinition>()
      }
    };
    public IReadOnlyList<StateMachineLayerDefinition> Layers => _layers;

    [SerializeField]
    private int _nextLayerId = 1;
    public int NextLayerId => _nextLayerId;

    [SerializeField]
    private int _nextStateId = 1;
    public int NextStateId => _nextStateId;

    [SerializeField]
    private bool _showStateData = true;
    public bool ShowStateData => _showStateData;

    public readonly IStateRefContext StateRefContext;
    public readonly ILayerRefContext LayerRefContext;

    public bool DoesDataNeedBaking {
      get {
        foreach (var component in _components) {
          if (component is ICanBakeData baker && baker.DoesDataNeedBaking) {
            return true;
          }
        }
        return false;
      }
    }

    public IEnumerable<UnityEngine.Object> OwnedAssets {
      get {
        return _components;
      }
    }

    public StateMachineDefinition() {
      StateRefContext = new StateContext() { Def = this };
      LayerRefContext = new LayerContext() { Def = this };
    }

    public void BakeData() {
      foreach (var component in _components) {
        if (component is ICanBakeData baker && baker.DoesDataNeedBaking) {
          baker.BakeData();
        }
      }
    }

    public void OnMachineCreated(StateMachine machine) {
      foreach (var state in _states) {
        machine.AddState(state);
      }

      foreach (var layer in _layers) {
        machine.CreateLayer(layer.Name, layer);
      }

      foreach (var component in _components) {
        component.OnMachineCreated(this, machine);
      }
    }

    public string GetLayerName(LayerRef index) {
      if (_layers.Count == 1) {
        return _layers[0].Name;
      }

      for (int i = 0; i < _layers.Count; i++) {
        if (_layers[i].Id == index.Id) {
          return _layers[i].Name;
        }
      }

      return "Main";
    }

    public bool TryFindStateDefinition(string name, out StateDefinition definition) {
      for (int i = 0; i < _states.Count; i++) {
        if (_states[i].Name == name) {
          definition = _states[i];
          return true;
        }
      }
      definition = default;
      return false;
    }

    public bool TryFindStateDefinition(StateRef stateRef) {
      for (int i = 0; i < _states.Count; i++) {
        if (_states[i].Id == stateRef.Id) {
          stateRef = _states[i];
          return true;
        }
      }
      stateRef = default;
      return false;
    }

    public void RemoveComponent(StateMachineDefinitionComponent definition) {
#if UNITY_EDITOR
      Undo.RecordObject(this, "Remove Component");
#endif

      _components.Remove(definition);

#if UNITY_EDITOR
      Undo.DestroyObjectImmediate(definition);
      AssetDatabase.SaveAssets();
#endif
    }

    public StateMachineDefinitionComponent AddComponent(Type type) {
      var newObj = CreateInstance(type) as StateMachineDefinitionComponent;
      newObj.name = type.Name;
      newObj.OnInit(this);

#if UNITY_EDITOR
      Undo.RegisterCreatedObjectUndo(newObj, "Added Component");
      AssetDatabase.AddObjectToAsset(newObj, this);
      AssetDatabase.SetMainObject(this, AssetDatabase.GetAssetPath(this));
      Undo.RecordObject(this, "Added Component");
#endif

      _components.Add(newObj);

#if UNITY_EDITOR
      AssetDatabase.SaveAssets();
#endif

      return newObj;
    }

    public void AddState(string state) {
#if UNITY_EDITOR
      Undo.RecordObject(this, "Added State");
#endif

      _states.Add(new StateDefinition() {
        Name = state,
        Id = _nextStateId++
      });
    }

    public StateMachineLayerDefinition AddLayer(string layerName) {
#if UNITY_EDITOR
      Undo.RecordObject(this, "Added Layer");
#endif

      var newLayer = new StateMachineLayerDefinition() {
        Name = layerName,
        Id = _nextLayerId++
      };

      _layers.Add(newLayer);

      return newLayer;
    }

    private class StateContext : IStateRefContext {

      public StateMachineDefinition Def;

      public int StateCount => Def._states.Count;
      public int GetStateId(int index) => Def._states[index].Id;
      public string GetStateName(int index) => Def._states[index].Name;
    }

    private class LayerContext : ILayerRefContext {

      public StateMachineDefinition Def;

      public int LayerCount => Def._layers.Count;
      public int GetLayerId(int index) => Def._layers[index].Id;
      public string GetLayerName(int index) => Def._layers[index].Name;
    }
  }
}
