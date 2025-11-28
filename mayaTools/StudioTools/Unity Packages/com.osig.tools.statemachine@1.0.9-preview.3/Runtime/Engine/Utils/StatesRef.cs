// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System;
using System.Collections.Generic;
using UnityEngine;
using System.Collections;

namespace OSIG.Tools.StateMachines {

  [Serializable]
  public struct StatesRef : IEnumerable<StateRef> {

    public const string IDS_PROPERTY_NAME = nameof(Ids);

    public static readonly StatesRef Default = new StatesRef() {
      Ids = new int[0]
    };

    [SerializeField]
    internal int[] Ids;

    internal StatesRef(int id) {
      Ids = new int[] { id };
    }

    public StatesRef(StateRef stateRef) {
      Ids = new int[] { stateRef.Id };
    }

    public StatesRef(StateDefinition definition) {
      Ids = new int[] { definition.Id };
    }

    public StatesRef(params StateRef[] stateRefs) {
      Ids = new int[stateRefs.Length];
      for (int i = 0; i < Ids.Length; i++) {
        Ids[i] = stateRefs[i].Id;
      }
    }

    public int Count {
      get {
        return Ids.Length;
      }
    }

    public StateRef this[int index] {
      get {
        return new StateRef() {
          Id = Ids[index]
        };
      }
      set {
        Ids[index] = value.Id;
      }
    }

    public bool ContainsStateRef(StateRef stateRef) {
      if (Ids == null) {
        return false;
      }

      for (int i = 0; i < Ids.Length; i++) {
        if (Ids[i] == stateRef.Id) {
          return true;
        }
      }

      return false;
    }

    public IEnumerator<StateRef> GetEnumerator() {
      for (int i = 0; i < Ids.Length; i++) {
        yield return new StateRef(Ids[i]);
      }
    }

    IEnumerator IEnumerable.GetEnumerator() {
      return GetEnumerator();
    }

    public static implicit operator StatesRef(StateRef stateRef) {
      return new StatesRef(stateRef.Id);
    }

    public static implicit operator StatesRef(StateDefinition definition) {
      return new StatesRef(definition.Id);
    }
  }
}
