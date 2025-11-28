// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using Unity.Collections.LowLevel.Unsafe;

namespace OSIG.Tools.Layout.Internals {
  using Engine;

  public struct LayoutRoutineArgs {
    [NativeDisableUnsafePtrRestriction]
    internal unsafe LayoutEngineData* Data;
  }
}
