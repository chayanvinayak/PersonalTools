using UnityEngine;
#if UNITY_EDITOR
using UnityEditor;
using UnityEditor.PackageManager;
using UPackageInfo = UnityEditor.PackageManager.PackageInfo;
#endif

namespace OSIG.Tools.StateMachines {

  internal static class AssetUtils {

    public static bool IsAssetInReadOnlyPackage(Object asset) {
#if UNITY_EDITOR
      if (Application.isEditor) {
        string path = AssetDatabase.GetAssetPath(asset);
        if (string.IsNullOrEmpty(path)) {
          return false;
        }

        var pInfo = UPackageInfo.FindForAssetPath(path);
        if (pInfo == null) {
          return false;
        }

        switch (pInfo.source) {
          case PackageSource.Local:
          case PackageSource.LocalTarball:
          case PackageSource.Embedded:
            return false;
          default:
            return true;
        }
      } else
#endif
      {
        return false;
      }
    }
  }
}
