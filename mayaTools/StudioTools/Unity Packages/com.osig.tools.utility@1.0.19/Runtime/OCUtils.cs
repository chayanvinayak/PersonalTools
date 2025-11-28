// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using UnityEngine;
using System.Reflection;

public static class OCUtils {

  public static FieldInfo[] GetPublicFields(Object obj) {
    FieldInfo[] fields = obj.GetType().GetFields();
    return fields;
  }

  public static PropertyInfo[] GetPublicProperties(Object obj) {
    PropertyInfo[] properties = obj.GetType().GetProperties();
    return properties;
  }

  //TODO: T86025612 Deprecate this method and replace with something
  //      more robust, and more obvious.
  public static string ConvertToType(System.Type t, object value) {
    // TODO: needs to be extended with more types.
    switch (t) {
      case System.Type _ when t == typeof(System.String):
        return $"\"{value}\"";
      case System.Type _ when t == typeof(System.Single):
        return $"{value}f";
      case System.Type _ when t == typeof(System.Boolean):
        return $"{((string)value).ToLower()}";
      case System.Type _ when t == typeof(UnityEngine.Color):
        Color v;
        ColorUtility.TryParseHtmlString((string)value, out v);
        return $"new Color({v.r}f, {v.g}f, {v.b}f, {v.a}f)";
      case System.Type _ when t == typeof(UnityEngine.Texture2D):
        // texture is not serializable. need to assign from inspector
        return "null";
    }
    return value.ToString();
  }
}
