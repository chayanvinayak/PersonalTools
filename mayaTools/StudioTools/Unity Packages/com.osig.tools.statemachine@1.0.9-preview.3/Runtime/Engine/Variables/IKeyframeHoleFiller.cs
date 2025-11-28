// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

namespace OSIG.Tools.StateMachines {

  public interface IKeyframeHoleFiller<T> {
    T Get(KeyframeData<T> data, string state);
    void SetMostRecent(T t);
  }

  public struct PreviousValueHoleFiller<T> : IKeyframeHoleFiller<T> {

    private T _prevValue;

    public T Get(KeyframeData<T> data, string state) {
      if (data.TryGetKeyframe(state, out T d)) {
        return d;
      } else {
        return _prevValue;
      }
    }

    public void SetMostRecent(T t) {
      _prevValue = t;
    }
  }

  public struct DefaultValueHoleFiller<T> : IKeyframeHoleFiller<T> {

    public T DefaultValue;

    public T Get(KeyframeData<T> data, string state) {
      if (data.TryGetKeyframe(state, out T t)) {
        return t;
      } else {
        return DefaultValue;
      }
    }

    public void SetMostRecent(T t) { }
  }
}
