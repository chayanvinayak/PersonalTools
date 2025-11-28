// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System;

namespace OSIG.Tools.StateMachines {

  /// <summary>
  /// A variable is something that can be attached to a StateMachine, that produces
  /// a value every time the StateMachine gets updated.  This is the untyped interface,
  /// when implementing a new variable, you will need to implement the VariableBase
  /// interface with the generic argument.
  /// </summary>
  public abstract class VariableBase {

    public abstract Type VariableType { get; }

    internal abstract void UpdateVariable(StateMachine machine);
    internal abstract void ApplyToBinding(object binding);
  }

  /// <summary>
  /// A variable is something that can be attached to a StateMachine, that produces
  /// a value every time the StateMachine gets updated.
  /// 
  /// Variables can be bound against using the Bind methods of the StateMachine, and
  /// provide useful ways to extract data from the StateMachine.  Variables can produce
  /// all kinds of data, but the most common forms of Variables usually interpolate
  /// KeyframeData using the current States and Transitions of the given StateMachine.
  /// 
  /// This kind of behavior is so common that if your Variable needs fall into this category
  /// that you can inherit your new Variable class from InterpolatedVariableBase, which is a
  /// built-in collection of Generic classes that allow you to customize how that interpolation
  /// happens.
  /// </summary>
  public abstract class VariableBase<T> : VariableBase {

    public override Type VariableType => typeof(T);

    private T _cachedValue;

    internal override void ApplyToBinding(object binder) {
      Action<T> typedBinder = binder as Action<T>;
      typedBinder.Invoke(_cachedValue);
    }

    internal override void UpdateVariable(StateMachine machine) {
      _cachedValue = OnMachineUpdated(machine);
    }

    protected abstract T OnMachineUpdated(StateMachine machine);
  }
}
