// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

namespace OSIG.Tools.StateMachines {
  using Interpolators;

  /// <summary>
  /// The InterpolatedVariableBase class can be used to create a new type of StateMachine
  /// variable that interpolates keyframe data.  This instance has the most generic arguments
  /// for maximum customization, but you can use another verion with fewer generic arguments
  /// which use useful defaults.
  /// 
  /// KeyFrameT is the type of the keyframe data stored inside the StateMachine
  /// VariableT is the type of the value output by the variable
  /// InterpolatorT is the type of the interpolator used to interpolate between different variable values
  /// HoleFillerT is the type of an object used to produce values when there is missing keyframe data for a specific state
  /// SelectorT is the type of a selector that converts keyframe data into variable data
  /// </summary>
  public class InterpolatedVariableBase<KeyFrameT, VariableT, InterpolatorT, HoleFillerT, SelectorT> : VariableBase<VariableT>
    where InterpolatorT : IInterpolator<VariableT>
    where HoleFillerT : IKeyframeHoleFiller<KeyFrameT>
    where SelectorT : ISelector<KeyFrameT, VariableT> {

    public string KeyframeName { get; private set; }
    public string LayerName { get; private set; }

    public SelectorT Selector;
    public InterpolatorT Interpolator;
    public HoleFillerT HoleFiller;

    public InterpolatedVariableBase(string keyframeName,
                                    string layerName,
                                    InterpolatorT interpolator = default,
                                    SelectorT selector = default,
                                    HoleFillerT holeFiller = default) {
      KeyframeName = keyframeName;
      LayerName = layerName;
      Interpolator = interpolator;
      Selector = selector;
      HoleFiller = holeFiller;
    }

    protected override VariableT OnMachineUpdated(StateMachine machine) {
      var layer = machine.GetLayer(LayerName);
      var data = machine.GetKeyframeData<KeyFrameT>(KeyframeName);

      VariableT value = Selector.Select(HoleFiller.Get(data, layer.CurrentState));
      KeyFrameT mostRecent = default;

      foreach (var transition in layer.CurrentTransitions) {
        mostRecent = HoleFiller.Get(data, transition.ToState);
        VariableT targetValue = Selector.Select(mostRecent);
        value = Interpolator.Lerp(value, targetValue, transition.Progress);
      }

      HoleFiller.SetMostRecent(mostRecent);

      return value;
    }
  }

  /// <summary>
  /// A more-constrained version of the base InterpolatedVariableBase class.
  /// 
  /// This version uses a PreviousValue hole filling routine.
  /// </summary>
  public class InterpolatedVariableBase<K, V, I, S> : InterpolatedVariableBase<K, V, I, PreviousValueHoleFiller<K>, S>
    where I : IInterpolator<V>
    where S : ISelector<K, V> {

    public InterpolatedVariableBase(string keyframeName,
                                    string layerName,
                                    I interpoltor = default,
                                    S selector = default) : base(keyframeName,
                                                                 layerName,
                                                                 interpoltor,
                                                                 selector,
                                                                 default) { }
  }

  /// <summary>
  /// A more-constrained version of the base InterpolatedVariableBase class.
  /// 
  /// This version uses the same value for the keyframe and the variable type.
  /// </summary>
  public class InterpolatedVariableBase<T, I, H> : InterpolatedVariableBase<T, T, I, H, IdentitySelector<T>>
    where I : IInterpolator<T>
    where H : IKeyframeHoleFiller<T> {

    public InterpolatedVariableBase(string keyframeName,
                                    string layerName,
                                    I interpolator = default,
                                    H holeFiller = default) : base(keyframeName,
                                                                   layerName,
                                                                   interpolator,
                                                                   default,
                                                                   holeFiller) { }
  }

  /// <summary>
  /// A more-constrained version of the base InterpolatedVariableBase class.
  /// 
  /// This version uses the same value for the keyframe and the variable type.
  /// This version uses a PreviousValue hole filling routine.
  /// </summary>
  public class InterpolatedVariableBase<T, I> : InterpolatedVariableBase<T, I, PreviousValueHoleFiller<T>>
    where I : IInterpolator<T> {

    public InterpolatedVariableBase(string keyframeName,
                                   string layerName,
                                   I interpolator = default) : base(keyframeName,
                                                                    layerName,
                                                                    interpolator,
                                                                    default) { }
  }

  /// <summary>
  /// A more-constrained version of the base InterpolatedVariableBase class.
  /// 
  /// This version uses the same value for the keyframe and the variable type.
  /// This version uses a PreviousValue hole filling routine.
  /// This version uses the default interpolator provided by the Interpolator class.
  /// </summary>
  public class InterpolatedVariableBase<T> : InterpolatedVariableBase<T, IInterpolator<T>> {

    public InterpolatedVariableBase(string keyframeName,
                                    string layerName) : base(keyframeName,
                                                            layerName,
                                                            Interpolator<T>.Default) { }
  }
}
