// (c) Facebook, Inc. and its affiliates. Confidential and proprietary.

using System.IO;
using UnityEngine;

namespace Protokit.Browser {

  public static class Caching {

    /// <summary>
    /// A folder that is shared between all Unity versions on the users device.
    /// </summary>
    public static readonly string DeviceCacheFolder;

    /// <summary>
    /// A folder that is unique for each project, suitable for storing per-project
    /// cache files.
    /// </summary>
    public static readonly string ProjectCacheFolder;

    /// <summary>
    /// A folder that is suitable for storing a device-wide image cache.
    /// </summary>
    public static readonly string ImageCacheFolder;

    /// <summary>
    /// A folder that is suitable for storing a device-wide package info cache.
    /// </summary>
    public static readonly string PackagesCacheFolder;

    static Caching() {
      string projectFolder = Path.GetDirectoryName(Application.dataPath);

      DeviceCacheFolder = Path.Combine(Path.GetTempPath(), "ProtokitBrowser");
      ProjectCacheFolder = Path.Combine(projectFolder, "Temp", "ProtokitBrowser");
      ImageCacheFolder = Path.Combine(DeviceCacheFolder, "Images");
      PackagesCacheFolder = Path.Combine(DeviceCacheFolder, "Packages");

      Directory.CreateDirectory(DeviceCacheFolder);
      Directory.CreateDirectory(ProjectCacheFolder);
      Directory.CreateDirectory(ImageCacheFolder);
      Directory.CreateDirectory(PackagesCacheFolder);
    }
  }
}
