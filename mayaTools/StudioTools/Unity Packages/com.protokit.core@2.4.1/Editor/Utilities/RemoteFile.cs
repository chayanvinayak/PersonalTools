// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Net;
using System.Threading.Tasks;
using UnityEngine;
using UnityEngine.Assertions;
using UnityEngine.Networking;

namespace Protokit.Core {

  public static class RemoteFile {

    #region API

    /// <summary>
    /// Tries to aquire a file from a remote service using a given url.  The RemoteFile class automatically caches the file on the users machine
    /// once downloaded, allowing following requests to the same resource to be skipped.  The method will return the filepath to the downloaded
    /// file once complete.
    /// 
    /// If a new url is provided for an already-downloaded resource, the resource from the new url will overwrite the old resource.
    /// 
    /// The user can control the specific caching behavior.  By default, once a file has been downloaded it will never attempt again.  You can also
    /// configure to re-download once a day, or download every time it is requested.
    /// </summary>
    public static async Task<string> Get(string filename, string url, RefreshFrequency caching = RefreshFrequency.Never, Action<float> progressTracker = null) {
      EnsureManifestHasBeenRead();

      if (!Manifest.FilenameToInfo.TryGetValue(filename, out DownloadInfo info)) {
        info = new DownloadInfo() {
          FileName = filename
        };
        Manifest.Info.Add(info);
        Manifest.FilenameToInfo[url] = info;
      }

      bool shouldRefresh = false;

      //Always download if the file is not on disk
      if (!info.HasDownloaded) {
        shouldRefresh = true;
      }

      //Also always download if the requested url is not equal to the stored url
      //The user has chosen a new url for the resource, so always make sure it is up to date
      if (info.URL != url) {
        shouldRefresh = true;
      }

      //Otherwise we depend on caching to decide whether to re-download or not
      switch (caching) {
        //If we refresh daily, we only download if it has been at least 24 hours since 
        //it was last downloaded
        case RefreshFrequency.Daily:
          if ((DateTime.Now - info.LastDownloaded).TotalDays >= 1) {
            shouldRefresh = true;
          }
          break;
        //Refreshing now always forces a re-download
        case RefreshFrequency.Always:
          shouldRefresh = true;
          break;
      }

      if (shouldRefresh) {
        //Will throw if it fails
        await RefreshFile(info, url, progressTracker);
      }

      Assert.IsTrue(info.HasDownloaded && info.URL == url);
      return info.FilePath;
    }

    public enum RefreshFrequency {
      Never = 0,
      Daily = 1,
      Always = 10
    }

    #endregion

    #region IMPLEMENTATION

    private static string RemoteFileDirectory {
      get {
        return Path.Combine(Path.GetTempPath(), "Protokit", "Remote Files");
      }
    }

    private static string ManifestPath {
      get {
        return Path.Combine(RemoteFileDirectory, "DownloadManifest.json");
      }
    }

    private static string DownloadsDirectory {
      get {
        return Path.Combine(RemoteFileDirectory, "Downloads");
      }
    }

    private static DownloadManifest Manifest;

    private static async Task RefreshFile(DownloadInfo info, string url, Action<float> progressTracker) {
      var downloadRequest = UnityWebRequest.Get(url);

      if (info.HasDownloaded && info.URL == url) {
        //If we already have it on disk, and the urls are not different, we can ask the server if
        //the content _actually_ needs to be re-downloaded.
        downloadRequest.SetRequestHeader("If-Modified-Since", info.LastDownloaded.ToUniversalTime().ToString("r"));
      }

      float prevProgress = 0;
      progressTracker?.Invoke(0);

      downloadRequest.SendWebRequest();
      while (!downloadRequest.isDone) {
        await Task.Delay(10);

        if (downloadRequest.downloadProgress != prevProgress) {
          prevProgress = downloadRequest.downloadProgress;
          progressTracker?.Invoke(downloadRequest.downloadProgress);
        }
      }

      progressTracker?.Invoke(1);

      if (downloadRequest.responseCode == (int)HttpStatusCode.NotModified) {
        //If not modified, nothing needed, we are finished
        return;
      } else if (downloadRequest.responseCode == (int)HttpStatusCode.OK) {
        File.WriteAllBytes(info.FilePath, downloadRequest.downloadHandler.data);
        info.LastDownloaded = DateTime.Now.ToUniversalTime();
        info.URL = url;
        WriteManifest();
      } else {
        string errorType = downloadRequest.isHttpError ? "Http error" : (downloadRequest.isNetworkError ? "Network error" : "Unexpected error");
        throw new WebException($"{errorType} encountered when trying to download resource:\n" +
                               $"    {info.FileName}\n" +
                               $"from url:\n" +
                               $"    {url}\n\n" +
                               $"{downloadRequest.error}");
      }
    }

    private static void WriteManifest() {
      //Drive from manifest, makes sure that there are not duplicate entries
      Manifest.Info = Manifest.FilenameToInfo.Values.ToList();

      File.WriteAllText(ManifestPath, JsonUtility.ToJson(Manifest, prettyPrint: true));
    }

    private static void EnsureManifestHasBeenRead() {
      if (Manifest != null) {
        return;
      }

      Directory.CreateDirectory(RemoteFileDirectory);
      Directory.CreateDirectory(DownloadsDirectory);

      if (File.Exists(ManifestPath)) {
        Manifest = JsonUtility.FromJson<DownloadManifest>(File.ReadAllText(ManifestPath));
      } else {
        Manifest = new DownloadManifest();
        WriteManifest();
      }

      foreach (var info in Manifest.Info) {
        if (!string.IsNullOrEmpty(info.URL)) {
          Manifest.FilenameToInfo[info.FileName] = info;
        }
      }
    }

    [Serializable]
    private class DownloadManifest {
      public List<DownloadInfo> Info = new List<DownloadInfo>();
      public Dictionary<string, DownloadInfo> FilenameToInfo = new Dictionary<string, DownloadInfo>();
    }

    [Serializable]
    private class DownloadInfo {
      public string URL;
      public string FileName;
      public string LastDownloadedString;

      public DateTime LastDownloaded {
        get {
          if (DateTime.TryParse(LastDownloadedString, out DateTime date)) {
            return date;
          } else {
            return default;
          }
        }
        set {
          LastDownloadedString = value.ToString("O");
        }
      }

      public string FilePath {
        get {
          if (FileName == null) {
            return null;
          } else {
            return Path.Combine(DownloadsDirectory, FileName);
          }
        }
      }

      public bool HasDownloaded {
        get {
          if (string.IsNullOrEmpty(FilePath)) {
            return false;
          } else {
            return File.Exists(FilePath);
          }
        }
      }
    }

    #endregion
  }
}
