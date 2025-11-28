// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System.Collections.Generic;
using UnityEngine;

namespace OSIG.Tools.StateMachines {

  [AddComponentMenu("Effects/Spawn Prefab", order: 10)]
  public class SpawnPrefabEffect : StateMachineDefinitionComponent<GameObject> {

    public override GUIContent PerComponentTitle => new GUIContent("Prefab", "The prefab to spawn when the StateMachine enters this state.");

    public EffectTriggerTime TriggerTime = EffectTriggerTime.BeginTransitionIn;

    public bool SpawnAsChild = true;

    public bool MatchTargetPosition = true;

    public bool MatchTargetRotation = true;

    public enum EffectTriggerTime {
      BeginTransitionIn,
      FinishTransitionIn
    }

    public override void OnMachineCreated(StateMachineDefinition def, StateMachine machine) {
      base.OnMachineCreated(def, machine);

      machine.AddComponent(new Component(this));
    }

    private class Component : IStateMachineComponent {

      public SpawnPrefabEffect Parent;
      public Dictionary<string, GameObject> Prefabs = new Dictionary<string, GameObject>();

      public Component(SpawnPrefabEffect parent) {
        Parent = parent;
      }

      public void OnAttachedToMachine(StateMachine machine) {
        for (int i = 0; i < Parent.PerStateData.Count; i++) {
          Prefabs[machine.States[i].Name] = Parent.PerStateData[i];
        }

        switch (Parent.TriggerTime) {
          case EffectTriggerTime.BeginTransitionIn:
            machine.OnBeginTransitioningIn += OnTransition;
            break;
          case EffectTriggerTime.FinishTransitionIn:
            machine.OnFinishTransitioningIn += OnTransition;
            break;
        }
      }

      public void OnRemovedFromMachine(StateMachine machine) {
        switch (Parent.TriggerTime) {
          case EffectTriggerTime.BeginTransitionIn:
            machine.OnBeginTransitioningIn -= OnTransition;
            break;
          case EffectTriggerTime.FinishTransitionIn:
            machine.OnFinishTransitioningIn -= OnTransition;
            break;
        }
      }

      public void OnMachineUpdated(StateMachine machine) { }

      private void OnTransition(StateMachine.StateChangeEventArgs args) {
        if (Prefabs.TryGetValue(args.State, out GameObject prefab) && prefab != null) {
          Vector3 spawnPosition;
          Quaternion spawnRotation;

          if (Parent.MatchTargetPosition) {
            spawnPosition = args.Machine.Target.transform.position;
          } else {
            spawnPosition = prefab.transform.position;
          }

          if (Parent.MatchTargetRotation) {
            spawnRotation = args.Machine.Target.transform.rotation;
          } else {
            spawnRotation = prefab.transform.rotation;
          }

          GameObject instance;
          if (Parent.SpawnAsChild) {
            instance = Instantiate(prefab, spawnPosition, spawnRotation, args.Machine.Target.transform);
          } else {
            instance = Instantiate(prefab, spawnPosition, spawnRotation);
          }
        }
      }
    }
  }
}
