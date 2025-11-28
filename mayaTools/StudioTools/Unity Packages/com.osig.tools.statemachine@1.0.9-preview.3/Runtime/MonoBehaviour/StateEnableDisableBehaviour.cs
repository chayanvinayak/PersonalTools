// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System;
using System.Collections.Generic;
using UnityEngine;

namespace OSIG.Tools.StateMachines {

  public sealed class StateEnableDisableBehaviour : StateMachineReferenceBehaviourBase, ISerializationCallbackReceiver {

    public static readonly PropertyNameContainer PropertyNames = new PropertyNameContainer();

    public class PropertyNameContainer {
      public readonly string INCLUDE_CHILD_STATES = nameof(_includeChildStates);
      public readonly string ENABLE_WHEN = nameof(_enableWhen);
    }

    [SerializeField]
    private StatesRef _referenceState = default;
    public StatesRef ReferenceState {
      get => _referenceState;
      set {
        _referenceState = value;
        if (Application.isPlaying && (Machine?.IsCreated ?? false)) {
          UpdateStateSet();
          UpdateActive();
        }
      }
    }

    [SerializeField]
    private bool _includeChildStates = false;
    public bool IncludeChildStates {
      get => _includeChildStates;
      set {
        _includeChildStates = value;
        if (Application.isPlaying && (Machine?.IsCreated ?? false)) {
          UpdateActive();
        }
      }
    }

    [Tooltip("By default all Unity objects cannot start working until they have had Awake called.  This would mean that " +
             "this component could not auto-enable itself if it started disabled.  By turning on auto-awake, this component " +
             "will be able to automatically start working as soon as the scene is started.")]
    [SerializeField]
    private bool _allowAutoAwake = true;
    public bool AllowAutoAwake {
      get => _allowAutoAwake;
      set => _allowAutoAwake = value;
    }

    [SerializeField]
    private Conditions _enableWhen = Conditions.In;
    public Conditions EnableWhen {
      get => _enableWhen;
      set {
        _enableWhen = value;
        if (Application.isPlaying && (Machine?.IsCreated ?? false)) {
          UpdateActive();
        }
      }
    }

    private List<string> _stateSet = new List<string>();

    [NonSerialized]
    private bool _hasBeenInitialized = false;
    [NonSerialized]
    private bool _hasAwakeBeenCalled = false;

    StateEnableDisableBehaviour() {
      StateMachineDriverSingleton.SubscribeUpdateOnceMultiThreaded(OnInit);
    }

    private void OnInit() {
      if (this == null) {
        return;
      }

      //Never allow Init if we are not an enabled component
      if (!enabled) {
        return;
      }

      //If we don't allow auto-awake, only init once awake has been called
      if (!_allowAutoAwake && !_hasAwakeBeenCalled) {
        return;
      }

#if UNITY_EDITOR
      if (!Application.isPlaying) {
        return;
      }
#endif

      if (Machine != null) {
        Machine.OnCreated += OnMachineCreated;
        Machine.OnMachineUpdated += UpdateActive;

        if (Machine.IsCreated) {
          OnMachineCreated();
          UpdateActive();
        }
      }

      _hasBeenInitialized = true;
    }

    private void Awake() {
      if (!enabled) {
        return;
      }

      _hasAwakeBeenCalled = true;

      if (!_hasBeenInitialized) {
        OnInit();
      }
    }

    private void Start() { }

    private void OnDestroy() {
      if (Machine != null) {
        Machine.OnCreated -= OnMachineCreated;
        Machine.OnMachineUpdated -= UpdateActive;
      }
    }

    private void OnMachineCreated() {
      UpdateStateSet();
      UpdateActive();
    }

    private void UpdateStateSet() {
      _stateSet.Clear();
      foreach (var stateRef in _referenceState) {
        _stateSet.Add(Machine.FindStateName(stateRef));
      }
    }

    private void UpdateActive() {
      bool isTransitioningIn = Machine.IsTransitioningIntoStateSet(_stateSet, _includeChildStates);
      bool isTransitioningOut = Machine.IsTransitioningOutOfStateSet(_stateSet, _includeChildStates);
      bool isInState = Machine.IsInStateSet(_stateSet, _includeChildStates);

      bool shouldBeActive = ((_enableWhen & Conditions.TransitioningIn) != 0 && isTransitioningIn) ||
                            ((_enableWhen & Conditions.TransitioningOut) != 0 && isTransitioningOut) ||
                            ((_enableWhen & Conditions.In) != 0 && isInState) ||
                            ((_enableWhen & Conditions.NotIn) != 0 && !isInState);

      gameObject.SetActive(shouldBeActive);
    }

    public void OnAfterDeserialize() {
      if (Machine != null && !_hasBeenInitialized) {
        StateMachineDriverSingleton.SubscribeUpdateOnceMultiThreaded(OnInit);
      }
    }

    public void OnBeforeSerialize() { }

    public enum Conditions {
      NotIn = 1,
      In = 2,
      TransitioningIn = 4,
      TransitioningOut = 8,
      InOrTransitioning = In | TransitioningIn | TransitioningOut
    }
  }
}
