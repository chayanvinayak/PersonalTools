// (c) Facebook, Inc. and its affiliates. Confidential and proprietary.

namespace Protokit.Browser {

  public enum PackageSource {
    BuiltIn,
    Unity,
    Protokit,
    Embedded,
    Local
  }

  public static class PackageSourceExtensions {

    public static bool IsEmbeddable(this PackageSource source) {
      return source == PackageSource.Unity || source == PackageSource.Protokit;
    }
  }
}
