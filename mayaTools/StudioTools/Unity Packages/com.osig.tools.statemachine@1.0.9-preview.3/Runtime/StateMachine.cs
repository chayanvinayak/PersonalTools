// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System;
using System.Linq;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Assertions;
using UnityEngine.Events;
using UnityEngine.Profiling;

namespace OSIG.Tools.StateMachines {
  using UnityEventDefinitions;

  [Serializable]
  public sealed class StateMachine {

    #region PROPERTIES

    public static PropertyNamesContainer PropertyNames = new PropertyNamesContainer();

    public class PropertyNamesContainer {
      public readonly string DEFINITION = nameof(_definition);
      public readonly string UPDATE_EVERTY_FRAME = nameof(_updateEveryFrame);
      public readonly string EVENTS = nameof(_events);
      public readonly string VARIABLE_BINDINGS = nameof(_variableBindings);
      public readonly string BINDING_REF = nameof(ColorBinding.BindingRef);

      public readonly string BOOL_BINDINGS = nameof(_boolBindings);
      public readonly string INT_BINDINGS = nameof(_intBindings);
      public readonly string FLOAT_BINDINGS = nameof(_floatBindings);
      public readonly string COLOR_BINDINGS = nameof(_colorBindings);
      public readonly string VEC2_BINDINGS = nameof(_vector2Bindings);
      public readonly string VEC3_BINDINGS = nameof(_vector3Bindings);
      public readonly string VEC4_BINDINGS = nameof(_vector4Bindings);
      public readonly string QUAT_BINDINGS = nameof(_quaternionBindings);
      public readonly string STRING_BINDINGS = nameof(_stringBindings);
      public readonly string MAT_BINDINGS = nameof(_materialBindings);
      public readonly string TEX_BINDINGS = nameof(_textureBindings);
      public readonly string SPRITE_BINDINGS = nameof(_spriteBindings);
    }

    [SerializeField]
    private StateMachineDefinition _definition = null;
    /// <summary>
    /// Sets the definition to use as a template when the state machine is created.
    /// It is important to note that if the state machine is already created, this operation
    /// will not have any effect until the state machine is destroyed and re-created.
    /// </summary>
    public StateMachineDefinition Definition {
      get => _definition;
      set => _definition = value;
    }

    [Tooltip("If true, this StateMachine will update every frame, whether or not a transition is currently happening.")]
    [SerializeField]
    private bool _updateEveryFrame = false;
    /// <summary>
    /// Sets whether or not this StateMachine should update every frame, rather than just
    /// when a transition is occurring.  This property is safe to set and get whether or
    /// not the StateMachine is currently created.
    /// </summary>
    public bool UpdateEveryFrame {
      get => _updateEveryFrame;
      set {
        if (_updateEveryFrame == value) {
          return;
        }

        _updateEveryFrame = value;

        if (IsCreated && _updateEveryFrame && !_isTicking) {
          //If we are a created StateMachine, and we just switched from
          //NOT updating every frame TO updating every frame, make sure to
          //subscribe to the delegate
          StateMachineDriverSingleton.OnMachineUpdate += _tickDelegate;
          _isTicking = true;
        }
      }
    }

    [SerializeField]
    private Events _events = Events.Default;

    [SerializeField]
    private VariableBindings _variableBindings = default;

    #endregion

    #region EVENTS

    /// <summary>
    /// This event is dispatched every time the machine is created.  It is dispatched at the
    /// end of the creation process, only if machine was successfully created.
    /// </summary>
    public event Action OnCreated;

    /// <summary>
    /// Called every time the machine receives an update tick.  This always happens during each
    /// update frame of a transition, but can also happen on other update frames if the machine
    /// is configured to update every frame.
    /// </summary>
    public event Action OnMachineUpdated;

    /// <summary>
    /// This event is dispatched every time the machine is destroyed.  It is dispatched right at
    /// the start of the destroy process, which always succeeds 
    /// </summary>
    public event Action OnDestroyed;

    public event Action<StateChangeEventArgs> OnStateTransitionedInOrOutThisFrame;

    public event Action<StateChangeEventArgs> OnAnyTransitionEvent;

    public event Action<StateChangeEventArgs> OnBeginTransitioningIn;
    public event Action<StateChangeEventArgs> OnFinishTransitioningIn;
    public event Action<StateChangeEventArgs> OnBeginTransitioningOut;
    public event Action<StateChangeEventArgs> OnFinishTransitioningOut;

    private Queue<StateChangeEventArgs> _eventQueue = new Queue<StateChangeEventArgs>();
    private static HashSet<string> _tmpUpdatedStates = new HashSet<string>();

    private void UpdateMachineAndDispatchEvents() {
      Profiler.BeginSample("Update Machine", _target);

      Profiler.BeginSample("Update Variables", _target);
      foreach (var pair in _variables) {
        try {
          pair.Value.UpdateVariable(this);
        } catch (Exception e) {
          Debug.LogException(e);
        }
      }
      Profiler.EndSample();

      Profiler.BeginSample("Update Bindings", _target);
      foreach (var pair in _variables) {
        var variableName = pair.Key;
        var variable = pair.Value;

        if (_bindings.TryGetValue(variableName, out HashSet<object> bindingSet)) {
          foreach (var binding in bindingSet) {
            variable.ApplyToBinding(binding);
          }
        }
      }
      Profiler.EndSample();

      Profiler.BeginSample("Update Components", _target);
      if (_components != null) {
        foreach (var component in _components) {
          try {
            component.OnMachineUpdated(this);
          } catch (Exception e) {
            Debug.LogException(e);
          }
        }
      }
      Profiler.EndSample();

      Profiler.BeginSample("Dispatch Events", _target);
      while (_eventQueue.Count > 0) {
        var e = _eventQueue.Dequeue();

        _tmpUpdatedStates.Add(e.State);

        try {
          OnAnyTransitionEvent?.Invoke(e);
        } catch (Exception ex) {
          Debug.LogException(ex);
        }

        try {
          switch (e.Type) {
            case EventType.BeginTransitionIn:
              OnBeginTransitioningIn?.Invoke(e);
              _events.OnBeginTransitioningIn?.Invoke(e.State);
              break;
            case EventType.BeginTransitionOut:
              OnBeginTransitioningOut?.Invoke(e);
              _events.OnBeginTransitioningOut?.Invoke(e.State);
              break;
            case EventType.FinishTransitionIn:
              OnFinishTransitioningIn?.Invoke(e);
              _events.OnFinishTransitioningIn?.Invoke(e.State);
              break;
            case EventType.FinishTransitionOut:
              OnFinishTransitioningOut?.Invoke(e);
              _events.OnFinishTransitioningOut?.Invoke(e.State);
              break;
            default:
              Debug.LogWarning("Should not enqueue a transition of type " + e.Type);
              break;
          }
        } catch (Exception ex) {
          Debug.LogException(ex);
        }
      }

      foreach (var state in _tmpUpdatedStates) {
        try {
          OnStateTransitionedInOrOutThisFrame?.Invoke(new StateChangeEventArgs() {
            Machine = this,
            State = state,
            Type = EventType.StateChangedThisFrame
          });
        } catch (Exception e) {
          Debug.LogException(e);
        }
      }

      _tmpUpdatedStates.Clear();

      try {
        OnMachineUpdated?.Invoke();
      } catch (Exception e) {
        Debug.LogException(e);
      }

      Profiler.EndSample();
      Profiler.EndSample();
    }

    [Serializable]
    internal struct Events {

      public static readonly Events Default = new Events() {
        OnBeginTransitioningIn = default,
        OnFinishTransitioningIn = default,
        OnBeginTransitioningOut = default,
        OnFinishTransitioningOut = default
      };

      public StringUnityEvent OnBeginTransitioningIn;
      public StringUnityEvent OnFinishTransitioningIn;
      public StringUnityEvent OnBeginTransitioningOut;
      public StringUnityEvent OnFinishTransitioningOut;
    }

    public enum EventType {
      StateChangedThisFrame,

      BeginTransitionIn,
      FinishTransitionIn,
      BeginTransitionOut,
      FinishTransitionOut
    }

    public struct StateChangeEventArgs {
      public StateMachine Machine;
      public string State;
      public EventType Type;
    }

    #endregion

    #region LIFETIME

    private Component _target;
    public Component Target => _target;

    private Action _tickDelegate;

    /// <summary>
    /// An overload of the main Create method that takes a StateRef as a parameter instead of a string.  This StateRef should
    /// be created and maintained using the same StateRefContext returned by this StateMachine.
    /// </summary>
    public void Create(Component target, StateRef startingState) {
      string startingStateName = FindStateName(startingState);
      if (string.IsNullOrEmpty(startingStateName)) {
        startingStateName = "Default State";
      }

      Create(target, startingStateName);
    }

    /// <summary>
    /// Creates the State Machine instance.  A constructed or properly serialized StateMachine needs to be Created before
    /// it can be used.  Before a StateMachine is Created it is in an idle state and cannot be queried.  When creating 
    /// a StateMachine you need to provide the target component that the StateMachine will execute relative to, as well as
    /// the starting state.
    /// 
    /// When Created, a StateMachine will initialize itself using its attached StateMachineDefinition, which might add states,
    /// layers, components, or otherwise make any initial changes to the StateMachine.  Afterwards, if there is no state that
    /// matches the starting state, one will be created.  Afterwards, if there is no layer named Main, one will be created.
    /// 
    /// When Creating a StateMachine, the OnBeginTransitioningIn and OnFinishTransitioningIn events will be dispatched for
    /// the starting state, with no time in between them.
    /// </summary>
    public void Create(Component target, string startingState) {
      try {
        if (_isCreated) {
          throw new InvalidOperationException("Cannot call Create on a StateMachine that is already created.");
        }

        if (target == null) {
          throw new ArgumentException("Cannot call Create with a null target reference.");
        }

        if (string.IsNullOrEmpty(startingState)) {
          throw new ArgumentNullException(nameof(startingState), "Cannot create a state machine without first specifying which state it starts in.");
        }

        _target = target;
        _isCreated = true;

        if (_tickDelegate == null) {
          _tickDelegate = Tick;
        }

        if (_definition != null) {
          //Try to resolve starting state to something specified by the definition, if possible
          StateUtils.TryResolveState(_definition.States, startingState, ref startingState, out _);
        }

        _statePath.Add(new StateWithAge() {
          Name = startingState,
          Age = 0
        });

        if (_definition != null) {
          _definition.OnMachineCreated(this);
        }

        if (!_states.Any(s => s.Name == startingState)) {
          _states.Add(new StateDefinition() {
            Name = startingState,
            Id = 0
          });
        }

        if (!_layers.Any(l => l.Name == "Main")) {
          CreateLayer("Main", new StateMachineLayerDefinition() {
            Name = "Main",
            Id = 0,
            DefaultTransition = InterpolationSettings.Default(),
            TransitionOverrides = new List<TransitionOverrideDefinition>()
          });
        }

        foreach (var layer in _layers) {
          layer.CurrentStateWithCount = _statePath[0];
        }

        void SetupBinding<T, K>(T[] bindings, Func<T, (StateMachineDefinitionComponent, UnityEvent<K>)> props) {
          //If the array is null, it simply hasn't yet been deserialized, and can be considered equivalent to an empty array
          if (bindings == null) {
            return;
          }

          foreach (var binding in bindings) {
            var (reference, onChanged) = props(binding);

            //If the reference is null, it might mean the component has been destroyed, or that the wrong
            //type was assigned.  We check for this here to prevent a null reference exception
            if ((reference as IWillCreateVariable)?.VariableName is string name) {
              Bind<K>(name, onChanged.Invoke);
            }
          }
        }

        SetupBinding(_boolBindings, b => (b.BindingRef, b.OnBindingChanged));
        SetupBinding(_intBindings, b => (b.BindingRef, b.OnBindingChanged));
        SetupBinding(_floatBindings, b => (b.BindingRef, b.OnBindingChanged));
        SetupBinding(_vector2Bindings, b => (b.BindingRef, b.OnBindingChanged));
        SetupBinding(_vector3Bindings, b => (b.BindingRef, b.OnBindingChanged));
        SetupBinding(_vector4Bindings, b => (b.BindingRef, b.OnBindingChanged));
        SetupBinding(_quaternionBindings, b => (b.BindingRef, b.OnBindingChanged));
        SetupBinding(_colorBindings, b => (b.BindingRef, b.OnBindingChanged));
        SetupBinding(_stringBindings, b => (b.BindingRef, b.OnBindingChanged));
        SetupBinding(_materialBindings, b => (b.BindingRef, b.OnBindingChanged));
        SetupBinding(_textureBindings, b => (b.BindingRef, b.OnBindingChanged));
        SetupBinding(_spriteBindings, b => (b.BindingRef, b.OnBindingChanged));

        _eventQueue.Enqueue(new StateChangeEventArgs() {
          Machine = this,
          State = startingState,
          Type = EventType.BeginTransitionIn
        });

        _eventQueue.Enqueue(new StateChangeEventArgs() {
          Machine = this,
          State = startingState,
          Type = EventType.FinishTransitionIn
        });

        try {
          OnCreated?.Invoke();
        } catch (Exception e) {
          Debug.LogException(e);
        }

        UpdateMachineAndDispatchEvents();

        if (_updateEveryFrame && !_isTicking) {
          StateMachineDriverSingleton.OnMachineUpdate += _tickDelegate;
          _isTicking = true;
        }

        StateMachineDriverSingleton.EnsureInstanceExists();
      } catch (Exception e) {
        Debug.LogException(e);

        if (_isTicking) {
          StateMachineDriverSingleton.OnMachineUpdate -= _tickDelegate;
          _isTicking = false;
        }
        _components.Clear();
        _states.Clear();
        _statePath.Clear();
        _layers.Clear();
        _variables.Clear();
        _target = null;
        _isCreated = false;

        throw new AggregateException("State Machine could not be created due to an unexpected error, this might have left the State Machine in an invalid state.", e);
      }
    }

    /// <summary>
    /// Destroys the StateMachine.  Once a StateMachine has been destroyed, it loses all States, KeyframeData, Bindings, Components,
    /// and any other data that was changed while it was Created.  In order to be used again the StateMachine can be Created again, which
    /// will re-initialize it to a new state again.
    /// 
    /// Any in-progress transitions will not be completed when a StateMachine is destroyed.
    /// </summary>
    public void Destroy() {
      ThrowIfNotCreated(nameof(Destroy));

      try {
        try {
          OnDestroyed?.Invoke();
        } catch (Exception e) {
          Debug.LogException(e);
        }

        if (_isTicking) {
          StateMachineDriverSingleton.OnMachineUpdate -= _tickDelegate;
          _isTicking = false;
        }

        UnbindAll();

        if (_components != null) {
          foreach (var component in _components) {
            component.OnRemovedFromMachine(this);
          }
          _components.Clear();
        }
      } finally {
        if (_components != null) {
          _components.Clear();
        }

        _states.Clear();
        _statePath.Clear();
        _layers.Clear();
        _variables.Clear();
        _target = null;
        _isCreated = false;
      }
    }

    private void Tick() {
      Profiler.BeginSample("StateMachine Tick", _target);
      for (int i = 0; i < _layers.Count; i++) {
        _layers[i].UpdateTransitions();
      }

      UpdateStatePathFromLayers();

      //If the above logic left us in a state where we are _not_ currently transitioning, and we have
      //some queued transitions, trigger the next right away.  This way by the time events are dispatched
      //we are already performing the next transition.
      if (!IsCurrentlyTransitioning && _transitionQueue != null && _transitionQueue.Count > 0) {
        TransitionToState(_transitionQueue.Dequeue());
      }

      UpdateMachineAndDispatchEvents();

      if (_statePath.Count <= 1 && !_updateEveryFrame) {
        StateMachineDriverSingleton.OnMachineUpdate -= _tickDelegate;
        _isTicking = false;
      }
      Profiler.EndSample();
    }

    #endregion

    #region BINDINGS

    private Dictionary<string, HashSet<object>> _bindings = new Dictionary<string, HashSet<object>>();

    /// <summary>
    /// Binds a given delegate to a given variable name.  
    /// 
    /// If a variable with the given name is added AFTER Bind has been called, the binding will be
    /// applied retroactively.  The binding binds directly against the variable NAME, not any existing
    /// VARIABLE with that name.  This means that if no variable exists with this name, the binding will still
    /// succeed without error.
    /// 
    /// Note that all bindings are automatically removed when the StateMachine is Destroyed, and don't need
    /// to be cleaned up manually.
    /// </summary>
    public void Bind<T>(string variableName, Action<T> onVariableChanged) {
      ThrowIfNotCreated(nameof(Bind));

      if (!_bindings.TryGetValue(variableName, out HashSet<object> bindingSet)) {
        bindingSet = new HashSet<object>();
        _bindings[variableName] = bindingSet;
      }

      bindingSet.Add(onVariableChanged);
    }

    /// <summary>
    /// Unbinds a given delegate from a given variable name.  Will return false but not error if
    /// the binding wasn't bound in the first place.
    /// 
    /// Note that all bindings are automatically removed when the StateMachine is Destroyed, and don't need
    /// to be cleaned up manually.
    /// </summary>
    public bool Unbind<T>(string variableName, Action<T> onVariableChanged) {
      ThrowIfNotCreated(nameof(Unbind));

      if (!_bindings.TryGetValue(variableName, out HashSet<object> bindingSet)) {
        return false;
      }

      return bindingSet.Remove(onVariableChanged);
    }

    /// <summary>
    /// Unbinds all delegates from this StateMachine.
    /// </summary>
    public void UnbindAll() {
      ThrowIfNotCreated(nameof(UnbindAll));

      //Don't clear _bindings set, just clear the individual subset
      //Should help prevent allocating new sets in the case that the StateMachine
      //is re-created with similar variable names, since we won't need to re-allocate
      //sets for those variables.
      foreach (var bindPair in _bindings) {
        bindPair.Value.Clear();
      }
    }

    [SerializeField]
    private BoolBinding[] _boolBindings = null;

    [SerializeField]
    private IntBinding[] _intBindings = null;

    [SerializeField]
    private FloatBinding[] _floatBindings = null;

    [SerializeField]
    private ColorBinding[] _colorBindings = null;

    [SerializeField]
    private Vector2Binding[] _vector2Bindings = null;

    [SerializeField]
    private Vector3Binding[] _vector3Bindings = null;

    [SerializeField]
    private Vector4Binding[] _vector4Bindings = null;

    [SerializeField]
    private QuaternionBinding[] _quaternionBindings = null;

    [SerializeField]
    private StringBinding[] _stringBindings = null;

    [SerializeField]
    private MaterialBinding[] _materialBindings = null;

    [SerializeField]
    private TextureBinding[] _textureBindings = null;

    [SerializeField]
    private SpriteBinding[] _spriteBindings = null;

    //Dummy struct for expand/hide functionality
    [Serializable]
    private struct VariableBindings {
      [SerializeField]
      private bool _dummy;
    }

    [Serializable]
    internal struct BoolBinding {

      public static readonly BoolBinding Default = new BoolBinding() {
        BindingRef = default,
        OnBindingChanged = default
      };

      public StateMachineDefinitionComponent BindingRef;
      public BoolUnityEvent OnBindingChanged;
    }

    [Serializable]
    internal struct IntBinding {

      public static readonly IntBinding Default = new IntBinding() {
        BindingRef = default,
        OnBindingChanged = default
      };

      public StateMachineDefinitionComponent BindingRef;
      public IntUnityEvent OnBindingChanged;
    }

    [Serializable]
    internal struct FloatBinding {

      public static readonly FloatBinding Default = new FloatBinding() {
        BindingRef = default,
        OnBindingChanged = default
      };

      public StateMachineDefinitionComponent BindingRef;
      public FloatUnityEvent OnBindingChanged;
    }

    [Serializable]
    internal struct ColorBinding {

      public static readonly ColorBinding Default = new ColorBinding() {
        BindingRef = default,
        OnBindingChanged = default
      };

      public StateMachineDefinitionComponent BindingRef;
      public ColorUnityEvent OnBindingChanged;
    }

    [Serializable]
    internal struct Vector2Binding {

      public static readonly Vector2Binding Default = new Vector2Binding() {
        BindingRef = default,
        OnBindingChanged = default
      };

      public StateMachineDefinitionComponent BindingRef;
      public Vector2UnityEvent OnBindingChanged;
    }

    [Serializable]
    internal struct Vector3Binding {

      public static readonly Vector3Binding Default = new Vector3Binding() {
        BindingRef = default,
        OnBindingChanged = default
      };

      public StateMachineDefinitionComponent BindingRef;
      public Vector3UnityEvent OnBindingChanged;
    }

    [Serializable]
    internal struct Vector4Binding {

      public static readonly Vector4Binding Default = new Vector4Binding() {
        BindingRef = default,
        OnBindingChanged = default
      };

      public StateMachineDefinitionComponent BindingRef;
      public Vector4UnityEvent OnBindingChanged;
    }

    [Serializable]
    internal struct QuaternionBinding {

      public static readonly QuaternionBinding Default = new QuaternionBinding() {
        BindingRef = default,
        OnBindingChanged = default
      };

      public StateMachineDefinitionComponent BindingRef;
      public QuaternionUnityEvent OnBindingChanged;
    }

    [Serializable]
    internal struct StringBinding {

      public static readonly StringBinding Default = new StringBinding() {
        BindingRef = default,
        OnBindingChanged = default
      };

      public StateMachineDefinitionComponent BindingRef;
      public StringUnityEvent OnBindingChanged;
    }

    [Serializable]
    internal struct MaterialBinding {

      public static readonly MaterialBinding Default = new MaterialBinding() {
        BindingRef = default,
        OnBindingChanged = default
      };

      public StateMachineDefinitionComponent BindingRef;
      public MaterialUnityEvent OnBindingChanged;
    }

    [Serializable]
    internal struct TextureBinding {

      public static readonly TextureBinding Default = new TextureBinding() {
        BindingRef = default,
        OnBindingChanged = default
      };

      public StateMachineDefinitionComponent BindingRef;
      public Texture2DUnityEvent OnBindingChanged;
    }

    [Serializable]
    internal struct SpriteBinding {

      public static readonly SpriteBinding Default = new SpriteBinding() {
        BindingRef = default,
        OnBindingChanged = default
      };

      public StateMachineDefinitionComponent BindingRef;
      public SpriteUnityEvent OnBindingChanged;
    }

    #endregion

    #region STATES

    private List<StateDefinition> _states = new List<StateDefinition>();
    private List<StateWithAge> _statePath = new List<StateWithAge>();
    internal IReadOnlyList<StateWithAge> StatePath => _statePath;
    private StateContext _stateRefContext;
    private LayerContext _layerRefContext;

    /// <summary>
    /// The current list of States in this StateMachine.  Will always contain at least the 
    /// starting state, as well as any states created by any linked StateMachineDefinition.
    /// </summary>
    public IReadOnlyList<StateDefinition> States {
      get {
        ThrowIfNotCreated(nameof(States));
        return _states;
      }
    }

    /// <summary>
    /// The current state this StateMachine is in.
    /// 
    /// If there are any number of transitions in progress this state will be the OLDEST
    /// state along that transition path.
    /// </summary>
    public string CurrentState {
      get {
        ThrowIfNotCreated(nameof(CurrentState));
        return _statePath[0].Name;
      }
    }

    /// <summary>
    /// The state that is the current destination of this StateMachine.  If there are no transitions
    /// in progress, this is equal to CurrentState.
    /// 
    /// If there are any number of transitions in progress this state will be the NEWEST
    /// state along that transition path.
    /// </summary>
    public string DestinationState {
      get {
        ThrowIfNotCreated(nameof(DestinationState));
        return _statePath[_statePath.Count - 1].Name;
      }
    }

    /// <summary>
    /// The current IStateRefContext that can be used to edit and create StateRef structures.
    /// 
    /// This method is safe to call even if the StateMachine hasn't been created yet, but it will
    /// return null if there is no context that can be determined.
    /// </summary>
    public IStateRefContext StateRefContext {
      get {
        if (IsCreated || _definition != null) {
          _stateRefContext = _stateRefContext ?? new StateContext() { Machine = this };
          return _stateRefContext;
        } else {
          return null;
        }
      }
    }

    /// <summary>
    /// The current ILayerRefContext that can be used to edit and create LayerRef structures. 
    /// 
    /// This method is safe to call even if the StateMachine hasn't been created yet, but it will
    /// return null if there is no context that can be determined.
    /// </summary>
    public ILayerRefContext LayerRefContext {
      get {
        if (IsCreated || _definition != null) {
          _layerRefContext = _layerRefContext ?? new LayerContext() { Machine = this };
          return _layerRefContext;
        } else {
          return null;
        }
      }
    }

    /// <summary>
    /// Given a StateRef that was created with this StateMachines StateRefContext, get the name
    /// of the state.  This method is a Find operation, and the results should be cached for efficiency.
    /// 
    /// This method returns null if the given state ref does not match to any name.
    /// 
    /// This method is safe to call even if the StateMachine hasn't been created yet.
    /// </summary>
    public string FindStateName(StateRef stateRef) {
      if (IsCreated) {
        for (int i = 0; i < _states.Count; i++) {
          if (_states[i].Id == stateRef.Id) {
            return _states[i].Name;
          }
        }
      } else if (_definition != null) {
        for (int i = 0; i < _definition.States.Count; i++) {
          if (_definition.States[i].Id == stateRef.Id) {
            return _definition.States[i].Name;
          }
        }
      }

      return null;
    }

    /// <summary>
    /// Given the name of a State, tries to get a StateRef that can be used to refer to it later.
    /// 
    /// This method is safe to call even if the StateMachine hasn't been created yet.
    /// </summary>
    public bool TryFindStateRef(string stateName, out StateRef stateRef) {
      if (IsCreated) {
        for (int i = 0; i < _states.Count; i++) {
          if (_states[i].Name == stateName) {
            stateRef = _states[i];
            return true;
          }
        }
      } else if (_definition != null) {
        for (int i = 0; i < _definition.States.Count; i++) {
          if (_definition.States[i].Name == stateName) {
            stateRef = _definition.States[i];
            return true;
          }
        }
      }

      stateRef = default;
      return false;
    }

    /// <summary>
    /// Returns whether or not any incomplete transitions enter the referenceState.
    /// 
    /// If includeDescendants is true, consider the set referenceState and its descendants.  This
    /// method returns whether or not any incomplete transitions transition from outside to inside
    /// that set.
    /// 
    /// Consider the case where there is one transition from A/B/C to A/B
    ///   IsTransitioningIntoState("A/B")         = true
    ///   IsTransitioningIntoState("A/B", true)   = false
    /// </summary>
    public bool IsTransitioningIntoState(string referenceState, bool includeDescendants = false) {
      if (!_isCreated) {
        return false;
      }

      Assert.AreNotEqual(0, _statePath.Count);

      //If no transitions are happening, always return false
      if (_statePath.Count == 1) {
        return false;
      }

      string last = _statePath[_statePath.Count - 1].Name;
      string second = _statePath[_statePath.Count - 2].Name;

      bool isLastInSet = false;
      bool isSecondInSet = false;

      if (StateUtils.Equals(last, referenceState, includeDescendants)) {
        isLastInSet = true;
      }
      if (StateUtils.Equals(second, referenceState, includeDescendants)) {
        isSecondInSet = true;
      }

      return isLastInSet && !isSecondInSet;
    }

    /// <summary>
    /// Returns whether or not any incomplete transitions transition from outside to inside the given
    /// state set.
    /// 
    /// If includeDescendants is true, the considered state set includes all descendants of all states in
    /// the state set.
    /// </summary>
    public bool IsTransitioningIntoStateSet(List<string> stateSet, bool includeDescendants = false) {
      if (!_isCreated) {
        return false;
      }

      Assert.AreNotEqual(0, _statePath.Count);

      //If no transitions are happening, always return false
      if (_statePath.Count == 1) {
        return false;
      }

      string last = _statePath[_statePath.Count - 1].Name;
      string second = _statePath[_statePath.Count - 2].Name;

      bool isLastInSet = false;
      bool isSecondInSet = false;

      for (int i = 0; i < stateSet.Count; i++) {
        if (StateUtils.Equals(last, stateSet[i], includeDescendants)) {
          isLastInSet = true;
        }
        if (StateUtils.Equals(second, stateSet[i], includeDescendants)) {
          isSecondInSet = true;
        }
      }

      return isLastInSet && !isSecondInSet;
    }

    /// <summary>
    /// Returns whether or not any incomplete transitions leave the referenceState.
    /// 
    /// If includeDescendants is true, consider the set referenceState and its descendants.  This
    /// method returns whether or not any incomplete transitions transition from inside to outside
    /// that set.
    /// 
    /// Consider the case where there is one transition from A/B to A/B/C
    ///   IsTransitioningOutOfState("A/B")         = true
    ///   IsTransitioningOutOfState("A/B", true)   = false
    /// </summary>
    public bool IsTransitioningOutOfState(string referenceState, bool includeDescendants = false) {
      if (!_isCreated) {
        return false;
      }

      Assert.AreNotEqual(0, _statePath.Count);

      //If no transitions are happening, always return false
      if (_statePath.Count == 1) {
        return false;
      }

      string last = _statePath[_statePath.Count - 1].Name;

      bool isLastInSet = false;
      bool isAnyOtherInSet = false;

      if (StateUtils.Equals(last, referenceState, includeDescendants)) {
        isLastInSet = true;
      }

      for (int i = 0; i < _statePath.Count - 1; i++) {
        if (StateUtils.Equals(_statePath[i].Name, referenceState, includeDescendants)) {
          isAnyOtherInSet = true;
        }
      }

      return isAnyOtherInSet && !isLastInSet;
    }

    /// <summary>
    /// Returns whether or not any incomplete transitions transition from inside to outside the given
    /// state set.
    /// 
    /// If includeDescendants is true, the considered state set includes all descendants of all states in
    /// the state set.
    /// </summary>
    public bool IsTransitioningOutOfStateSet(List<string> stateSet, bool includeDescendants = false) {
      if (!_isCreated) {
        return false;
      }

      Assert.AreNotEqual(0, _statePath.Count);

      //If no transitions are happening, always return false
      if (_statePath.Count == 1) {
        return false;
      }

      string last = _statePath[_statePath.Count - 1].Name;

      bool isLastInSet = false;
      bool isAnyOtherInSet = false;

      foreach (var state in stateSet) {
        if (StateUtils.Equals(last, state, includeDescendants)) {
          isLastInSet = true;
        }

        for (int i = 0; i < _statePath.Count - 1; i++) {
          if (StateUtils.Equals(_statePath[i].Name, state, includeDescendants)) {
            isAnyOtherInSet = true;
          }
        }
      }

      return isAnyOtherInSet && !isLastInSet;
    }

    /// <summary>
    /// Returns whether or not we are completely in a given state.  To be completely in, there must
    /// be no current transitions, and the CurrentState must equal the reference state.
    /// 
    /// If includeDescendants is true, consider the set referenceState and its descendants.  This
    /// method returns whether or not all current transitions transition WITHIN that set.
    /// </summary>
    public bool IsInState(string referenceState, bool includeDescendants = false) {
      if (!_isCreated) {
        return false;
      }

      Assert.AreNotEqual(0, _statePath.Count);

      bool allInSet = true;
      for (int i = 0; i < _statePath.Count; i++) {
        if (!StateUtils.Equals(_statePath[i].Name, referenceState, includeDescendants)) {
          allInSet = false;
          break;
        }
      }

      return allInSet;
    }

    /// <summary>
    /// Returns whether or not we are completely in a given state set.  To be completely in, all
    /// current transitions must transition WITHIN that set.  If there are no transitions, the CurrentState
    /// must be within the given state set.
    /// 
    /// If includeDescendants is true, the considered state set includes all descendants of all states in
    /// the state set.
    /// </summary>
    public bool IsInStateSet(List<string> states, bool includeChildren = false) {
      if (!_isCreated) {
        return false;
      }

      Assert.AreNotEqual(0, _statePath.Count);

      bool allInSet = true;
      for (int i = 0; i < _statePath.Count; i++) {
        bool isInSet = false;
        foreach (var state in states) {
          if (StateUtils.Equals(_statePath[i].Name, state, includeChildren)) {
            isInSet = true;
            break;
          }
        }

        if (!isInSet) {
          allInSet = false;
          break;
        }
      }

      return allInSet;
    }

    /// <summary>
    /// Adds a new State with the given name.  Will error if a State with that name already exists.
    /// </summary>
    public void AddState(string state) {
      ThrowIfNotCreated(nameof(AddState));

      if (_states.Any(s => s.Name == state)) {
        throw new InvalidOperationException($"Cannot add state {state} to this State Machine because it already has a state with that name.");
      }

      int highestId = 1;
      for (int i = 0; i < _states.Count; i++) {
        highestId = Mathf.Max(_states[i].Id, highestId);
      }

      _states.Add(new StateDefinition() {
        Name = state,
        Id = highestId + 1
      });
    }

    /// <summary>
    /// Adds a new State by copying the given StateDefinition. Will error if there exists any States that
    /// were created from the same StateDefinition.
    /// </summary>
    public void AddState(StateDefinition state) {
      ThrowIfNotCreated(nameof(AddState));

      if (_states.Any(s => s.Name == state.Name)) {
        throw new InvalidOperationException($"Cannot add state {state.Name} to this State Machine because it already has a state with that name.");
      }
      if (_states.Any(s => s.Id == state.Id)) {
        throw new InvalidOperationException($"Cannot add state {state.Name} with id {state.Id} to this State Machine because it already has a state with that id.");
      }

      _states.Add(state);
    }

    #endregion

    #region LAYERS

    private List<StateMachineLayer> _layers = new List<StateMachineLayer>();

    /// <summary>
    /// Returns the list of all layers in this StateMachine.  If the StateMachine
    /// is created this will always contain at least one layer, the MainLayer, which
    /// will have the name "Main".
    /// </summary>
    public IReadOnlyList<StateMachineLayer> Layers {
      get {
        ThrowIfNotCreated(nameof(Layers));
        return _layers;
      }
    }

    /// <summary>
    /// Returns the Main Layer for this StateMachine.  This layer will always exist
    /// if the StateMachine has been created, and will always have the name "Main".
    /// </summary>
    public StateMachineLayer MainLayer {
      get {
        ThrowIfNotCreated(nameof(MainLayer));
        return _layers.Single(l => l.Name == "Main");
      }
    }

    /// <summary>
    /// Gets the layer with the given name.
    /// </summary>
    public StateMachineLayer GetLayer(string layerName) {
      ThrowIfNotCreated(nameof(GetLayer));

      return _layers.FirstOrDefault(l => l.Name == layerName);
    }

    /// <summary>
    /// Gets the layer that is represented by the given LayerRef.  The LayerRef should
    /// have been configured or constructed using the same LayerRefContext provided
    /// by this StateMachine.
    /// </summary>
    public StateMachineLayer GetLayer(LayerRef layerRef) {
      ThrowIfNotCreated(nameof(GetLayer));

      return _layers.FirstOrDefault(l => l.Definition.Id == layerRef.Id);
    }

    /// <summary>
    /// Creates a new layer with the given name.  The definition of this layer will be a 
    /// copy of the main layer.
    /// 
    /// This method will error if a layer with the given name already exists.
    /// </summary>
    public StateMachineLayer CreateLayer(string layerName) {
      ThrowIfNotCreated(nameof(CreateLayer));

      //Create a copy of the definition with a new ID that does not conflict
      var definition = MainLayer.Definition;
      definition.Name = layerName;
      definition.Id = _layers.Select(l => l.Definition.Id).Max() + 1;

      return CreateLayer(layerName, definition);
    }

    /// <summary>
    /// Creates a new layer with the given name and the given definition.
    /// 
    /// This method will error if a layer with the given name already exists.
    /// </summary>
    public StateMachineLayer CreateLayer(string layerName, StateMachineLayerDefinition definition) {
      ThrowIfNotCreated(nameof(CreateLayer));

      if (_layers.Any(l => l.Name == layerName)) {
        throw new InvalidOperationException($"Cannot create layer named {layerName} because one already exists with that name.");
      }

      StateMachineLayer newLayer = new StateMachineLayer(this, definition);
      _layers.Add(newLayer);
      return newLayer;
    }

    #endregion

    #region VARIABLES

    private Dictionary<string, VariableBase> _variables = new Dictionary<string, VariableBase>();

    /// <summary>
    /// Returns the current mapping of variable names to variables.
    /// </summary>
    public IReadOnlyDictionary<string, VariableBase> Variables {
      get {
        ThrowIfNotCreated(nameof(Variables));
        return _variables;
      }
    }

    /// <summary>
    /// Gets the untyped variable with the given name.  
    /// 
    /// Will error if no variable exists with that name.
    /// </summary>
    public VariableBase GetVariable(string variableName) {
      ThrowIfNotCreated(nameof(GetVariable));

      if (!_variables.TryGetValue(variableName, out VariableBase variable)) {
        throw new KeyNotFoundException($"No variable with the name {variableName} exists in this StateMachine.");
      }

      return variable;
    }

    /// <summary>
    /// Gets the typed variable with the given name.  
    /// 
    /// Will error if no variable exists with that name, or if the type argument
    /// does not match the type of the referenced variable.
    /// </summary>
    public VariableBase<T> GetVariable<T>(string variableName) {
      ThrowIfNotCreated(nameof(GetVariable));

      VariableBase untyped = GetVariable(variableName);
      VariableBase<T> variable = untyped as VariableBase<T>;

      if (variable == null) {
        throw new InvalidOperationException($"Tried to access variable {variableName} as type {typeof(T).FullName} but it had type {untyped.VariableType.FullName}.");
      }

      return GetVariable(variableName) as VariableBase<T>;
    }

    /// <summary>
    /// Tries to get the untyped variable with the given name.
    /// Returns whether or not the variable was found.
    /// </summary>
    public bool TryGetVariable(string variableName, out VariableBase variable) {
      ThrowIfNotCreated(nameof(TryGetVariable));
      return _variables.TryGetValue(variableName, out variable);
    }

    /// <summary>
    /// Tries to get the typed variable with the given name.
    /// Returns whether or not the variable was found.
    /// </summary>
    public bool TryGetVariable<T>(string variableName, out VariableBase<T> variable) {
      ThrowIfNotCreated(nameof(TryGetVariable));

      if (!_variables.TryGetValue(variableName, out VariableBase untyped)) {
        variable = null;
        return false;
      }

      variable = untyped as VariableBase<T>;
      return variable != null;
    }

    /// <summary>
    /// Assigns the given variable to to this machine, and gives it a specific name to bind against.
    /// If an variable with the same name is already in this machine, it will be automatically removed.
    /// 
    /// Any bindings that have already been created will automatically re-bind to this new variable.
    /// </summary>
    public void SetVariable(string variableName, VariableBase variable) {
      ThrowIfNotCreated(nameof(SetVariable));

      _variables[variableName] = variable;
    }

    /// <summary>
    /// A utility method to automatically create a basic interpolatable variable of a given
    /// type, driven by the KeyframeData of the same name.  If no KeyframeData of that name
    /// exists, a new KeyframeData will be created.
    /// 
    /// This overload always puts the variable on the Main layer.
    /// 
    /// Note: that any automatically created keyframe data will be empty!
    /// </summary>
    public KeyframeData<T> CreateKeyframeVariable<T>(string variableAndKeyframeName) {
      ThrowIfNotCreated(nameof(CreateKeyframeVariable));

      return CreateKeyframeVariable<T>(variableAndKeyframeName, "Main");
    }

    /// <summary>
    /// A utility method to automatically create a basic interpolatable variable of a given
    /// type, driven by the KeyframeData of the same name.  If no KeyframeData of that name
    /// exists, a new KeyframeData will be created.
    /// 
    /// This overload allows you to specify the transition layer that the variable should use.
    /// 
    /// Note: that any automatically created keyframe data will be empty!
    /// </summary>
    public KeyframeData<T> CreateKeyframeVariable<T>(string variableAndKeyframeName, string layerName) {
      ThrowIfNotCreated(nameof(CreateKeyframeVariable));

      if (_variables.ContainsKey(variableAndKeyframeName)) {
        throw new InvalidOperationException($"Cannot create keyframe variable named {variableAndKeyframeName} because one with that name already exists.");
      }

      var keyframeData = GetOrCreateKeyframeData<T>(variableAndKeyframeName);

      var variable = new InterpolatedVariableBase<T>(variableAndKeyframeName, layerName);

      SetVariable(variableAndKeyframeName, variable);

      return keyframeData;
    }

    /// <summary>
    /// A utility method to automatically create a basic interpolatable variable of a given
    /// type, driven by the KeyframeData of the same name.  If no KeyframeData of that name
    /// exists, a new KeyframeData will be created.  This method also allows you to automatically
    /// bind against this newly created variable.
    /// 
    /// This overload always puts the variable on the Main layer.
    /// 
    /// Note: that any automatically created keyframe data will be empty!
    /// </summary>
    public KeyframeData<T> CreateAndBindKeyframeVariable<T>(string variableAndKeyframeName, Action<T> onVariableChanged) {
      ThrowIfNotCreated(nameof(CreateAndBindKeyframeVariable));

      return CreateAndBindKeyframeVariable<T>(variableAndKeyframeName, "Main", onVariableChanged);
    }

    /// <summary>
    /// A utility method to automatically create a basic interpolatable variable of a given
    /// type, driven by the KeyframeData of the same name.  If no KeyframeData of that name
    /// exists, a new KeyframeData will be created.  This method also allows you to automatically
    /// bind against this newly created variable.
    /// 
    /// This overload allows you to specify the transition layer that the variable should use.
    /// 
    /// Note: that any automatically created keyframe data will be empty!
    /// </summary>
    public KeyframeData<T> CreateAndBindKeyframeVariable<T>(string variableAndKeyframeName, string layerName, Action<T> onVariableChanged) {
      ThrowIfNotCreated(nameof(CreateAndBindKeyframeVariable));

      var keyframeData = CreateKeyframeVariable<T>(variableAndKeyframeName, layerName);

      Bind(variableAndKeyframeName, onVariableChanged);

      return keyframeData;
    }

    #endregion

    #region KEYFRAME DATA

    private Dictionary<string, KeyframeData> _keyframeData = new Dictionary<string, KeyframeData>();

    /// <summary>
    /// This property gives you direct access to all keyframe data in the machine.  The dictionary
    /// is untyped, and so if you need typed KeyframeData you should use the generic overload of
    /// GetKeyframeData
    /// </summary>
    public IReadOnlyDictionary<string, KeyframeData> AllKeyframeData {
      get {
        ThrowIfNotCreated(nameof(AllKeyframeData));
        return _keyframeData;
      }
    }

    /// <summary>
    /// Gets the untyped KeyframeData of the given name.  This method will error if no keyframe
    /// data with the given name is found.
    /// </summary>
    public KeyframeData GetKeyframeData(string keyframeName) {
      ThrowIfNotCreated(nameof(GetKeyframeData));

      if (!_keyframeData.TryGetValue(keyframeName, out KeyframeData data)) {
        throw new KeyNotFoundException($"No keyframe data with the name {keyframeName} exists on this machine.");
      }

      return data;
    }

    /// <summary>
    /// Gets the typed KeyframeData of the given name.  This method will error if no keyframe
    /// data with the given name is found.
    /// </summary>
    public KeyframeData<T> GetKeyframeData<T>(string keyframeName) {
      ThrowIfNotCreated(nameof(GetKeyframeData));

      if (!_keyframeData.TryGetValue(keyframeName, out KeyframeData untyped)) {
        throw new KeyNotFoundException($"No keyframe data with the name {keyframeName} exists on this machine.");
      }

      if (!(untyped is KeyframeData<T> data)) {
        throw new InvalidOperationException($"Tried to access keyframe data of type {typeof(T).FullName} but it was of type {untyped.Type.FullName} instead.");
      }

      return data;
    }

    /// <summary>
    /// Tries to get the untyped KeyframeData of the given name.  This method will return false
    /// if no KeyframeData with the given name is found, true otherwise.
    /// </summary>
    public bool TryGetKeyframeData(string keyframeName, out KeyframeData data) {
      ThrowIfNotCreated(nameof(TryGetKeyframeData));

      return _keyframeData.TryGetValue(keyframeName, out data);
    }

    /// <summary>
    /// Tries to get the type KeyframeData of the given name.  This method will return false
    /// if no KeyframeData with the given name is found or it is of the incorrect type, true
    /// otherwise.
    /// </summary>
    public bool TryGetKeyframeData<T>(string keyframeName, out KeyframeData<T> data) {
      ThrowIfNotCreated(nameof(TryGetKeyframeData));

      if (!_keyframeData.TryGetValue(keyframeName, out KeyframeData untyped)) {
        data = null;
        return false;
      }

      data = untyped as KeyframeData<T>;
      return data != null;
    }

    /// <summary>
    /// Gets the typed KeyframeData of the given name.  If no KeyframeData with that name exists
    /// this method will automatically create one.  If a KeyframeData with the same name does exist
    /// but is of a different type, this method will error.
    /// </summary>
    public KeyframeData<T> GetOrCreateKeyframeData<T>(string keyframeName) {
      ThrowIfNotCreated(nameof(GetOrCreateKeyframeData));

      if (!_keyframeData.TryGetValue(keyframeName, out KeyframeData untyped)) {
        untyped = new KeyframeData<T>(this, keyframeName);
        _keyframeData[keyframeName] = untyped;
      }

      if (!(untyped is KeyframeData<T> data)) {
        throw new InvalidOperationException($"Unable to get KeyframeData with name {keyframeName} and type {typeof(T).FullName} because one with the same name but type {untyped.Type.FullName} already exists.");
      }

      return data;
    }

    /// <summary>
    /// Sets a keyframe value of a given keyframe and state.  If there is no KeyframeData
    /// with the given name, one will automatically be created.
    /// </summary>
    public void SetKeyframe<T>(string keyframeName, string stateName, T data) {
      ThrowIfNotCreated(nameof(SetKeyframe));

      GetOrCreateKeyframeData<T>(keyframeName).SetKeyframe(stateName, data);
    }

    /// <summary>
    /// Gets a keyframe value of a given keyframe and state.  Will error if there is
    /// no KeyframeData of that name or type, or if there is no keyframe value in that 
    /// state.
    /// </summary>
    public T GetKeyframe<T>(string keyframeName, string stateName) {
      ThrowIfNotCreated(nameof(GetKeyframe));

      return GetKeyframeData<T>(keyframeName).GetKeyframe(stateName);
    }

    /// <summary>
    /// Gets a keyframe value of a given keyframe and state.  Will return the default
    /// value if there is no KeyframeData of that name or type, or if there is no keyframe
    /// value in that state.
    /// </summary>
    public T GetKeyframeOrDefault<T>(string keyframeName, string stateName) {
      if (TryGetKeyframe(keyframeName, stateName, out T data)) {
        return data;
      } else {
        return default;
      }
    }

    /// <summary>
    /// Tries to get a keyframe value of a given keyframe and state.  Will return false
    /// if there is no KeyframeData of that name or type, or if there is no keyframe
    /// value in that state.
    /// </summary>
    public bool TryGetKeyframe<T>(string keyframeName, string stateName, out T t) {
      if (!TryGetKeyframeData(keyframeName, out KeyframeData<T> data)) {
        t = default;
        return false;
      }

      return data.TryGetKeyframe(stateName, out t);
    }

    #endregion

    #region TRANSITIONS

    //Init to null to save an allocation in case queue is never used
    //TODO: switch to using inline lists
    private Queue<string> _transitionQueue = null;

    /// <summary>
    /// Returns whether or not this State Machine is currently performing any
    /// timed transitions.
    /// </summary>
    public bool IsCurrentlyTransitioning {
      get {
        ThrowIfNotCreated(nameof(IsCurrentlyTransitioning));
        return _statePath.Count > 1;
      }
    }

    /// <summary>
    /// Triggers a transition into the given destination state.  If the destination state
    /// of the machine is already the given destination state, this method does nothing.
    /// 
    /// If a transition is already underway, this method still starts a transition immediately.
    /// The new transition will play overlayed on all existing transitions, and will still
    /// complete in the same amount of time.
    /// </summary>
    public void TransitionToState(string destinationState) {
      ThrowIfNotCreated(nameof(TransitionToState));

      //If the destination is already at the end of our path, nothing to be done
      if (_statePath.Last().Name == destinationState) {
        return;
      }

      if (!StateUtils.TryResolveState(_states, DestinationState, ref destinationState, out StateRef destinationStateRef)) {
        return;
      }

      ClearQueuedTransitions();

      EnqueueStatePath(destinationState, out int destinationCount);

      foreach (var layer in _layers) {
        string fromState;
        int fromStateAge;
        if (layer.CurrentTransitions.Count > 0) {
          fromState = layer.CurrentTransitions.Last().ToState;
          fromStateAge = layer.CurrentTransitions.Last().ToStateAge;
        } else {
          fromState = layer.CurrentStateWithCount.Name;
          fromStateAge = layer.CurrentStateWithCount.Age;
        }

        if (TryFindStateRef(fromState, out StateRef fromStateRef)) {
          var settings = layer.Definition.GetInterpolationSettingsForTransition(fromStateRef, destinationStateRef);

          layer.AddTransition(new Transition(fromState, destinationState, fromStateAge, destinationCount, settings));
        }
      }

      //call tick right away, ensures instant transitions are completed before
      //call to TransitionToState returns
      Tick();

      //We check StatePath because if our call to Tick() caused instant transitions to
      //finish there is no need to start ticking
      if (_statePath.Count != 1 && !_isTicking) {
        StateMachineDriverSingleton.OnMachineUpdate += _tickDelegate;
        _isTicking = true;
      }
    }

    /// <summary>
    /// Forces the machine to enter the given state right away.  This method will
    /// immediately trigger the completion of all existing transitions.
    /// 
    /// NOTE:  If the current Destination state is the target state, but there are
    /// currently transitions underway, this method will immediately complete all
    /// transitions.
    /// </summary>
    public void TransitionToStateInstantly(string destinationState) {
      ThrowIfNotCreated(nameof(TransitionToStateInstantly));

      if (!StateUtils.TryResolveState(_states, DestinationState, ref destinationState, out StateRef destinationStateRef)) {
        return;
      }

      ClearQueuedTransitions();

      //Make sure the state path has the target state as the destination state
      if (_statePath.Last().Name != destinationState) {
        EnqueueStatePath(destinationState, out _);
      }

      //Update all layers to have no transitions and be at the target state
      foreach (var layer in _layers) {
        layer.CurrentStateWithCount = _statePath.Last();
        layer.ClearTransitions();
      }

      UpdateStatePathFromLayers();

      UpdateMachineAndDispatchEvents();

      if (_isTicking) {
        StateMachineDriverSingleton.OnMachineUpdate -= _tickDelegate;
        _isTicking = false;
      }
    }

    /// <summary>
    /// Triggers a transition to the parent state of the current Destination state
    /// of this machine.  If the current Destination state has no parent, this method
    /// does nothing.
    /// </summary>
    public void TransitionToParent() {
      string parentState = StateUtils.GetParentState(DestinationState);

      //Silent failure if there is no parent state
      if (string.IsNullOrEmpty(parentState)) {
        return;
      }

      TransitionToState(parentState);
    }

    /// <summary>
    /// Triggers an instant transition to the parent state of the current Destination
    /// state of this machine.  If the current Destination state has no parent, this method
    /// does nothing.
    /// </summary>
    public void TransitionToParentInstantly() {
      string parentState = StateUtils.GetParentState(DestinationState);

      //Silent failure if there is no parent state
      if (string.IsNullOrEmpty(parentState)) {
        return;
      }

      TransitionToStateInstantly(parentState);
    }

    /// <summary>
    /// Triggers a transition to the root state of the current Destination state
    /// of this machine.  If the current Destination state is a root state, this method
    /// does nothing.
    /// </summary>
    public void TransitionToRoot() {
      string rootState = StateUtils.GetRootState(DestinationState);
      TransitionToState(rootState);
    }

    /// <summary>
    /// Triggers an instant transition to the root state of the current Destination
    /// state of this machine. 
    /// </summary>
    public void TransitionToRootInstantly() {
      string rootState = StateUtils.GetRootState(DestinationState);
      TransitionToStateInstantly(rootState);
    }

    /// <summary>
    /// Triggers a transition to the next sibling of the current Destination state.
    /// The sibling is defined by the return value of GetNextSiblingState.
    /// </summary>
    public bool TransitionToNextSibling(bool cycleAtLastSibling = false) {
      if (GetSiblingState(searchDir: 1, cycleAtLastSibling) is string sibling) {
        TransitionToState(sibling);
        return true;
      } else {
        return false;
      }
    }

    /// <summary>
    /// Triggers an instant transition to the next sibling of the current Destination state.
    /// The sibling is defined by the return value of GetNextSiblingState.
    /// </summary>
    public bool TransitionToNextSiblingInstantly(bool cycleAtLastSibling = false) {
      if (GetSiblingState(searchDir: 1, cycleAtLastSibling) is string sibling) {
        TransitionToStateInstantly(sibling);
        return true;
      } else {
        return false;
      }
    }

    /// <summary>
    /// Triggers a transition to the previous sibling of the current Destination state.
    /// The sibling is defined by the return value of GetPreviousSiblingState.
    /// </summary>
    public bool TransitionToPreviousSibling(bool cycleAtLastSibling = false) {
      if (GetSiblingState(searchDir: -1, cycleAtLastSibling) is string sibling) {
        TransitionToState(sibling);
        return true;
      } else {
        return false;
      }
    }

    /// <summary>
    /// Triggers an instant transition to the previous sibling of the current Destination state.
    /// The sibling is defined by the return value of GetPreviousSiblingState.
    /// </summary>
    public bool TransitionToPreviousSiblingInstantly(bool cycleAtLastSibling = false) {
      if (GetSiblingState(searchDir: -1, cycleAtLastSibling) is string sibling) {
        TransitionToStateInstantly(sibling);
        return true;
      } else {
        return false;
      }
    }

    public void TransitionToNewRoot(string newRoot) {
      TransitionToState(StateUtils.SwitchRoot(DestinationState, newRoot));
    }

    public void TransitionToNewRootInstantly(string newRoot) {
      TransitionToStateInstantly(StateUtils.SwitchRoot(DestinationState, newRoot));
    }

    /// <summary>
    /// Clears any queued transitions.  Any in-progress transitions that were triggered
    /// by queuing will not be canceled.
    /// </summary>
    public void ClearQueuedTransitions() {
      ThrowIfNotCreated(nameof(ClearQueuedTransitions));

      if (_transitionQueue != null) {
        _transitionQueue.Clear();
      }
    }

    /// <summary>
    /// Queues a transition to occur after any currently executing transitions
    /// have finished.  If the State Machine is not currently transitioning, this
    /// will behave as if TransitionToState was called instead.
    /// 
    /// Any call to any direct transition method like TransitionToState will clear
    /// the transition queue.
    /// </summary>
    public void QueueTransitionToState(string destinationState) {
      ThrowIfNotCreated(nameof(QueueTransitionToState));

      if (!IsCurrentlyTransitioning) {
        TransitionToState(destinationState);
        return;
      }

      if (_transitionQueue == null) {
        _transitionQueue = new Queue<string>();
      }

      _transitionQueue.Enqueue(destinationState);
    }

    public void TransitionToStateByHierarchy(string destinationState) {
      ThrowIfNotCreated(nameof(TransitionToStateByHierarchy));

      string commonAncestor = StateUtils.GetCommonAncestorState(destinationState, CurrentState);

      List<string> upHierarchyPath = new List<string>();
      List<string> downHierarchyPath = new List<string>();

      string state = CurrentState;
      while (true) {
        state = StateUtils.GetParentState(state);

        upHierarchyPath.Add(state);

        if (state == commonAncestor) {
          break;
        }
      }

      state = destinationState;
      while (true) {
        downHierarchyPath.Add(state);

        state = StateUtils.GetParentState(state);

        if (state == commonAncestor) {
          break;
        }
      }

      downHierarchyPath.Reverse();
      List<string> fullPath = upHierarchyPath.Concat(downHierarchyPath).ToList();

      if (fullPath.Count == 0) {
        return;
      }

      if (States.Any(s => s.Name == fullPath[0])) {
        TransitionToState(fullPath[0]);
      }
      for (int i = 1; i < fullPath.Count; i++) {
        state = fullPath[i];
        if (States.Any(s => s.Name == state)) {
          QueueTransitionToState(state);
        }
      }
    }

    /// <summary>
    /// Returns the next sibling state relative to this StateMachines current Destination state.
    /// The next sibling is defined to be the next state in the States list that has the same
    /// parent as the current Destination state.
    /// 
    /// If there is no such sibling, the return value is dependent on the cycleAtLastSibling value:
    ///   false:  Returns null
    ///   true:   Returns the FIRST state in the States list that has the same parent, UNLESS that
    ///           state is the same as the current Destination state.
    /// </summary>
    public string GetNextSiblingState(bool cycleAtLastSibling = false) {
      return GetSiblingState(1, cycleAtLastSibling);
    }

    /// <summary>
    /// Returns the previous sibling state relative to this StateMachines current Destination state.
    /// The previous sibling is defined to be the previous state in the States list that has the same
    /// parent as the current Destination state.
    /// 
    /// If there is no such sibling, the return value is dependent on the cycleAtLastSibling value:
    ///   false:  Returns null
    ///   true:   Returns the LAST state in the States list that has the same parent, UNLESS that
    ///           state is the same as the current Destination state.
    /// </summary>
    public string GetPreviousSiblingState(bool cycleAtLastSibling = false) {
      return GetSiblingState(-1, cycleAtLastSibling);
    }

    private string GetSiblingState(int searchDir, bool cycleAtLastSibling) {
      string parentState = StateUtils.GetParentState(DestinationState);
      int depth = StateUtils.GetHierarchyDepth(DestinationState);

      int index = -1;
      for (int i = 0; i < _states.Count; i++) {
        if (_states[i].Name == DestinationState) {
          index = i;
          break;
        }
      }
      if (index == -1) {
        throw new InvalidOperationException();
      }

      //Sanity check so to not lock up the editor
      int triesLeft = 1000;

      int searchIndex = index;
      while (true) {
        if (triesLeft-- < 0) {
          throw new InvalidOperationException();
        }

        searchIndex += searchDir;

        if (searchIndex >= _states.Count || searchIndex < 0) {
          if (!cycleAtLastSibling) {
            return null;
          } else {
            searchIndex -= searchDir;
            searchIndex = (_states.Count - 1) - searchIndex;
          }
        }

        if (searchIndex == index) {
          return null;
        }

        string state = _states[searchIndex].Name;
        if (StateUtils.IsEqualOrDescendantOf(state, parentState) &&
            StateUtils.GetHierarchyDepth(state) == depth) {
          return state;
        }
      }
    }

    private void EnqueueStatePath(string state, out int newStateAge) {
      newStateAge = _statePath[_statePath.Count - 1].Age + 1;

      _statePath.Add(new StateWithAge() {
        Name = state,
        Age = newStateAge
      });

      if (_statePath.Count > 2) {
        _eventQueue.Enqueue(new StateChangeEventArgs() {
          Machine = this,
          State = _statePath[_statePath.Count - 2].Name,
          Type = EventType.FinishTransitionIn
        });
      }

      _eventQueue.Enqueue(new StateChangeEventArgs() {
        Machine = this,
        State = _statePath[_statePath.Count - 2].Name,
        Type = EventType.BeginTransitionOut
      });

      _eventQueue.Enqueue(new StateChangeEventArgs() {
        Machine = this,
        State = state,
        Type = EventType.BeginTransitionIn
      });
    }

    private void UpdateStatePathFromLayers() {
      while (true) {
        if (_statePath.Count <= 1) {
          return;
        }

        var state = _statePath[0];

        bool isLastInLayers = false;
        foreach (var layer in _layers) {
          if (layer.CurrentTransitions.Count != 0 && layer.CurrentTransitions[0].FromStateAge == state.Age) {
            isLastInLayers = true;
            break;
          } else if (layer.CurrentStateWithCount.Age == state.Age) {
            isLastInLayers = true;
            break;
          }
        }

        //If the state is last, we keep in the path
        if (isLastInLayers) {
          break;
        }

        _statePath.RemoveAt(0);

        _eventQueue.Enqueue(new StateChangeEventArgs() {
          Machine = this,
          State = state.Name,
          Type = EventType.FinishTransitionOut
        });

        if (_statePath.Count == 1) {
          _eventQueue.Enqueue(new StateChangeEventArgs() {
            Machine = this,
            State = _statePath[0].Name,
            Type = EventType.FinishTransitionIn
          });
        }
      }
    }

    #endregion

    #region COMPONENTS

    private List<IStateMachineComponent> _components = null;

    /// <summary>
    /// Returns the list of components that are current attached to this StateMachine.
    /// </summary>
    public IReadOnlyList<IStateMachineComponent> Components {
      get {
        ThrowIfNotCreated(nameof(Components));
        return _components;
      }
    }

    /// <summary>
    /// Adds the given component to this StateMachine.  Components get a callback when they
    /// are added to the machine, and when they are removed.  Components are automatically
    /// removed when the StateMachine is destroyed.
    /// 
    /// Will error if the StateMachine already has this component attached to it.
    /// </summary>
    public void AddComponent(IStateMachineComponent component) {
      ThrowIfNotCreated(nameof(AddComponent));

      if (component == null) {
        throw new ArgumentNullException(nameof(component), "Cannot add a null component to a State Machine.");
      }

      if (_components == null) {
        _components = new List<IStateMachineComponent>();
      }

      if (_components.Contains(component)) {
        throw new InvalidOperationException($"Cannot add component {component} to State Machine because it has already been added.");
      }

      component.OnAttachedToMachine(this);
      _components.Add(component);
    }

    /// <summary>
    /// Removes the given component from this StateMachine.  Will error if the component 
    /// is not attached to the StateMachine.
    /// </summary>
    public void RemoveComponent(IStateMachineComponent component) {
      ThrowIfNotCreated(nameof(RemoveComponent));

      if (component == null) {
        throw new ArgumentNullException(nameof(component), "Cannot remove a null component from a State Machine.");
      }

      if (_components == null || !_components.Contains(component)) {
        throw new InvalidOperationException($"Cannot remove component {component} from State Machine because it has not yet been added.");
      }

      component.OnRemovedFromMachine(this);
      _components.Remove(component);
    }

    #endregion

    #region UPDATE

    private bool _isTicking = false;

    private bool _isCreated = false;

    /// <summary>
    /// Returns whether or not this StateMachine is currently created.  Most method
    /// and properties will error until the StateMachine is created by calling one
    /// of the Create method overloads.  Once Destroy is called, the StateMachine is
    /// no longer Created, and will need to be Created again.
    /// </summary>
    public bool IsCreated => _isCreated;

    /// <summary>
    /// Requests that the StateMachine performs a single update at the end of the current
    /// game state.  This will do nothing if the StateMachine is current updating for any
    /// other reason, such as if there are any Transitions occurring, or if it is a machine
    /// that updates every frame.
    /// 
    /// Multiple calls to QueueSingleUpdate on the single frame will only result in the
    /// StateMachine updating once for that frame.
    /// </summary>
    public void QueueSingleUpdate() {
      ThrowIfNotCreated(nameof(QueueSingleUpdate));

      //If we are already ticking then we are fine
      if (_isTicking) {
        return;
      }

      //Tick will automatically unsubscribe on next tick if there are no transitions
      //in progress
      StateMachineDriverSingleton.OnMachineUpdate += _tickDelegate;
      _isTicking = true;
    }

    #endregion

    #region HELPERS

    private void ThrowIfNotCreated(string memberName) {
      if (!_isCreated) {
        throw new InvalidOperationException($"Cannot use {memberName} until the State Machine has been created.");
      }
    }

    private class StateContext : IStateRefContext {

      public StateMachine Machine;

      public int StateCount {
        get {
          if (Machine.IsCreated) {
            return Machine.States.Count;
          } else if (Machine._definition != null) {
            return Machine._definition.States.Count;
          } else {
            return 0;
          }
        }
      }

      public int GetStateId(int index) {
        if (Machine.IsCreated) {
          return Machine.States[index].Id;
        } else if (Machine._definition != null) {
          return Machine._definition.States[index].Id;
        } else {
          return -1;
        }
      }

      public string GetStateName(int index) {
        if (Machine.IsCreated) {
          return Machine.States[index].Name;
        } else if (Machine._definition != null) {
          return Machine._definition.States[index].Name;
        } else {
          return null;
        }
      }
    }

    private class LayerContext : ILayerRefContext {

      public StateMachine Machine;

      public int LayerCount {
        get {
          if (Machine.IsCreated) {
            return Machine._layers.Count;
          } else if (Machine._definition != null) {
            return Machine._definition.Layers.Count;
          } else {
            return 0;
          }
        }
      }

      public int GetLayerId(int index) {
        if (Machine.IsCreated) {
          return Machine.Layers[index].Definition.Id;
        } else if (Machine._definition != null) {
          return Machine._definition.Layers[index].Id;
        } else {
          return -1;
        }
      }

      public string GetLayerName(int index) {
        if (Machine.IsCreated) {
          return Machine.Layers[index].Definition.Name;
        } else if (Machine._definition != null) {
          return Machine._definition.Layers[index].Name;
        } else {
          return null;
        }
      }
    }

    #endregion
  }
}
