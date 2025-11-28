// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Animations;
using UnityEngine.Playables;

namespace OSIG.Tools.StateMachines {

  public class PrefabVariantAnimatorComponent : IStateMachineComponent {

    private PrefabVariantAnimator _parent;
    private string _layer;
    private Animator _animator;
    private PlayableGraph _graph;
    private AnimationMixerPlayable _mixer;

    private Dictionary<string, float> _weights = new Dictionary<string, float>();
    private static List<string> _tmpStates = new List<string>();
    private bool _waitingForAnimatorInit = true;

    public PrefabVariantAnimatorComponent(PrefabVariantAnimator parent, string layerName) {
      _parent = parent;
      _layer = layerName;
    }

    public void OnAttachedToMachine(StateMachine machine) {
#if UNITY_EDITOR
      if (_parent.DoesDataNeedBaking) {
        _parent.BakeData();
      }
#endif

      _animator = machine.Target.GetComponent<Animator>();
      if (_animator == null) {
        _animator = machine.Target.gameObject.AddComponent<Animator>();
      }

      RebuildGraph();
    }

    public void OnRemovedFromMachine(StateMachine machine) {
      _graph.Destroy();
    }

    public void OnMachineUpdated(StateMachine machine) {
      var layer = machine.GetLayer(_layer);

#if UNITY_EDITOR
      if (_parent.DoesDataNeedBaking) {
        _parent.BakeData();
        RebuildGraph();
      }
#endif

      _weights.Clear();
      _tmpStates.Clear();

      _weights[layer.CurrentState] = 1;
      _tmpStates.Add(layer.CurrentState);

      foreach (var transition in layer.CurrentTransitions) {
        if (!_weights.ContainsKey(transition.ToState)) {
          _weights[transition.ToState] = 0;
          _tmpStates.Add(transition.ToState);
        }

        foreach (var state in _tmpStates) {
          if (state == transition.ToState) {
            _weights[state] = Mathf.Lerp(_weights[state], 1, transition.Progress);
          } else {
            _weights[state] = Mathf.Lerp(_weights[state], 0, transition.Progress);
          }
        }
      }

      for (int i = 0; i < _parent.PerStateData.Count; i++) {
        if (!_weights.TryGetValue(machine.States[i].Name, out float weight)) {
          weight = 0;
        }

        _mixer.SetInputWeight(i, weight);
      }

      if (_waitingForAnimatorInit) {
        if (_animator.isInitialized) {
          _waitingForAnimatorInit = false;
          _graph.Evaluate();
        } else {
          StateMachineDriverSingleton.OnMachineUpdateOnce += () => {
            if (_graph.IsValid()) {
              _graph.Evaluate();
            }
          };
        }
      } else {
        _graph.Evaluate();
      }
    }

    private void RebuildGraph() {
      if (_graph.IsValid()) {
        _graph.Destroy();
      }

      _mixer = AnimationPlayableUtilities.PlayMixer(_animator, _parent.PerStateData.Count, out _graph);

      for (int i = 0; i < _parent.PerStateData.Count; i++) {
        var keyframe = _parent.PerStateData[i].Keyframe;
        var keyframePlayable = AnimationClipPlayable.Create(_graph, keyframe);

        _mixer.ConnectInput(i, keyframePlayable, 0);
      }

      _graph.Stop();
    }
  }
}
