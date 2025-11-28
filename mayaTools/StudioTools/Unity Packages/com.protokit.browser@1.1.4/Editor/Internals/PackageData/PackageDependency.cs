// (c) Facebook, Inc. and its affiliates. Confidential and proprietary.

using System;

namespace Protokit.Browser {

  [Serializable]
  public struct PackageDependency {
    public string Name;
    public string Version;
  }
}
