// (c) Facebook, Inc. and its affiliates. Confidential and proprietary.

using System;
using System.IO;
using System.Linq;
using UnityEngine;
using UnityEngine.Assertions;
using UnityEditor;
using UPackageInfo = UnityEditor.PackageManager.PackageInfo;

namespace Protokit.Browser {

  [Serializable]
  public class VersionInfo {
    public string Version;
    public string Title;
    public string PackageName;

    public GUIContent TitleContent;
    public string Description;
    public long DatePublishedTicks;
    public string[] Keywords;
    public string Category;
    public string Team;
    public string Author;
    public bool IsVerified;

    public string ThumbnailUrl;
    public string HeroImageUrl;
    public PackageDependency[] Dependencies;
    public float Popularity;

    public bool HasSamples;
    public SampleData[] Samples;

    public bool HasPublishDate => DatePublishedTicks != 0;
    public DateTime DatePublished {
      get {
        return new DateTime(DatePublishedTicks, DateTimeKind.Utc);
      }
      set {
        DatePublishedTicks = value.ToUniversalTime().Ticks;
      }
    }

    public VersionInfo(UPackageInfo info) {
      //Backfill right at the start, so that newer info overwrites backfill
      PackageMetadataBackfill.Backfill(this, info);

      Version = info.version;
      Description = info.description;
      PackageName = info.name;

      if (info.datePublished.HasValue) {
        DatePublished = info.datePublished.Value;
      } else {
        DatePublishedTicks = 0;
      }

      Keywords = info.keywords;
      Category = info.category;
      Team = "";
      Author = info.author.name;
      IsVerified = PackageMetadataVerification.IsVerified(info);
      ThumbnailUrl = "";//TODO
      HeroImageUrl = "";//TODO
      Dependencies = info.dependencies.Select(d => new PackageDependency() { Name = d.name, Version = d.version }).ToArray();
      Popularity = info.description.Length; //TODO

      int endBrackedIndex = info.displayName.IndexOf(']');
      if (endBrackedIndex >= 0) {
        string prefix = info.displayName.Substring(0, endBrackedIndex).Trim('[').Trim(']');
        Title = prefix + " " + info.displayName.Substring(endBrackedIndex + 1).Trim();
      } else {
        Title = info.displayName;
      }
      TitleContent = new GUIContent(Title);

      if (!string.IsNullOrEmpty(info.resolvedPath)) {
        string path = Path.Combine(info.resolvedPath, "package.json");
        if (File.Exists(path)) {
          var packageJson = JsonUtility.FromJson<SampleDataPackageJson>(File.ReadAllText(path));
          if (packageJson.samples != null && packageJson.samples.Length != 0) {
            HasSamples = true;
            Samples = packageJson.samples.Where(s => s.path != null).ToArray();

            for (int i = 0; i < Samples.Length; i++) {
              var sample = Samples[i];
              sample.resolvedSourcePath = Path.Combine(info.resolvedPath, sample.path);
              sample.packageTitle = Title;
              sample.packageVersion = Version;
              Samples[i] = sample;
            }
          }
        }
      }

      //After everything, parse metadata.  Metadata in package.json always 
      //overwrites any inferred data from any above logic
      PackageMetadataParsing.Parse(this);
    }


    [Serializable]
    private struct SampleDataPackageJson {
      public SampleData[] samples;

      public SampleDataPackageJson(SampleData[] samples) {
        this.samples = samples;
      }
    }

    [Serializable]
    public struct SampleData {
      public string displayName;
      public string description;
      public string path;

      public string resolvedSourcePath;
      public string packageTitle;
      public string packageVersion;

      public void Import() {
        //We create the directory from scratch each time to make sure it has properties we desire:
        //  Path is in project Assets folder - Always starts with Application.dataPath, which points directly to Assets folder
        string destinationDirectory = Path.Combine(Application.dataPath, "Samples", packageTitle, packageVersion, displayName);

        Assert.IsFalse(destinationDirectory.Contains(".."), "Target path should not contain ..");

        Directory.CreateDirectory(destinationDirectory);

        //Make sure to delete all files before importing
        foreach (var file in Directory.GetFiles(destinationDirectory, "", SearchOption.AllDirectories)) {
          File.Delete(file);
        }

        CopyFilesRecursively(new DirectoryInfo(resolvedSourcePath), new DirectoryInfo(destinationDirectory));

        //Remember to refresh database so that files show up!
        AssetDatabase.Refresh();
      }

      private static void CopyFilesRecursively(DirectoryInfo source, DirectoryInfo target) {
        foreach (DirectoryInfo dir in source.GetDirectories()) {
          CopyFilesRecursively(dir, target.CreateSubdirectory(dir.Name));
        }

        foreach (FileInfo file in source.GetFiles()) {
          file.CopyTo(Path.Combine(target.FullName, file.Name), overwrite: true);
        }
      }
    }
  }
}
