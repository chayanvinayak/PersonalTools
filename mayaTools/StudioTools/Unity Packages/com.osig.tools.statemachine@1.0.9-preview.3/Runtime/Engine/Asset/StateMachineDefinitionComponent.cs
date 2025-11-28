// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System;
using System.Collections.Generic;
using UnityEngine;
#if UNITY_EDITOR
using UnityEditor;
#endif

namespace OSIG.Tools.StateMachines {

  public abstract class StateMachineDefinitionComponent : ScriptableObject {

    public const string PER_STATE_DATA_PROPERTY = "_perStateData";

    [NonSerialized]
    private HashSet<StateMachine> _linkedMachines = new HashSet<StateMachine>();

    public virtual void OnInit(StateMachineDefinition machine) { }

    public virtual void OnMachineCreated(StateMachineDefinition def, StateMachine machine) {
      _linkedMachines.Add(machine);
    }

    protected virtual void OnValidate() { }

    /// <summary>
    /// Calls QueueSingleUpdate on all StateMachines currently using this definition.
    /// This can be useful if you have made some change to the definition that you
    /// want applied right away.
    /// </summary>
    public void UpdateAllLinkedMachines() {
      if (!Application.isPlaying) {
        return;
      }

      foreach (var machine in _linkedMachines) {
        if (machine.IsCreated) {
          machine.QueueSingleUpdate();
        }
      }
    }

    public bool IsExpanded {
      get {
#if UNITY_EDITOR
        return SessionState.GetBool(IS_EXPANDED_PREFIX_KEY + GetInstanceID(), defaultValue: true);
#else
        return false;
#endif
      }
      set {
#if UNITY_EDITOR
        SessionState.SetBool(IS_EXPANDED_PREFIX_KEY + GetInstanceID(), value);
#endif
      }
    }

#if UNITY_EDITOR
    private const string IS_EXPANDED_PREFIX_KEY = "Protokit_StateMachine_ComponentExpanded_";

    [ContextMenu("Remove Component")]
    private void TriggerForRemove() {
      EditorApplication.delayCall += () => {
        var main = AssetDatabase.LoadMainAssetAtPath(AssetDatabase.GetAssetPath(this)) as StateMachineDefinition;
        main.RemoveComponent(this);
      };
    }
#endif
  }

  public interface IHasCustomPerComponentTitle {
    GUIContent PerComponentTitle { get; }
  }

  public abstract class StateMachineDefinitionComponent<StateDataT> : 
    StateMachineDefinitionComponent, IHasCustomPerComponentTitle {

    [SerializeField]
    private List<StateDataT> _perStateData = new List<StateDataT>();
    public List<StateDataT> PerStateData => _perStateData;

    public virtual GUIContent PerComponentTitle => new GUIContent(typeof(StateDataT).Name);

    public override void OnInit(StateMachineDefinition machine) {
      base.OnInit(machine);

      for (int i = 0; i < machine.States.Count; i++) {
        _perStateData.Add(DefaultStateData);
      }
    }

    protected virtual StateDataT DefaultStateData => default;
  }
}
