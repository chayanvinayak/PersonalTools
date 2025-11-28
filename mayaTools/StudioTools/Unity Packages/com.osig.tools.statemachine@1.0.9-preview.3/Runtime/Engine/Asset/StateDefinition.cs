// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System;
using UnityEngine;

namespace OSIG.Tools.StateMachines {

  [Serializable]
  public struct StateDefinition {
    public const string PROPERTY_NAME = nameof(Name);
    public const string PROPERTY_ID = nameof(Id);

    public string Name;

    [SerializeField]
    internal int Id;

    public StateRef Reference => new StateRef(Id);
  }
}
