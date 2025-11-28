// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System;
using System.Collections.Generic;
using UnityEngine;

namespace OSIG.Tools.StateMachines {

  [AddComponentMenu("")]
  public class StateMachineDriverSingleton : MonoBehaviour {

    private static event Action _onUpdate;
    public static event Action OnUpdate {
      add {
        EnsureInstanceExists();
        _onUpdate += value;
      }
      remove {
        _onUpdate -= value;
      }
    }

    private static event Action _onLateUpdate;
    public static event Action OnLateUpdate {
      add {
        EnsureInstanceExists();
        _onLateUpdate += value;
      }
      remove {
        _onLateUpdate -= value;
      }
    }

    private static event Action _onMachineUpdate;
    public static event Action OnMachineUpdate {
      add {
        EnsureInstanceExists();
        _onMachineUpdate += value;
      }
      remove {
        _onMachineUpdate -= value;
      }
    }

    private static List<Action> _onMachineSingleUpdate = new List<Action>();
    public static event Action OnMachineUpdateOnce {
      add {
        EnsureInstanceExists();
        _onMachineSingleUpdate.Add(value);
      }
      remove {
        _onMachineSingleUpdate.Remove(value);
      }
    }

    private static List<Action> _onMachineSingleUpdateMultiThreaded = new List<Action>();
    private static bool _areAnyMultiThreadedSingleUpdatesWaiting = false;

    public static void SubscribeUpdateOnceMultiThreaded(Action action) {
      lock (_onMachineSingleUpdateMultiThreaded) {
        _onMachineSingleUpdateMultiThreaded.Add(action);
        _areAnyMultiThreadedSingleUpdatesWaiting = true;
      }
    }

    private static StateMachineDriverSingleton _instance = null;
    public static void EnsureInstanceExists() {
      if (_instance != null) {
        return;
      }

      _instance = FindObjectOfType<StateMachineDriverSingleton>();
      if (_instance != null) {
        return;
      }

      var driverObj = new GameObject("__StateMachineDriver");
      _instance = driverObj.AddComponent<StateMachineDriverSingleton>();
    }

    private void Awake() {
      if (_instance != null && _instance != this) {
        DestroyImmediate(this);
        return;
      }

      _instance = this;
    }

    private void Update() {
      _onUpdate?.Invoke();
    }

    private void LateUpdate() {
      try {
        _onLateUpdate?.Invoke();
      } catch (Exception e) {
        Debug.LogException(e);
      }

      try {
        _onMachineUpdate?.Invoke();
      } catch (Exception e) {
        Debug.LogException(e);
      }

      for (int i = 0; i < _onMachineSingleUpdate.Count; i++) {
        try {
          _onMachineSingleUpdate[i].Invoke();
        } catch (Exception e) {
          Debug.LogException(e);
        }
      }
      _onMachineSingleUpdate.Clear();

      if (_areAnyMultiThreadedSingleUpdatesWaiting) {
        lock (_onMachineSingleUpdateMultiThreaded) {
          _areAnyMultiThreadedSingleUpdatesWaiting = false;

          for (int i = 0; i < _onMachineSingleUpdateMultiThreaded.Count; i++) {
            try {
              _onMachineSingleUpdateMultiThreaded[i].Invoke();
            } catch (Exception e) {
              Debug.LogException(e);
            }
          }
          _onMachineSingleUpdateMultiThreaded.Clear();
        }
      }
    }
  }
}
