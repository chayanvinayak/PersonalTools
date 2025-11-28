// (c) Facebook, Inc. and its affiliates. Confidential and proprietary.

using System;
using System.Collections.Generic;
using UPackageInfo = UnityEditor.PackageManager.PackageInfo;

namespace Protokit.Browser {

  public static class PackageMetadataVerification {

    //TODO: amarcolina
    //flesh out this list of already-verified packages
    private static Dictionary<string, string> Verified = new Dictionary<string, string>() {
      ["com.unity.2d.entities"] = "0.22.0-preview.8",
      ["com.unity.2d.ik"] = "1.0.6-preview",
    };

    public static bool IsVerified(UPackageInfo info) {
      if (!TryGetVerifiedVersion(info, out string verifiedVersion)) {
        return false;
      }

      int verifiedIndex = Array.IndexOf(info.versions.all, verifiedVersion);
      int compareIndex = Array.IndexOf(info.versions.all, info.version);

      return compareIndex >= verifiedIndex;
    }

    public static bool TryGetVerifiedVersion(UPackageInfo info, out string verifiedVersion) {
      if (!string.IsNullOrEmpty(info.versions.verified)) {
        verifiedVersion = info.versions.verified;
        return true;
      }

      return Verified.TryGetValue(info.name, out verifiedVersion);
    }
  }
}
