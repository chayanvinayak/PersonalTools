// (c) Facebook, Inc. and its affiliates. Confidential and proprietary.

using UnityEngine;

namespace Protokit.Browser {

  /// <summary>
  /// Since our ability to store or read arbitrary data from packages on the 
  /// server is limited, we use a workaround where metadata is stored in the
  /// description of a package itself.  Metadata can take the shape of one
  /// of two forms:
  /// 
  /// [[TagName]] 
  /// [[TagName : value]]
  /// </summary>
  public static class PackageMetadataParsing {

    private const string TAG_BEGIN = "[[";
    private const string TAG_END = "]]";
    private const char TAG_SEPARATOR = ':';

    public static void Parse(VersionInfo package) {
      var desc = package.Description;

      while (true) {
        //Search for the first instance of a begin tag.  Can be optimized if needed
        //by specifying a better start index after finding a first tag.
        int startIndex = desc.IndexOf(TAG_BEGIN);
        if (startIndex < 0) {
          break;
        }

        startIndex += TAG_BEGIN.Length;

        int endIndex = desc.IndexOf(TAG_END, startIndex);
        if (endIndex < 0) {
          break;
        }

        string metadata = desc.Substring(startIndex, endIndex - startIndex);
        int tagTerminatorIndex = metadata.IndexOf(TAG_SEPARATOR);
        if (tagTerminatorIndex < 0) {
          Parse(package, metadata.Trim().ToLower());
        } else {
          Parse(package, metadata.Substring(0, tagTerminatorIndex).ToLower().Trim(), metadata.Substring(tagTerminatorIndex + 1).Trim());
        }

        //Remove the metadata from the description for the next pass by simply concatenating
        //the substring before the tag to the substring after the tag.  Trim each side to ensure
        //extra whitespace is removed.
        desc = desc.Substring(0, startIndex - TAG_BEGIN.Length).Trim() +
               desc.Substring(endIndex + TAG_END.Length).Trim();
      }

      package.Description = desc;
    }

    private static void Parse(VersionInfo package, string tag) {
      switch (tag) {
        case "samples":
          package.HasSamples = true;
          break;
        default:
          Debug.LogError($"Package {package.PackageName}@{package.Version} has invalid tag: {tag}");
          break;
      }
    }

    private static void Parse(VersionInfo package, string tag, string argument) {
      switch (tag) {
        case "team":
          package.Team = argument;
          break;
        case "thumbnail":
          package.ThumbnailUrl = argument;
          break;
        case "hero":
          package.HeroImageUrl = argument;
          break;
        default:
          Debug.LogError($"Package {package.PackageName}@{package.Version} has invalid tag: {tag}");
          break;
      }
    }
  }
}
