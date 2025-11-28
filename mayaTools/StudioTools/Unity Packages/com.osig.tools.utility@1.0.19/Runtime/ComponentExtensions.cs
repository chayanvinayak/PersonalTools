// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using UnityEngine;

public static class ComponentExtensions {

  public static T GetOrAddComponent<T>(this GameObject obj) where T : Component {
    T t = obj.GetComponent<T>();
    if (t == null) {
      t = obj.AddComponent<T>();
    }
    return t;
  }

  public static T GetOrAddComponent<T>(this Component component) where T : Component {
    return component.gameObject.GetOrAddComponent<T>();
  }
}
