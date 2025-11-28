// (c) Facebook, Inc. and its affiliates. Confidential and proprietary.

using System;
using System.Linq;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Assertions;
using UnityEditor.PackageManager;
using UPackageInfo = UnityEditor.PackageManager.PackageInfo;
using UPackageSource = UnityEditor.PackageManager.PackageSource;

namespace Protokit.Browser {

  [Serializable]
  public class DatabaseRequestResult {

    public PackageInfo[] Packages => _packages;
    public Dictionary<string, InstallInfo> Dependencies {
      get {
        if (_installedPackagesDictionary == null) {
          _installedPackagesDictionary = new Dictionary<string, InstallInfo>();
          Assert.AreEqual(_installedPackagesNames.Length, _installedPackagesInfo.Length);
          for (int i = 0; i < _installedPackagesNames.Length; i++) {
            _installedPackagesDictionary[_installedPackagesNames[i]] = _installedPackagesInfo[i];
          }
        }
        return _installedPackagesDictionary;
      }
    }

    //We store all database info in simple serializable arrays for easy Json serialization
    //using Unitys JsonUtility
    [SerializeField]
    private PackageInfo[] _packages;
    [SerializeField]
    private string[] _installedPackagesNames;
    [SerializeField]
    private InstallInfo[] _installedPackagesInfo;

    //Installed information is serialized in arrays, but accessed through a dictionary
    //that is loaded lazily and stored in this variable
    private Dictionary<string, InstallInfo> _installedPackagesDictionary;

    public DatabaseRequestResult(UPackageInfo[] searchResults, PackageCollection listResults) {
      List<PackageInfo> packages = new List<PackageInfo>();

      //Loop through list results first.
      _installedPackagesDictionary = new Dictionary<string, InstallInfo>();
      foreach (var info in listResults) {
        Dependencies[info.name] = new InstallInfo(info);

        packages.Add(new PackageInfo(info));
      }

      //Then after, we loop through search results if present
      if (searchResults != null) {
        foreach (var info in searchResults) {
          //Ignore any package without a display name
          if (string.IsNullOrEmpty(info.displayName)) {
            continue;
          }

          if (packages.All(p => p.PackageName != info.name)) {
            packages.Add(new PackageInfo(info));
          }
        }
      }

      _installedPackagesNames = _installedPackagesDictionary.Keys.ToArray();
      _installedPackagesInfo = _installedPackagesDictionary.Values.ToArray();
      _packages = packages.ToArray();
    }

    public bool IsDirectDependency(string packageName) {
      return Dependencies.TryGetValue(packageName, out var info) && info.IsDirect;
    }

    public bool IsIndirectDependency(string packageName) {
      return Dependencies.TryGetValue(packageName, out var info) && !info.IsDirect;
    }

    public bool IsPackageInstalled(string packageName) {
      return Dependencies.ContainsKey(packageName);
    }

    public bool IsUpgradeAvailable(PackageInfo package) {
      return Dependencies.TryGetValue(package.PackageName, out var info) && !string.IsNullOrEmpty(info.UpgradeVersion);
    }

    public bool TryGetInstalledVersion(string packageName, out string version) {
      if (Dependencies.TryGetValue(packageName, out var info)) {
        version = info.InstalledVersion;
        return true;
      } else {
        version = null;
        return false;
      }
    }

    public bool TryGetInstallSource(string packageName, out UPackageSource source) {
      if (Dependencies.TryGetValue(packageName, out var info)) {
        source = info.InstallSource;
        return true;
      } else {
        source = default;
        return false;
      }
    }

    [Serializable]
    public struct InstallInfo {
      public string InstalledVersion;
      public string UpgradeVersion;
      public UPackageSource InstallSource;
      public bool IsDirect;

      public InstallInfo(UPackageInfo info) {
        InstalledVersion = info.version;
        InstallSource = info.source;
        IsDirect = info.isDirectDependency;
        UpgradeVersion = CalculateUpgradeVersion(info);
      }

      private static string CalculateUpgradeVersion(UPackageInfo info) {
        //No upgrade if installed from any of these sources
        switch (info.source) {
          case UPackageSource.Local:
          case UPackageSource.LocalTarball:
          case UPackageSource.Embedded:
          case UPackageSource.Unknown:
            return null;
        }

        //If the installed version is the verified version, never upgrade
        if (info.version == info.versions.verified) {
          return null;
        }

        var compatibleVersions = info.versions.compatible;

        //First check to see if we can upgrade to the verified version
        if (!string.IsNullOrEmpty(info.versions.verified) &&
            Array.IndexOf(compatibleVersions, info.versions.verified) > Array.IndexOf(compatibleVersions, info.version)) {
          return info.versions.verified;
        }

        bool isInstalledInPreview = info.version.Contains("-");

        //Then we look for the newest version that is compatible
        for (int i = compatibleVersions.Length - 1; i >= 0; i--) {
          var version = compatibleVersions[i];

          //If we have checked all newer versions without finding a match, we 
          //stop checking and report that there is no valid version to upgrade to
          if (version == info.version) {
            return null;
          }

          bool isVersionInPreview = version.Contains("-");

          if (isVersionInPreview) {
            //If the version is a preview version, only accept as an upgrade
            //if the installed version is also in preview
            if (isInstalledInPreview) {
              return version;
            }
          } else {
            //Otherwise, if the version is not a preview version, always
            //accept it as a valid upgrade
            return version;
          }
        }

        return null;
      }
    }
  }
}
