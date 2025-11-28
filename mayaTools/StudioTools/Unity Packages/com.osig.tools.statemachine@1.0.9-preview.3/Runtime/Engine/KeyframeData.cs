// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System;
using System.Collections.Generic;

namespace OSIG.Tools.StateMachines {

  /// <summary>
  /// Represents untyped KeyframeData.  If you would like the typed KeyframeData
  /// use the generic overload of GetKeyframeData on your StateMachine reference.
  /// </summary>
  public abstract class KeyframeData {

    /// <summary>
    /// Represents the Type of data stored in this KeyframeData structure.
    /// </summary>
    public abstract Type Type { get; }

    /// <summary>
    /// Represents the identifying name of this KeyframeData.
    /// </summary>
    public abstract string Name { get; }

    /// <summary>
    /// An untyped TryGet method that tries to access the keyframe tied to
    /// the given state.  Will return true if the keyframe was found, false
    /// otherwise.
    /// </summary>
    public abstract bool TryGetKeyframe(string state, out object data);

    /// <summary>
    /// An untyped Set method.  Used to assign untyped keyframe data to the given
    /// KeyframeData structure.  Will error if the data is of the wrong type.
    /// </summary>
    public abstract void SetKeyframe(string state, object data);
  }

  /// <summary>
  /// KeyframeData represents a collection of Keyframe values, where each value is tied to a single State in
  /// a StateMachine.  A State can only have a single Keyframe per KeyframeData structure, but not every State
  /// needs to have a Keyframe at all.
  /// 
  /// A Keyframe can either be a constant value, or a Getter delegate that returns a value.  When values are
  /// pulled from the KeyframeData, the value returned is either a constant value, or the Getter is invoked
  /// to procude the value.
  /// 
  /// Keyframes are usually used by Variables to produce values that are interpolated accross different states.
  /// </summary>
  public class KeyframeData<T> : KeyframeData {

    private StateMachine _machine;
    private string _name;
    private Dictionary<string, KeyframeUnion> _keyframes = new Dictionary<string, KeyframeUnion>();

    public override Type Type => typeof(T);
    public override string Name => _name;

    internal KeyframeData(StateMachine machine, string name) {
      _machine = machine;
      _name = name;
    }

    /// <summary>
    /// Returns whether or not there is a Keyframe for the given State.
    /// </summary>
    public bool ContainsKeyframe(string state) {
      return _keyframes.ContainsKey(state);
    }

    /// <summary>
    /// Gets the typed Keyframe for the given State.  Will error if there is no Keyframe located
    /// at that State.  Can use TryGetKeyframe if you want a version that allows checking for existance.
    /// </summary>
    public T GetKeyframe(string state) {
      if (!_keyframes.TryGetValue(state, out KeyframeUnion t)) {
        throw new KeyNotFoundException($"There is no keyframe value for state {state}.");
      }

      return t.Value;
    }

    /// <summary>
    /// Tries to get the untyped Keyframe value at the given State.  Will return true if the Keyframe
    /// could be found, false otherwise.
    /// </summary>
    public override bool TryGetKeyframe(string state, out object data) {
      if (TryGetKeyframe(state, out T tData)) {
        data = tData;
        return true;
      } else {
        data = null;
        return false;
      }
    }

    /// <summary>
    /// Tries to get the type Keyframe value at the given State.  Will return true if the Keyframe
    /// could be found, false otherwise.
    /// </summary>
    public bool TryGetKeyframe(string state, out T data) {
      if (_keyframes.TryGetValue(state, out KeyframeUnion union)) {
        data = union.Value;
        return true;
      } else {
        data = default;
        return false;
      }
    }

    /// <summary>
    /// Sets the Keyframe value at the given State, given an untyped Keyframe value.  Will overwrite
    /// an existing keyframe if one already exists at that state.
    /// 
    /// Will error if the given Keyframe value is not a valid Keyframe value.  Valid keyframe values
    /// are either constants (are T) or Getters (delegates that return T).
    /// </summary>
    public override void SetKeyframe(string state, object data) {
      if (data is T constant) {
        _keyframes[state] = KeyframeUnion.Constant(constant);
      } else if (data is Func<T> dynamic) {
        _keyframes[state] = KeyframeUnion.Dynamic(dynamic);
      } else {
        throw new ArgumentException($"The untyped keyframe {data} was not of type {typeof(T).FullName} nor of type Func<{typeof(T).FullName}> and so cannot be used as a keyframe of this KeyframeData<{typeof(T).FullName}>");
      }

      _machine.QueueSingleUpdate();
    }

    /// <summary>
    /// Sets the Keyframe at the given State to a given Constant value.  Will overwrite an existing
    /// keyframe if one already exists at that State.
    /// </summary>
    public void SetKeyframe(string state, T data) {
      _machine.QueueSingleUpdate();

      _keyframes[state] = KeyframeUnion.Constant(data);
    }

    /// <summary>
    /// Sets the Keyframe at the given State to a given Getter value.  Will overwrite an existing
    /// keyframe if one already exists at that state.
    /// </summary>
    public void SetKeyframe(string state, Func<T> data) {
      _machine.QueueSingleUpdate();

      _keyframes[state] = KeyframeUnion.Dynamic(data);
    }

    /// <summary>
    /// A getter/setter for Keyframes given the state.  Equivilent to using the SetKeyframe or
    /// GetKeyframe methods.
    /// </summary>
    public T this[string state] {
      get {
        return _keyframes[state].Value;
      }
      set {
        _machine.QueueSingleUpdate();

        _keyframes[state] = KeyframeUnion.Constant(value);
      }
    }

    private struct KeyframeUnion {

      private T _constant;
      private Func<T> _dynamic;

      public KeyframeUnion(T constant) {
        _constant = constant;
        _dynamic = null;
      }

      public KeyframeUnion(Func<T> dynamic) {
        _constant = default;
        _dynamic = dynamic;
      }

      public static KeyframeUnion Constant(T t) => new KeyframeUnion(t);
      public static KeyframeUnion Dynamic(Func<T> t) => new KeyframeUnion(t);

      public T Value {
        get {
          if (_dynamic != null) {
            return _dynamic();
          } else {
            return _constant;
          }
        }
      }
    }
  }
}
