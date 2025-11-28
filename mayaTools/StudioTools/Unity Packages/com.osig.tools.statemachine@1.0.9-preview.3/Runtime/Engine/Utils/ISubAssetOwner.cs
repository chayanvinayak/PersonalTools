// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System.Collections.Generic;
using UnityEngine;

namespace OSIG.Tools.StateMachines {

  public interface ISubAssetOwner {
    IEnumerable<Object> OwnedAssets { get; }
  }
}
