// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System;
using UnityEngine;
using UnityEngine.Events;

namespace OSIG.Tools.UnityEventDefinitions {

  [Serializable]
  public class BoolUnityEvent : UnityEvent<bool> { }

  [Serializable]
  public class IntUnityEvent : UnityEvent<int> { }

  [Serializable]
  public class FloatUnityEvent : UnityEvent<float> { }

  [Serializable]
  public class Vector2UnityEvent : UnityEvent<Vector2> { }

  [Serializable]
  public class Vector2IntUnityEvent : UnityEvent<Vector2Int> { }

  [Serializable]
  public class Vector3UnityEvent : UnityEvent<Vector3> { }

  [Serializable]
  public class Vector3IntUnityEvent : UnityEvent<Vector3Int> { }

  [Serializable]
  public class Vector4UnityEvent : UnityEvent<Vector4> { }

  [Serializable]
  public class Matrix4x4UnityEvent : UnityEvent<Matrix4x4> { }

  [Serializable]
  public class QuaternionUnityEvent : UnityEvent<Quaternion> { }

  [Serializable]
  public class BoundsUnityEvent : UnityEvent<Bounds> { }

  [Serializable]
  public class RectUnityEvent : UnityEvent<Rect> { }

  [Serializable]
  public class ColorUnityEvent : UnityEvent<Color> { }

  [Serializable]
  public class StringUnityEvent : UnityEvent<string> { }

  [System.Serializable]
  public class KeyCodeUnityEvent : UnityEvent<KeyCode> { }


  [Serializable]
  public class GameObjectUnityEvent : UnityEvent<GameObject> { }

  [Serializable]
  public class ComponentUnityEvent : UnityEvent<Component> { }

  [Serializable]
  public class MaterialUnityEvent : UnityEvent<Material> { }

  [Serializable]
  public class TextureUnityEvent : UnityEvent<Texture> { }

  [Serializable]
  public class Texture2DUnityEvent : UnityEvent<Texture2D> { }

  [Serializable]
  public class SpriteUnityEvent : UnityEvent<Sprite> { }

  [Serializable]
  public class MeshUnityEvent : UnityEvent<Mesh> { }

  [Serializable]
  public class AudioClipUnityEvent : UnityEvent<AudioClip> { }

}
