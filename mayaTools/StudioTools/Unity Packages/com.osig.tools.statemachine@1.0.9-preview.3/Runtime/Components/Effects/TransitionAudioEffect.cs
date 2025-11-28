// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Audio;

namespace OSIG.Tools.StateMachines {

  [AddComponentMenu("Effects/Audio", order: 10)]
  public class TransitionAudioEffect : StateMachineDefinitionComponent<AudioClip> {

    public override GUIContent PerComponentTitle => new GUIContent("Audio Clip", "The audio clip to play when the State Machine enters this state.");

    public EffectTriggerTime TriggerTime = EffectTriggerTime.FinishTransitionIn;

    public float VolumeScale = 1.0f;

    public bool AutoCreateAudioSource = true;

    public AudioMixerGroup MixerGroupOverride = null;

    public enum EffectPlayMode {
      OneShotAtTarget,
      PlayOnTarget
    }

    public enum EffectTriggerTime {
      BeginTransitionIn,
      FinishTransitionIn
    }

    public override void OnMachineCreated(StateMachineDefinition def, StateMachine machine) {
      base.OnMachineCreated(def, machine);

      machine.AddComponent(new Component(this));
    }

    private class Component : IStateMachineComponent {

      public TransitionAudioEffect Parent;
      public AudioSource Source;
      public Dictionary<string, AudioClip> Clips;

      public Component(TransitionAudioEffect parent) {
        Parent = parent;
        Clips = new Dictionary<string, AudioClip>();
      }

      public void OnAttachedToMachine(StateMachine machine) {
        for (int i = 0; i < Parent.PerStateData.Count; i++) {
          Clips[machine.States[i].Name] = Parent.PerStateData[i];
        }

        Source = machine.Target.GetComponent<AudioSource>();
        if (Source == null) {
          if (Parent.AutoCreateAudioSource) {
            Source = machine.Target.gameObject.AddComponent<AudioSource>();
          } else {
            Debug.LogWarning($"TransitionAudioEffect requires an AudioSource on the gameObject {machine.Target.gameObject}");
          }
        }

        if (Source != null && Parent.MixerGroupOverride != null) {
          Source.outputAudioMixerGroup = Parent.MixerGroupOverride;
        }

        if (Source != null) {
          switch (Parent.TriggerTime) {
            case EffectTriggerTime.BeginTransitionIn:
              machine.OnBeginTransitioningIn += OnTransition;
              break;
            case EffectTriggerTime.FinishTransitionIn:
              machine.OnFinishTransitioningIn += OnTransition;
              break;
          }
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
        if (Source != null && Clips.TryGetValue(args.State, out AudioClip clip) && clip != null) {
          Source.PlayOneShot(clip, Parent.VolumeScale);
        }
      }
    }
  }
}
