// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System;
using System.Collections.Generic;

namespace OSIG.Tools.StateMachines {

  public interface ILayerRefContext {
    int LayerCount { get; }
    string GetLayerName(int index);
    int GetLayerId(int index);
  }

  [Serializable]
  public struct LayerRef {

    private static Stack<ILayerRefContext> _contextStack = new Stack<ILayerRefContext>();

    public static ILayerRefContext Context {
      get {
        if (_contextStack.Count == 0) {
          return null;
        } else {
          return _contextStack.Peek();
        }
      }
    }

    public static void PushContext(ILayerRefContext context) {
      _contextStack.Push(context);
    }

    public static void PopContext() {
      _contextStack.Pop();
    }

    public int Id;

    public LayerRef(int id) {
      Id = id;
    }
  }
}
