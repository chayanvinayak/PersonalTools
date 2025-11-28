// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System;
using System.Collections.Generic;

namespace OSIG.Tools.StateMachines {

  public interface IStateRefContext {
    int StateCount { get; }
    string GetStateName(int index);
    int GetStateId(int index);
  }

  public static class StateRefContextExtensions {

    /// <summary>
    /// Utility method that passes the result of IStateRefContext.GetStateName into
    /// StateUtils.GetFlatDisplayString
    /// </summary>
    public static string GetFlatStateName(this IStateRefContext ctx, int index) {
      return StateUtils.GetFlatDisplayString(ctx.GetStateName(index));
    }
  }

  [Serializable]
  public struct StateRef {

    private static Stack<IStateRefContext> _contextStack = new Stack<IStateRefContext>();

    public static IStateRefContext Context {
      get {
        if (_contextStack.Count == 0) {
          return null;
        } else {
          return _contextStack.Peek();
        }
      }
    }

    public static void PushContext(IStateRefContext context) {
      _contextStack.Push(context);
    }

    public static void PopContext() {
      _contextStack.Pop();
    }

    public int Id;

    internal StateRef(int id) {
      Id = id;
    }

    public StateRef(StateDefinition definition) {
      Id = definition.Id;
    }

    public static implicit operator StateRef(StateDefinition definition) {
      return new StateRef(definition.Id);
    }
  }
}
