// (c) Facebook, Inc. and its affiliates. Confidential and proprietary.

using System;
using System.Linq;
using UPackageInfo = UnityEditor.PackageManager.PackageInfo;
using UPackageSource = UnityEditor.PackageManager.PackageSource;

namespace Protokit.Browser {

  [Serializable]
  public class PackageInfo {

    private const string REGISTRY_SNIPPET = "npm.thefacebook.com";

    public string PackageName;

    public string[] Versions;
    public string VerifiedVersion;
    public PackageSource Source;
    public VersionInfo Default;

    public PackageInfo(UPackageInfo info) {
      PackageName = info.name;

      switch (info.source) {
        case UPackageSource.BuiltIn:
          Source = PackageSource.BuiltIn;
          break;
        case UPackageSource.Embedded:
          Source = PackageSource.Embedded;
          break;
        case UPackageSource.Local:
        case UPackageSource.LocalTarball:
          Source = PackageSource.Local;
          break;
        default:
          if (info.registry?.url?.Contains(REGISTRY_SNIPPET) ?? false) {
            Source = PackageSource.Protokit;
          } else {
            Source = PackageSource.Unity;
          }
          break;
      }

      Versions = info.versions.compatible;
      if (!Versions.Contains(info.version)) {
        Versions = Versions.Concat(new string[] { info.version }).ToArray();
      }

      Array.Reverse(Versions);

      PackageMetadataVerification.TryGetVerifiedVersion(info, out VerifiedVersion);

      Default = new VersionInfo(info);
    }
  }
}
