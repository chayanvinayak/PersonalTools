// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

namespace OSIG.Tools.StateMachines {

  public interface ICanBakeData {

    bool DoesDataNeedBaking { get; }
    void BakeData();

  }
}
