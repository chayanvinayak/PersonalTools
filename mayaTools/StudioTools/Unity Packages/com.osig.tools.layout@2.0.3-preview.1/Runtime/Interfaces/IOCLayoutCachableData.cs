// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System;
using System.Collections.Generic;
using UnityEngine;

namespace OSIG.Tools.Layout {

  [Obsolete("IOCLayoutCachableData is no longer required, and will be removed in a future version.", error: false)]
  public interface IOCLayoutCachableData {
    bool IsCurrentlyDirty { get; }
  }
}
