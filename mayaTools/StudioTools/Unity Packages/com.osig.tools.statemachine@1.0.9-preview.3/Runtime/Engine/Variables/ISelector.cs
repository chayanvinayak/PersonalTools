// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

namespace OSIG.Tools.StateMachines {

  public interface ISelector<K, V> {
    V Select(K k);
  }

  public struct IdentitySelector<T> : ISelector<T, T> {

    public T Select(T k) {
      return k;
    }
  }
}
