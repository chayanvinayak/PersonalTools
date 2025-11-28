using UnityEngine;
using System;
using System.Linq;
using Newtonsoft.Json.Linq;
using System.Collections.Generic;
using Diag = System.Diagnostics;
using System.Threading.Tasks;
using System.Text;
using Semver;
using UnityEditor;
using System.IO;

#if UNITY_EDITOR
namespace Protokit.Export
{
    [CustomEditor(typeof(ExportScriptableObject))]
    [CanEditMultipleObjects]
    public class ExportScriptableObjectEditor : Editor
    {
        const string AllPackagesName = "All Packages";

        public class PkgInfo
        {
            public string Path;
            public JObject Json;
            public string Name;
            public SemVersion Version;
            public string UnityVersion;
        }

        public ExportScriptableObject Target => this.target as ExportScriptableObject;

        List<PkgInfo> cachedAllPackages;
        List<PkgInfo> cachedFilteredPackages;
        Dictionary<string, (string version, List<(string name, string version)> deps)> cachedDeps;
        Dictionary<string, List<string>> cachedFlatPackageDepPaths;

        public override void OnInspectorGUI()
        {
            base.OnInspectorGUI();

            if (cachedAllPackages == null) (cachedAllPackages, cachedFilteredPackages) = AllPackageInfo();
            if (cachedDeps == null) cachedDeps = PackagesToDependencyDictionary();
            if (cachedFlatPackageDepPaths == null) cachedFlatPackageDepPaths = FlattenAllPackagesPaths();

            foreach (var pkgInfo in cachedFilteredPackages)
            {
                var wasOpen = SessionState.GetBool(pkgInfo.Name, false);
                var nowOpen = EditorGUILayout.Foldout(wasOpen, pkgInfo.Name, toggleOnLabelClick: true);
                SessionState.SetBool(pkgInfo.Name, nowOpen);
                if (nowOpen)
                {
                    pkgInfo.Version = Version(pkgInfo.Version);
                    pkgInfo.UnityVersion = EditorGUILayout.TextField("Unity", pkgInfo.UnityVersion);
                    GUILayout.BeginHorizontal();
                    if (GUILayout.Button("Update"))
                    {
                        PackageOperation(pkgInfo, UpdatePackageVersions, BeforeUpdateAll);
                        Refresh();
                    }
                    if (GUILayout.Button("Icon"))
                    {
                        PackageOperation(pkgInfo, UpdateIcons, null, () => AssetDatabase.Refresh());
                    }
                    if (GUILayout.Button("Export"))
                    {
                        PackageOperation(pkgInfo, ExportUnityPackages);
                    }
                    if (GUILayout.Button("Validate"))
                    {
                        PackageOperation(pkgInfo, ValidateUPMDeps);
                        PackageOperation(pkgInfo, ValidateAssetDeps);
                    }
                    if (GUILayout.Button("Publish"))
                    {
                        if (!Target.PublishDryRun || VerifyNPMVersion())
                        {
                            if (pkgInfo.Name == AllPackagesName)
                            {
                                PublishUPMPackages(cachedFilteredPackages.Where((p) => p.Name != AllPackagesName).ToList());
                            }
                            else
                            {
                                PublishUPMPackages(new List<PkgInfo>() { pkgInfo });
                            }
                        }
                    }
                    /*
                    if (GUILayout.Button("Debug Flat Deps"))
                    {
                        Debug.Log($"Flat deps for {Path.GetDirectoryName(pkgInfo.Path)}");
                        foreach (var dep in cachedFlatPackageDepPaths[Path.GetDirectoryName(pkgInfo.Path)])
                        {
                            Debug.Log(dep);
                        }
                    }
                    */
                    GUILayout.EndHorizontal();
                }
            }

            if (GUILayout.Button("Refresh"))
            {
                Refresh();
            }
        }


        private void Refresh()
        {
            cachedAllPackages = null;
            cachedFilteredPackages = null;
            cachedDeps = null;
            cachedFlatPackageDepPaths = null;
        }

        (List<PkgInfo> allPackages, List<PkgInfo> filteredPackages) AllPackageInfo()
        {
            var highestVersion = new SemVersion(0, 0, 0, "preview.0");
            var highestUnity = "";
            List<PkgInfo> allPkgInfo = new List<PkgInfo>();
            List<PkgInfo> filteredPkgInfo = new List<PkgInfo>();
            foreach (var (pkgPath, json) in AllUpmPackagesJson())
            {
                try
                {
                    var name = json["name"].ToString();
                    var version = SemVersion.Parse(json["version"].ToString());
                    var unity = json["unity"].ToString();

                    allPkgInfo.Add(new PkgInfo()
                    {
                        Path = pkgPath,
                        Json = json,
                        Name = name,
                        Version = version,
                        UnityVersion = unity,
                    });

                    if (Target.PackagePrefix != string.Empty && name.StartsWith(Target.PackagePrefix) && !Target.Exclusions.Contains(name))
                    {
                        if (version > highestVersion)
                            highestVersion = version;
                        if (unity.CompareTo(highestUnity) > 0)
                            highestUnity = unity;

                        filteredPkgInfo.Add(new PkgInfo()
                        {
                            Path = pkgPath,
                            Json = json,
                            Name = name,
                            Version = version,
                            UnityVersion = unity,
                        });
                    }
                }
                catch (Exception e)
                {
                    Debug.LogError(e);
                    continue;
                }
            }

            if (filteredPkgInfo.Count > 0)
            {
                filteredPkgInfo.Insert(0, new PkgInfo()
                {
                    Path = "",
                    Json = null,
                    Name = AllPackagesName,
                    Version = highestVersion,
                    UnityVersion = highestUnity,
                });
            }

            return (allPkgInfo, filteredPkgInfo);
        }

        SemVersion Version(SemVersion version)
        {
            GUILayout.BeginHorizontal();
            EditorGUILayout.PrefixLabel("Version");
            var major = ParseInt(GUILayout.TextField(version.Major.ToString()), version.Major);
            var minor = ParseInt(GUILayout.TextField(version.Minor.ToString()), version.Minor);
            var patch = ParseInt(GUILayout.TextField(version.Patch.ToString()), version.Patch);
            var prerelease = GUILayout.TextField(version.Prerelease);
            GUILayout.EndHorizontal();
            return new SemVersion(major, minor, patch, prerelease);
        }

        int ParseInt(string s, int defaultInt)
        {
            if (int.TryParse(s, out var parsedInt))
                return parsedInt;
            return defaultInt;
        }

        bool ValidateUPMDeps(PkgInfo package)
        {
            int failed = 0;
            int count = 0;

            foreach (var pkgName in cachedDeps.Keys)
            {
                if (pkgName.EndsWith(".plugin") || pkgName.EndsWith(".framework ") || pkgName.EndsWith(".bundle"))
                {
                    Debug.LogError($"{pkgName} - Package name invalid, must not end in .plugin/.framework/.bundle. see: https://docs.unity3d.com/Manual/PluginInspector.html");
                }
                foreach (var dep in cachedDeps[pkgName].deps)
                {
                    if (pkgName == package.Name || dep.name == package.Name)
                    {
                        count++;
                        if (!cachedDeps.ContainsKey(dep.name))
                        {
                            failed++;
                            Debug.LogError($"{pkgName} depends on {dep.name}, but it was not found.");
                        }
                        else if (SemVersion.Parse(cachedDeps[dep.name].version) < SemVersion.Parse(dep.version))
                        {
                            failed++;
                            Debug.LogError($"{pkgName} depends on {dep.name}@{dep.version} but only version {cachedDeps[dep.name].version} was found.");
                        }
                        else if (SemVersion.Parse(cachedDeps[dep.name].version) > SemVersion.Parse(dep.version))
                        {
                            Debug.LogWarning($"{pkgName} depends on {dep.name}@{dep.version} and newer version {cachedDeps[dep.name].version} was found.");
                        }
                    }
                }
            }

            Debug.Log($"Verified {package.Name} has {count} package dependencies with {failed} failures.");

            return false;
        }

        private readonly string[] assetsWithIcons =
        {
            ".prefab",
        };

        private readonly string[] assetsWithMetaIcons =
        {
            ".cs",
        };

        bool UpdateIcons(PkgInfo package)
        {
            bool clearing = false;
            if (!Target.PackageIcon)
            {
                Debug.LogWarning("Icon not specified, clearing icons.");
                clearing = true;
            }

            var iconPath = clearing ? null : AssetDatabase.GetAssetPath(Target.PackageIcon);
            var iconGuid = clearing ? null : AssetDatabase.AssetPathToGUID(iconPath);
            if (string.IsNullOrEmpty(iconGuid) && !clearing)
            {
                Debug.LogError("Failed to get guid for icon.");
                return true; // just stop
            }

            if (!clearing)
            {
                var iconPkg = GetAssetPackage(iconPath);
                //Debug.Log($"iconPkg: {iconPkg})");
                if (!PackageDependsOnPackage(Path.GetDirectoryName(package.Path), iconPkg))
                {
                    Debug.LogWarning($"Package {package.Name} doesn't depend on the icon package {iconPkg}");
                    return false;
                }
            }

            foreach (var assetPath in GetAssetsInPackage(package))
            {
                if (Target.ApplyIconToPrefabs && HasAnyExtension(assetPath, assetsWithIcons))
                {
                    //Debug.Log($"Attempting to replace icon in '{assetPath}'");
                    ReplaceIcon(assetPath, "m_Icon", iconGuid, "fileID");
                }

                if (Target.ApplyIconToScripts && HasAnyExtension(assetPath, assetsWithMetaIcons))
                {
                    //Debug.Log($"Attempting to replace icon in '{assetPath}'");
                    ReplaceIcon(assetPath + ".meta", "icon", iconGuid, "instanceID");
                }
            }
            return false; // keep going
        }

        void ReplaceIcon(string assetPath, string iconIdentifier, string iconGuid, string clearIdentifier)
        {
            var fileLines = File.ReadAllLines(assetPath);
            var dirty = false;
            for (var i = 0; i < fileLines.Length; ++i)
            {
                var trimmed = fileLines[i].TrimStart();
                if (trimmed.StartsWith(iconIdentifier + ":"))
                {
                    var whitespace = fileLines[i].Substring(0, fileLines[i].IndexOf(iconIdentifier));
                    var updatedIconLine = whitespace + iconIdentifier + ":";
                    if (string.IsNullOrEmpty(iconGuid)) // clearing
                        updatedIconLine += $" {{{clearIdentifier}: 0}}";
                    else
                        updatedIconLine += $" {{fileID: 2800000, guid: {iconGuid}, type: 3}}";
                    var thisDirty = (fileLines[i] != updatedIconLine);
                    dirty |= thisDirty;
                    if (thisDirty)
                    {
                        Debug.Log($"replacing '{fileLines[i]}' with '{updatedIconLine}' in asset '{assetPath}");
                        fileLines[i] = updatedIconLine;
                    }
                }
            }
            if (dirty)
            {
                File.WriteAllLines(assetPath, fileLines);
            }
        }

        bool ValidateAssetDeps(PkgInfo package)
        {
            var assetCount = 0;
            var assetDepCount = 0;
            var failed = 0;
            foreach (var assetPath in GetAssetsInPackage(package))
            {
                //Debug.Log($"assetPath: {assetPath}");
                assetCount++;
                foreach(var assetDep in GetAssetDeps(assetPath))
                {
                    assetDepCount++;
                    var assetPkg = GetAssetPackage(assetDep);
                    //Debug.Log($"assetDep: {assetDep} ({assetPkg})");
                    if (!PackageDependsOnPackage(Path.GetDirectoryName(package.Path), assetPkg))
                    {
                        if (assetDep.Contains("Resources") || assetDep.StartsWith("Library"))
                        {
                            continue; // can't validate resources & library atm.
                        }

                        failed++;
                        if (string.IsNullOrEmpty(assetPkg))
                        {
                            Debug.LogError($"{package.Name} contains asset {assetPath}, that depends on {assetDep}, but this dependency wasn't found in a dependent package.");
                        }
                        else
                        {
                            Debug.LogError($"{package.Name} contains asset {assetPath}, that depends on {assetDep}, but package dependency is missing for {assetPkg}.\n" +
                                           $"Consider the following options:\n" +
                                           $"  a) add a package dependency: make {package.Name} depend on {Path.GetFileName(assetPkg)}.\n" +
                                           $"  b) move {assetDep} into the package {package.Name} (or one of it's existing dependent packages).\n" +
                                           $"  c) remove asset dependency: make {assetPath} no longer depend on {assetDep}");
                        }
                    }
                }
            }

            Debug.Log($"Verified {package.Name} has {assetCount} assets and {assetDepCount} asset dependencies with {failed} failures.");

            return false;
        }

        private string GetAssetPackage(string assetPath)
        {
            var assetDir = Path.GetDirectoryName(assetPath);
            string best = null;
            foreach (var pkg in cachedAllPackages)
            {
                var pkgDir = Path.GetDirectoryName(pkg.Path);
                if (assetDir.StartsWith(pkgDir) &&
                    (best == null || pkgDir.Length > best.Length)) // prefer 'deeper' packages.
                    best = pkgDir;
            }

            return best;
        }

        private bool PackageDependsOnPackage(string packagePath1, string packagePath2)
        {
            return cachedFlatPackageDepPaths.ContainsKey(packagePath1) && cachedFlatPackageDepPaths[packagePath1].Contains(packagePath2);
        }

        private IEnumerable<string> GetAssetsInPackage(PkgInfo package)
        {
            foreach (var meta in Directory.GetFiles(Path.GetDirectoryName(package.Path), "*.meta", SearchOption.AllDirectories))
            {
                var asset = Path.Combine(Path.GetDirectoryName(meta), Path.GetFileNameWithoutExtension(meta));
                if (File.Exists(asset))
                {
                    yield return asset;
                }
            }
        }

        // From MRTK DependencyGraph Window code
        private const string guidPrefix = "guid: ";
        private const int guidCharacterCount = 32;
        private static readonly string nullGuid = new string('0', guidCharacterCount);
        private readonly string[] assetsWithDependencies =
        {
            ".unity",
            ".prefab",
            ".asset",
            ".mat",
            ".anim",
            ".controller",
            ".playable",
        };

        private readonly string[] assetsWithMetaDependencies =
        {
            ".fbx",
        };

        private IEnumerable<string> GetAssetDeps(string assetPath)
        {
            if (HasAnyExtension(assetPath, assetsWithDependencies))
            {
                return GetDependenciesInFile(assetPath);
            }

            // Some files have dependencies in their meta files.
            if (HasAnyExtension(assetPath, assetsWithMetaDependencies))
            {
                return GetDependenciesInFile(assetPath + ".meta");
            }

            return new string[0]; // none
        }

        private bool HasAnyExtension(string assetPath, string[] targetExtensions)
        {
            return Array.IndexOf(targetExtensions, Path.GetExtension(assetPath)) >= 0;
        }

        private static IEnumerable<string> GetDependenciesInFile(string file)
        {
            var depPaths = new List<string>();

            try
            {
                foreach (var line in File.ReadAllLines(file))
                {
                    var index = line.IndexOf(guidPrefix);

                    if (index > 0)
                    {
                        var guid = line.Substring(index + guidPrefix.Length, guidCharacterCount);


                        if (!string.IsNullOrEmpty(guid) && guid != nullGuid)
                        {
                            var depPath = Path.Combine(AssetDatabase.GUIDToAssetPath(guid)); // normalize the directory separators
                            if (!string.IsNullOrEmpty(depPath))
                                depPaths.Add(depPath);
                        }
                    }
                }
            }
            catch (Exception e)
            {
                Debug.LogException(e);
            }
            return depPaths;
        }

        bool ExportUnityPackages(PkgInfo package)
        {
            try
            {
                if (EditorUtility.DisplayCancelableProgressBar("Exporting", package.Name, 0f))
                {
                    return true; // stop
                }
                try
                {
                    ExportUnityPackage(Path.Combine(package.Version.ToString(), $"{package.Name}.unitypackage"), FindPackagePathsForExport(package));
                }
                catch (Exception e)
                {
                    Debug.LogError(e);
                }

            }
            finally
            {
                EditorUtility.ClearProgressBar();
            }

            return false;
        }

        List<string> FindPackagePathsForExport(PkgInfo package)
        {
            var packageDependencyPaths = new List<string>();
            var queue = new Queue<PkgInfo>();
            queue.Enqueue(package);

            while (queue.Count > 0)
            {
                var pkg = queue.Dequeue();
                if (!packageDependencyPaths.Contains(pkg.Path))
                {
                    packageDependencyPaths.Add(pkg.Path);
                    foreach (var dep in cachedDeps[pkg.Name].deps)
                    {
                        var pkgdep = cachedAllPackages.Find((p) => p.Name == dep.name);
                        if (pkgdep != null)
                        {
                            queue.Enqueue(pkgdep);
                        }
                    }
                }
            }

            return packageDependencyPaths;
        }


        private static string FindUpmPackage(string upmPackage)
        {
            // first look in forked packages
            string path = null;
            if (Directory.Exists($"Packages/{upmPackage}"))
            {
                path = $"Packages/{upmPackage}";
            }

            if (path == null)
            {
                // now search for a package in the package cache (your UPM packages)
                foreach (var upm in Directory.GetDirectories("Library/PackageCache", $"{upmPackage}*", SearchOption.TopDirectoryOnly))
                {
                    path = upm;
                    break;
                }
            }

            if (path == null)
                throw new Exception($"{upmPackage} was not found in Packages or Library/PackageCache");

            return path;
        }

        void ExportUnityPackage(string packageName, IEnumerable<string> upmPackages)
        {
            var packagePath = Path.Combine(Target.ExportFolder, packageName);
            Debug.Log("Exporting package " + packagePath);
            Directory.CreateDirectory(Path.GetDirectoryName(packagePath));
            AssetDatabase.ExportPackage(upmPackages.Select((p) => Path.GetDirectoryName(p)).ToArray(), packagePath, ExportPackageOptions.Recurse);
        }

        void PackageOperation(PkgInfo package, Func<PkgInfo, bool> packageHandler, Action<PkgInfo> beforeAll = null, Action afterComplete = null)
        {
            if (package.Name == AllPackagesName)
            {
                beforeAll?.Invoke(package);
                foreach (var pkg in cachedFilteredPackages)
                {
                    if (pkg.Name != AllPackagesName)
                    {
                        if (packageHandler(pkg))
                            break;
                    }
                }
            }
            else
            {
                packageHandler(package);
            }
            afterComplete?.Invoke();
        }

        void BeforeUpdateAll(PkgInfo allPackage)
        {
            foreach (var pkgInfo in cachedFilteredPackages)
            {
                pkgInfo.Version = allPackage.Version;
                pkgInfo.UnityVersion = allPackage.UnityVersion;
            }
        }

        bool UpdatePackageVersions(PkgInfo package)
        {
            try
            {
                var modified = false;
                if (package.Version.ToString() != package.Json["version"].ToString())
                {
                    package.Json["version"] = package.Version.ToString();
                    modified = true;
                }
                if (package.UnityVersion != package.Json["unity"].ToString())
                {
                    package.Json["unity"] = package.UnityVersion;
                    modified = true;
                }

                if (modified)
                {
                    Debug.Log($"Writing package.json for {package.Name}");
                    File.WriteAllText(package.Path, package.Json.ToString());
                }

                // update dependencies
                foreach (var pkgInfo in cachedAllPackages)
                {
                    modified = false;
                    // update any dependencies on itk packages.
                    var deps = pkgInfo.Json["dependencies"] as JObject;
                    if (deps != null)
                    {
                        foreach (var dep in deps.Properties().Where(p => p.Name == package.Name))
                        {
                            dep.Value = package.Version.ToString();
                            modified = true;
                        }
                    }

                    if (modified)
                    {
                        Debug.Log($"Updating dependencies for {pkgInfo.Name}");
                        File.WriteAllText(pkgInfo.Path, pkgInfo.Json.ToString());
                    }
                }
            }
            catch (Exception e)
            {
                Debug.LogError(e);
            }

            return false;
        }

        bool VerifyNPMVersion()
        {
            var startInfo = new Diag.ProcessStartInfo();
            startInfo.CreateNoWindow = true;
            startInfo.WindowStyle = Diag.ProcessWindowStyle.Hidden;
            startInfo.UseShellExecute = false;
            startInfo.RedirectStandardError = true;
            startInfo.RedirectStandardOutput = true;

            switch (Application.platform)
            {
                case RuntimePlatform.WindowsEditor:
                    startInfo.FileName = "CMD.exe";
                    startInfo.Arguments = "/C npm version";
                    break;
                case RuntimePlatform.OSXEditor:
                    startInfo.FileName = "npm";
                    startInfo.Arguments = "version";
                    break;
            }

            var process = Diag.Process.Start(startInfo);
            process.WaitForExit();
            var goodForDryRun = false;
            try
            {
                var version = JObject.Parse(process.StandardOutput.ReadToEnd());
                var npmVer = SemVersion.Parse((string)version["npm"]);
                goodForDryRun = npmVer.Major >= 6;

                if (!goodForDryRun) EditorUtility.DisplayDialog($"NPM 6+ is required for dry-run",
                                                                 "Please upgrade your npm to use the dry-run feature.",
                                                                 "Sure Thing!",
                                                                 "Nah");
            }
            catch (Exception)
            {
                EditorUtility.DisplayDialog("Failed to verify NPM", "Please ensure you have NPM 6+ in your path (may require reboot after install).", "Gotcha");
                goodForDryRun = false;
            }
            return goodForDryRun;
        }


        async void PublishUPMPackages(List<PkgInfo> packages)
        {
            var dryRunModifier = Target.PublishDryRun ? "[dry run]" : string.Empty;
            var allPackageNames = string.Join("\n", packages.Select((p) => p.Name));
            bool shouldProceed = EditorUtility.DisplayDialog($"Publishing {dryRunModifier} package(s).",
                $"Are you sure you want to {dryRunModifier} publish the following packages?\n\n{allPackageNames}\n\n" +
                "For this to succeed, npm must be setup for the internal package server.",
                "Publish Package(s)",
                "Cancel");
            if (!shouldProceed) return;
            int successCount = 0;
            int errorCount = 0;

            foreach (var pkg in packages)
            {
                var hasError = false;
                bool userCancel = false;
                var startInfo = new Diag.ProcessStartInfo();
                startInfo.CreateNoWindow = true;
                startInfo.WindowStyle = Diag.ProcessWindowStyle.Hidden;
                startInfo.UseShellExecute = false;
                startInfo.RedirectStandardError = true;
                startInfo.RedirectStandardOutput = true;
                startInfo.WorkingDirectory = Path.GetFullPath(Path.GetDirectoryName(pkg.Path));

                switch (Application.platform)
                {
                    case RuntimePlatform.WindowsEditor:
                        startInfo.FileName = "CMD.exe";
                        startInfo.Arguments = "/C npm publish" + GetNPMArguments();
                        break;
                    case RuntimePlatform.OSXEditor:
                        startInfo.FileName = "npm";
                        startInfo.Arguments = "publish" + GetNPMArguments();
                        break;
                }

                try
                {
                    Debug.Log($"Executing command: {startInfo.FileName} {startInfo.Arguments} from {Path.GetDirectoryName(pkg.Path)}");
                    var process = Diag.Process.Start(startInfo);
                    var stdOut = process.StandardOutput.ReadToEndAsync();
                    var stdErr = process.StandardError.ReadToEndAsync();
                    var startTime = Time.realtimeSinceStartup;
                    var timeoutDuration = 90f; // if 90sec aint long enough, you got bigger problems.
                    while (true)
                    {
                        var deltaTime = Time.realtimeSinceStartup - startTime;
                        if (EditorUtility.DisplayCancelableProgressBar("Publishing" + (Target.PublishDryRun ? " (dry run)" : string.Empty), pkg.Path, deltaTime / timeoutDuration))
                        {
                            userCancel = true;
                            process.Kill();
                            break;
                        }

                        if (process.HasExited)
                        {
                            var output = await stdOut;
                            var error = await stdErr;
                            var log = new StringBuilder();
                            var logWarn = new StringBuilder();
                            var logError = new StringBuilder();

                            // npm puts non errors on stdErr, so we have to split it by line
                            foreach (var line in Lines(output).Concat(Lines(error)))
                            {
                                if (line.StartsWith("npm ERR"))
                                    logError.Append(line + Environment.NewLine);
                                else if (line.StartsWith("npm WARN"))
                                    logWarn.Append(line + Environment.NewLine);
                                else
                                    log.Append(line + Environment.NewLine);
                            }

                            if (log.Length > 0)
                            {
                                Debug.Log(log.ToString());
                            }
                            if (logWarn.Length > 0)
                            {
                                Debug.LogWarning(logWarn.ToString());
                            }
                            if (logError.Length > 0)
                            {
                                hasError = true;
                                Debug.LogError(logError.ToString());
                            }
                            break;
                        }

                        if (deltaTime > timeoutDuration)
                        {
                            process.Kill();
                            Debug.LogError("Failed to publish due to timeout.");
                            break;
                        }

                        await Task.Delay(50);
                    }
                }
                finally
                {
                    EditorUtility.ClearProgressBar();
                }

                if (hasError)
                    errorCount++;
                else
                    successCount++;

                if (userCancel) break;

                await Task.Delay(50);
            }

            Debug.Log($"Published {successCount} package(s) with {errorCount} error(s)");
            if (errorCount > 0)
            {
                EditorUtility.DisplayDialog("Publishing Failed", "At least one package failed to publish.  Some packages may have been successfully published. Fix the issue and consider bumping the version before trying again.", "Ok");
            }
        }

        public static string[] Lines(string source)
        {
            return source.Split(new string[] { "\r\n", "\n" }, StringSplitOptions.None);
        }

        private string GetNPMArguments()
        {
            var args = Target.PublishDryRun ? " --dry-run" : string.Empty;
            args += " --registry https://snc-arvrnpm01.thefacebook.com/";
            return args;
        }

        static IEnumerable<string> AllUpmPackagePaths()
        {
            return from pm in AssetDatabase.FindAssets("t: TextAsset")
                   let path = AssetDatabase.GUIDToAssetPath(pm)
                   where Path.GetFileName(path) == "package.json"
                   select path;
        }

        static IEnumerable<(string path, JObject json)> AllUpmPackagesJson()
        {
            foreach (var pkgPath in AllUpmPackagePaths())
            {
                JObject json;
                try
                {
                    json = JObject.Parse(File.ReadAllText(pkgPath));
                }
                catch (Exception)
                {
                    continue;
                }
                yield return (pkgPath, json);
            }
        }

        static Dictionary<string, (string version, List<(string name, string version)> deps)> PackagesToDependencyDictionary()
        {
            var allPackageDeps = new Dictionary<string, (string version, List<(string name, string version)> deps)>();
            foreach (var (path, json) in AllUpmPackagesJson())
            {
                var name = json["name"].ToString();
                var version = json["version"].ToString();

                allPackageDeps[name] = (version, new List<(string, string)>());
                var deps = json["dependencies"] as JObject;
                if (deps != null)
                {
                    foreach (var dep in deps.Properties())
                    {
                        var depName = dep.Name.ToString();
                        var depVersion = dep.Value.ToString();
                        allPackageDeps[name].Item2.Add((depName, depVersion));
                    }
                }
            }
            return allPackageDeps;
        }


        Dictionary<string, List<string>> FlattenAllPackagesPaths()
        {
            var flatPackageDepPaths = new Dictionary<string, List<string>>();
            foreach (var pkg in cachedDeps.Keys)
            {
                var pkgPath = GetPackagePath(pkg);
                if (!string.IsNullOrEmpty(pkgPath))
                {
                    var visited = new List<string>();
                    flatPackageDepPaths[pkgPath] = new List<string>() { pkgPath };
                    GetDependencyPathsRec(pkg, flatPackageDepPaths[pkgPath], visited);
                }
            }
            return flatPackageDepPaths;
        }

        string GetPackagePath(string pkgName)
        {
            var pkgdep = cachedAllPackages.Find((p) => p.Name == pkgName);
            if (pkgdep != null)
            {
                return Path.GetDirectoryName(pkgdep.Path);
            }
            return null;
        }

        private void GetDependencyPathsRec(string pkg, List<string> deps, List<string> visited)
        {
            visited.Add(pkg); // remember this node so we don't visit it again
            foreach (var (dep, version) in cachedDeps[pkg].deps)
            {
                if (!visited.Contains(dep))
                {
                    var depPath = GetPackagePath(dep);
                    if (!string.IsNullOrEmpty(depPath))
                    {
                        deps.Add(depPath);
                        GetDependencyPathsRec(dep, deps, visited);
                    }
                }
            }
        }
    }
}
#endif


[CreateAssetMenu(fileName = "PackageExport", menuName = "Protokit/Package Export")]
public class ExportScriptableObject : ScriptableObject
{
    public string PackagePrefix = "com.your.package.name";
    public string ExportFolder = "Temp/PackageExport";
    public bool PublishDryRun = true;
    public Texture2D PackageIcon;
    public bool ApplyIconToPrefabs = false;
    public bool ApplyIconToScripts = true;
    public List<string> Exclusions = new List<string>();
}
