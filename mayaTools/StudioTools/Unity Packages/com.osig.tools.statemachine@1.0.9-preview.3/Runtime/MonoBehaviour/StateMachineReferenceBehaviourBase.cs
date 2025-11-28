// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System;
using UnityEngine;

namespace OSIG.Tools.StateMachines {

  public class StateMachineReferenceBehaviourBase : MonoBehaviour {

    public const string TARGET_COMPONENT_PROPERTY_NAME = nameof(_target);

    [SerializeField]
    private Component _target = null;
    public IStateMachineContainer Target {
      get => _target as IStateMachineContainer;
      set {
        if (Application.isPlaying) {
          throw new InvalidOperationException($"The Target property for {GetType().Name} cannot currently be set at runtime, only at edit time.");
        }

        if (value is Component component) {
          _target = component;
        } else {
          throw new ArgumentException($"The value must be a Component to use it as a Target for {GetType().Name}");
        }
      }
    }

    protected StateMachine Machine {
      get => (_target as IStateMachineContainer)?.Machine;
    }

    protected virtual void OnValidate() {
      ValidateTargetProperty();
    }

    private void ValidateTargetProperty() {
      if (_target == null || _target is IStateMachineContainer) {
        return;
      }

      var containerComponent = _target.GetComponent<IStateMachineContainer>();
      if (containerComponent == null) {
        Debug.LogError($"Could not assign GameObject {_target.name} to {GetType().Name} because no IStateMachineContainer component was found on it.");
        _target = null;
      } else {
        _target = containerComponent as Component;
      }
    }
  }
}
