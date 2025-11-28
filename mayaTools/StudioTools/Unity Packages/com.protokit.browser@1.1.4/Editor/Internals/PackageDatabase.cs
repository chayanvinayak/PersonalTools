// (c) Facebook, Inc. and its affiliates. Confidential and proprietary.

using System;
using System.IO;
using System.Threading.Tasks;
using System.Collections.Generic;
using UnityEditor;
using UnityEditor.PackageManager;
using UnityEditor.PackageManager.Requests;
using UnityEngine;

namespace Protokit.Browser {

  public static class PackageDatabase {

    #region API

    public static bool IsInstalling => _installTask != null && !_installTask.IsCompleted;
    public static bool IsUninstalling => _uninstallTask != null && !_uninstallTask.IsCompleted;
    public static bool IsInstallingOrUninstalling => IsInstalling || IsUninstalling;

    public static async Task Install(string packageName, string version) {
      PackageInstallTracker.RecordPackageInstall(packageName);
      await Install($"{packageName}@{version}");
    }

    public static async Task InstallLocal(string pathToPackageJson) {
      string folderPath = Path.GetDirectoryName(pathToPackageJson);
      await Install($"file:{folderPath}");
    }

    public static async Task Install(string identifier) {
      if (IsInstallingOrUninstalling) {
        Console.WriteLine($"Request to install {identifier} ignored due to in-progress task");
        return;
      }

      _installTask = InstallInternal(identifier);
      await _installTask;
    }

    public static async Task Uninstall(string packageName) {
      if (IsInstallingOrUninstalling) {
        return;
      }

      _uninstallTask = UninstallInternal(packageName);
      await _uninstallTask;
    }

    public static async Task<DatabaseRequestResult> Query(bool forceRefresh = false) {
      if (forceRefresh) {
        if (_databaseRequestTask != null) {
          await _databaseRequestTask;
        }
        _databaseRequestTask = null;
      }

      if (_databaseRequestTask == null) {
        _databaseRequestTask = QueryInternal();
      }

      return await _databaseRequestTask;
    }

    public static async Task<VersionInfo> GetVersionInfo(PackageInfo package, string version) {
      return await GetVersionInfo(package.PackageName, version);
    }

    public static async Task<VersionInfo> GetVersionInfo(string package, string version) {
      if (!_versionTaskCache.TryGetValue((package, version), out var request)) {
        request = GetVersionInfoInternal(package, version);
        _versionTaskCache[(package, version)] = request;
      }

      return await request;
    }

    #endregion

    #region IMPLEMENTATION

    private const int POLL_DELAY_MILLISECONDS = 16;
    private const int LOG_DELAY_MILLISECONS = 500;
    private const string BROWSER_LOG_PREFIX = "PB:  ";
    private static Dictionary<(string, string), Task<VersionInfo>> _versionTaskCache;

    private static Task _installTask;
    private static Task _uninstallTask;
    private static Task<DatabaseRequestResult> _databaseRequestTask;

    private static readonly string DATABASE_REQUEST_CACHE_FILE = Path.Combine(Caching.ProjectCacheFolder, "DatabaseRequestCache.json");
    private static readonly string SHOULD_SEND_NEW_DATABASE_REQUEST_ON_INIT_KEY = "Protokit_Browser_ShouldSendNewDatabaseRequest";

    private static bool ShouldSendNewDatabaseRequestOnInit {
      get => SessionState.GetBool(SHOULD_SEND_NEW_DATABASE_REQUEST_ON_INIT_KEY, defaultValue: true);
      set => SessionState.SetBool(SHOULD_SEND_NEW_DATABASE_REQUEST_ON_INIT_KEY, value);
    }

    static PackageDatabase() {
      _versionTaskCache = new Dictionary<(string, string), Task<VersionInfo>>();
    }

    [InitializeOnLoadMethod]
    private static void OnInit() {
      //Don't create a database request task at all if we are set to not update
      //on project launch
      if (!ProtokitBrowserProjectSettings.CanUpdateOnProjectLaunch) {
        return;
      }

      if (ShouldSendNewDatabaseRequestOnInit) {
        _databaseRequestTask = Query(forceRefresh: true);
        ShouldSendNewDatabaseRequestOnInit = false;
      } else {
        _databaseRequestTask = TryLoadDatabaseFromLocalCache();
      }
    }

    /// <summary>
    /// This method tries to load a cached DatabaseRequestResult from disk.  These
    /// cached results are saved whenever a server request succeeds.  If the file
    /// could not be loaded, or if an exception is encountered, it loads the results
    /// from the server like normal.
    /// </summary>
    private static async Task<DatabaseRequestResult> TryLoadDatabaseFromLocalCache() {
      try {
        if (!File.Exists(DATABASE_REQUEST_CACHE_FILE)) {
          return await Query(forceRefresh: true);
        }

        string json = await Task.Run(() => {
          return File.ReadAllText(DATABASE_REQUEST_CACHE_FILE);
        });

        return JsonUtility.FromJson<DatabaseRequestResult>(json);
      } catch (Exception e) {
        Debug.LogError("Encountered unexpected exception when trying to load cached package data, falling back to server.");
        Debug.LogException(e);
        return await Query(forceRefresh: true);
      }
    }

    private static async Task InstallInternal(string identifier) {
      //We want to refresh the database in this situation, since packages have changed
      ShouldSendNewDatabaseRequestOnInit = true;

      Console.WriteLine($"{BROWSER_LOG_PREFIX}Installing package {identifier} using Client.Add");
      var addRequest = Client.Add(identifier);
      await WaitForRequest(addRequest);
    }

    private static async Task UninstallInternal(string packageName) {
      //We want to refresh the database in this situation, since packages have changed
      ShouldSendNewDatabaseRequestOnInit = true;

      Console.WriteLine($"{BROWSER_LOG_PREFIX}Uninstalling package {packageName} using Client.Remove");
      var removeRequest = Client.Remove(packageName);
      await WaitForRequest(removeRequest);
    }

    private static async Task<DatabaseRequestResult> QueryInternal() {
      Console.WriteLine($"{BROWSER_LOG_PREFIX}Starting package query operation using Client.List and Client.SearchAll");

      SearchRequest searchRequest = Client.SearchAll(offlineMode: false);
      ListRequest listRequest = Client.List(offlineMode: false, includeIndirectDependencies: true);

      await Task.WhenAll(WaitForRequest(searchRequest),
                         WaitForRequest(listRequest));

      //Record version results right away so subsequent requests for the version
      //return right away.
      if (listRequest.Result != null) {
        foreach (var result in listRequest.Result) {
          StoreVersionInfoInLocalCache(result.name, new VersionInfo(result));
        }
      }

      var databaseResult = new DatabaseRequestResult(searchRequest.Result, listRequest.Result);

      try {
        File.WriteAllText(DATABASE_REQUEST_CACHE_FILE, JsonUtility.ToJson(databaseResult, prettyPrint: true));
      } catch (Exception e) {
        Debug.LogError("Encountered exception when trying to update database cache.");
        Debug.LogException(e);
      }

      return databaseResult;
    }

    private static async Task<VersionInfo> GetVersionInfoInternal(string name, string version) {
      VersionInfo result;

      string cacheFile = Path.Combine(Caching.PackagesCacheFolder, name, $"{version}.json");
      if (File.Exists(cacheFile)) {
        result = JsonUtility.FromJson<VersionInfo>(File.ReadAllText(cacheFile));
      } else {
        var request = Client.Search(name + "@" + version, offlineMode: false);
        await WaitForRequest(request);

        if (request.Status == StatusCode.Success && request.Result.Length > 0) {
          result = new VersionInfo(request.Result[0]);
        } else {
          result = null;
        }
      }

      if (result != null) {
        StoreVersionInfoInLocalCache(name, result);
      }

      return result;
    }

    private static void StoreVersionInfoInLocalCache(string packageName, VersionInfo version) {
      var key = (packageName, version.Version);
      if (!_versionTaskCache.ContainsKey(key)) {
        _versionTaskCache[key] = Task.FromResult(version);
      }

      string dir = Path.Combine(Caching.PackagesCacheFolder, packageName);
      Directory.CreateDirectory(dir);

      string filePath = Path.Combine(dir, $"{version.Version}.json");
      if (File.Exists(filePath)) {
        return;
      }

      File.WriteAllText(filePath, JsonUtility.ToJson(version, prettyPrint: true));
    }

    private static async Task WaitForRequest(Request request) {
      var timeTillNextLog = LOG_DELAY_MILLISECONS;
      while (!request.IsCompleted) {
        await Task.Delay(POLL_DELAY_MILLISECONDS);
        timeTillNextLog -= POLL_DELAY_MILLISECONDS;

        if (timeTillNextLog <= 0) {
          Console.WriteLine($"{BROWSER_LOG_PREFIX}... waiting for {request.GetType().Name} to complete");
          timeTillNextLog = LOG_DELAY_MILLISECONS;
        }
      }

      switch (request.Status) {
        case StatusCode.Success:
          Console.WriteLine($"{BROWSER_LOG_PREFIX}{request.GetType().Name} completed successfully");
          break;
        case StatusCode.Failure:
          Debug.LogError($"{BROWSER_LOG_PREFIX}{request.GetType().Name} failed with error {request.Error.errorCode} : {request.Error.message}");
          break;
        default:
          Debug.LogError($"{BROWSER_LOG_PREFIX}{request.GetType().Name} failed with unexpected status {request.Status}");
          break;
      }
    }

    #endregion
  }
}
