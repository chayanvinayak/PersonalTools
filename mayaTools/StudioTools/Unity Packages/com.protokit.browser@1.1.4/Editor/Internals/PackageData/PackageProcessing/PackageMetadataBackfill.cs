// (c) Facebook, Inc. and its affiliates. Confidential and proprietary.

using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UPackageInfo = UnityEditor.PackageManager.PackageInfo;

namespace Protokit.Browser {

  public static class PackageMetadataBackfill {

    private static HashSet<string> SamplesBackfill = new HashSet<string>() {
      "com.unity.2d.animation",
      "com.unity.cinemachine",
      "com.osig.tools.layout",
      "com.thirdparty.photon.networking",
      "com.orion.app.keyboard",
      "com.xrtx.quickui",
    };

    public static void Backfill(VersionInfo package, UPackageInfo info) {
      if (SamplesBackfill.Contains(info.name)) {
        package.HasSamples = true;
      }
    }
  }
}
