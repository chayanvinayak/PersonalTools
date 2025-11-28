// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System;
using System.Linq;
using System.Reflection;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Profiling;
#if UNITY_EDITOR
using UnityEditor;
#endif
using UnityObject = UnityEngine.Object;

namespace OSIG.Tools.StateMachines {

  [DisallowMultipleComponent]
  [AddComponentMenu("Prefab Variant Animator", order: 200)]
  public partial class PrefabVariantAnimator : StateMachineDefinitionComponent<PrefabVariantAnimator.VariantData>,
    ISubAssetOwner,
    ICanBakeData {

    [SerializeField]
    private LayerRef _layer = default;
    public LayerRef Layer => _layer;

    [SerializeField]
    private GameObject _basePrefab = null;
    public GameObject BasePrefab => _basePrefab;

    [SerializeField]
    private int _generatedDependencyHash = 0;
    public int GeneratedDependencyHash => _generatedDependencyHash;

    [SerializeField]
    private List<string> _excludedProperties = new List<string>();
    public IReadOnlyList<string> ExcludedProperties => _excludedProperties;

    [Serializable]
    public struct VariantData {
      public GameObject Variant;
      public AnimationClip Keyframe;
    }

    public bool DoesDataNeedBaking {
      get {
        try {
          Profiler.BeginSample("Check Does Prefab Variant Animator Need Backing (Editor only)");
#if UNITY_EDITOR
          if (Application.isEditor) {
            //Check to make sure this asset is not in a read-only package
            if (AssetUtils.IsAssetInReadOnlyPackage(this)) {
              return false;
            }

            return GetDependencyHash() != _generatedDependencyHash;
          } else
#endif
                    {
            return false;
          }
        } finally {
          Profiler.EndSample();
        }
      }
    }

    public IEnumerable<UnityObject> OwnedAssets {
      get {
        return PerStateData.Select(d => d.Keyframe).Where(k => k != null);
      }
    }

    public override void OnMachineCreated(StateMachineDefinition def, StateMachine machine) {
      base.OnMachineCreated(def, machine);

      machine.AddComponent(new PrefabVariantAnimatorComponent(this, def.GetLayerName(_layer)));
    }

    [ContextMenu("Re-Generate Animation Clips")]
    public void BakeData() {
      try {
        Profiler.BeginSample("Bake PrefabVariantAnimator Data (Editor Only)");
#if UNITY_EDITOR
        //Check to make sure this asset is not in a read-only package
        if (AssetUtils.IsAssetInReadOnlyPackage(this)) {
          return;
        }

        if (Application.isEditor) {
          RebuildKeyframes();
        } else
#endif
        {
          Debug.LogError("Cannot call BakeData in a build!");
        }
      } finally {
        Profiler.EndSample();
      }
    }

    protected override void OnValidate() {
      base.OnValidate();

#if UNITY_EDITOR
      if (_basePrefab != null) {
        for (int i = 0; i < PerStateData.Count; i++) {
          var state = PerStateData[i];

          if (state.Variant == null) {
            continue;
          }

          if (!IsDescendantOfBasePrefab(state.Variant)) {
            Debug.LogWarning($"[{PerStateData[i].Variant}] cannot be used in theme [{name}] because it is not a descendant variant of [{_basePrefab}]");
            state.Variant = null;
          }

          PerStateData[i] = state;
        }
      }
#endif
    }

#if UNITY_EDITOR

    private int GetDependencyHash() {
      int hash = 0;
      for (int i = 0; i < PerStateData.Count; i++) {
        var variant = PerStateData[i].Variant;
        if (variant != null) {
          var h = AssetDatabase.GetAssetDependencyHash(AssetDatabase.GetAssetPath(variant));
          hash ^= h.GetHashCode() + 0x3e3779b9 + (hash << 6) + (hash >> 2);
        } else {
          hash ^= 0x3e3779b9 + (hash << 6) + (hash >> 2);
        }

        var keyframe = PerStateData[i].Keyframe;
        if (keyframe != null) {
          hash ^= keyframe.GetHashCode() + 0x3e3779b9 + (hash << 6) + (hash >> 2);
        } else {
          hash ^= 0x3e3779b9 + (hash << 6) + (hash >> 2);
        }
      }
      return hash;
    }

    private bool IsDescendantOfBasePrefab(GameObject variant) {
      while (true) {
        if (variant == _basePrefab) {
          return true;
        }

        if (PrefabUtility.GetPrefabAssetType(variant) != PrefabAssetType.Variant) {
          return false;
        }

        variant = PrefabUtility.GetCorrespondingObjectFromSource(variant);
      }
    }

    /// <summary>
    /// Lists all prefabs including the variant and up to but NOT including the BasePrefab
    /// </summary>
    private List<GameObject> GetAncestorPrefabs(GameObject variant) {
      List<GameObject> ancestors = new List<GameObject>();

      while (true) {
        if (variant == _basePrefab) {
          return ancestors;
        }

        ancestors.Add(variant);
        variant = PrefabUtility.GetCorrespondingObjectFromSource(variant);
      }
    }

    private List<GameObject> GetAllPrefabs() {
      return PerStateData.Select(s => s.Variant).
                          Where(v => v != null).
                          SelectMany(v => GetAncestorPrefabs(v)).
                          Distinct().
                          ToList();
    }

    public void CalculateAllBindings(out List<EditorCurveBinding> allBindings, out List<PropertyModification> unboundModifications) {
      var allBindingPaths = new HashSet<string>();

      allBindings = new List<EditorCurveBinding>();
      unboundModifications = new List<PropertyModification>();

      var allPrefabs = GetAllPrefabs();

      foreach (var prefab in allPrefabs) {
        var parentPrefab = PrefabUtility.GetCorrespondingObjectFromSource(prefab);

        foreach (var modification in PrefabUtility.GetPropertyModifications(prefab)) {
          //This can happen if the prefab had modifications for an object, but then the base
          //prefab deleted the base object.  The modifications stick around but have a null
          //target.  We don't care about these kinds of modifications and so we just skip them
          if (modification.target == null) {
            continue;
          }

          GameObject modifiedGameObject;
          if (modification.target is GameObject) {
            modifiedGameObject = modification.target as GameObject;
          } else if (modification.target is Component) {
            modifiedGameObject = (modification.target as Component).gameObject;
          } else {
            Debug.LogError($"Unexpected modification target {modification.target} for property {modification.propertyPath} in prefab {prefab}");
            continue;
          }

          //Check to see if any neighboring components suppress this modification
          bool isSuppressed = modifiedGameObject.GetComponents<MonoBehaviour>().
                                                 SelectMany(mb => mb.GetType().GetCustomAttributes<SuppressVariantAnimationAttribute>()).
                                                 Where(attr => attr.ComponentType.IsAssignableFrom(modification.target.GetType())).
                                                 Any(attr => attr.PropertyPath == modification.propertyPath);

          if (isSuppressed) {
            continue;
          }

          var availableBindings = AnimationUtility.GetAnimatableBindings(modifiedGameObject, parentPrefab);

          EditorCurveBinding matchedBinding = default;
          bool didMatch = false;
          foreach (var binding in availableBindings) {
            if (binding.propertyName == modification.propertyPath &&
                binding.type == modification.target.GetType()) {
              matchedBinding = binding;
              didMatch = true;
              break;
            }
          }

          if (!didMatch) {
            unboundModifications.Add(modification);
            continue;
          }

          string path = matchedBinding.path + matchedBinding.propertyName + matchedBinding.type.FullName;
          if (!allBindingPaths.Contains(path)) {
            allBindings.Add(matchedBinding);
            allBindingPaths.Add(path);
          }
        }
      }

      //Remove binding if variants don't actually have any changes compared to base prefab
      for (int i = allBindings.Count - 1; i >= 0; i--) {
        var binding = allBindings[i];

        object GetPrefabValue(GameObject prefab) {
          if (binding.isPPtrCurve) {
            AnimationUtility.GetObjectReferenceValue(prefab, binding, out UnityObject data);
            return data;
          } else {
            AnimationUtility.GetFloatValue(prefab, binding, out float data);
            return data;
          }
        }

        object defaultValue = GetPrefabValue(_basePrefab);

        bool anyDifferent = false;
        foreach (var prefab in allPrefabs) {
          var prefabValue = GetPrefabValue(prefab);
          if (!object.Equals(prefabValue, defaultValue)) {
            anyDifferent = true;
            break;
          }
        }

        if (!anyDifferent) {
          allBindings.RemoveAt(i);
          allBindingPaths.Remove(binding.path);
        }
      }
    }

    private void RebuildKeyframes() {
      if (_basePrefab == null) {
        return;
      }

      var keyframePool = new Queue<AnimationClip>();
      var keyframeVariants = new HashSet<GameObject>();

      for (int i = 0; i < PerStateData.Count; i++) {
        var state = PerStateData[i];

        var variant = state.Variant;
        if (variant == null) {
          variant = _basePrefab;
        }
        keyframeVariants.Add(variant);

        if (state.Keyframe != null && !keyframePool.Contains(state.Keyframe)) {
          state.Keyframe.ClearCurves();
          keyframePool.Enqueue(state.Keyframe);
        }
      }

      CalculateAllBindings(out List<EditorCurveBinding> allBindings, out _);

      // Maps from prefab to keyframe
      var keyframeMap = new Dictionary<GameObject, AnimationClip>();
      foreach (var variant in keyframeVariants) {
        AnimationClip keyframe;
        if (keyframePool.Count == 0) {
          keyframe = new AnimationClip();
          AssetDatabase.AddObjectToAsset(keyframe, this);
        } else {
          keyframe = keyframePool.Dequeue();
        }

        if (variant == _basePrefab) {
          keyframe.name = "Default Keyframe";
        } else {
          keyframe.name = variant.name + " Keyframe";
        }

        keyframeMap[variant] = keyframe;

        foreach (var binding in allBindings) {
          if (binding.isPPtrCurve) {
            AnimationUtility.GetObjectReferenceValue(variant, binding, out UnityObject data);
            AnimationUtility.SetObjectReferenceCurve(keyframe, binding, new ObjectReferenceKeyframe[] {
                            new ObjectReferenceKeyframe() { time = 0.0f, value = data} ,
                            new ObjectReferenceKeyframe() { time = 1.0f, value = data } });
          } else {
            AnimationUtility.GetFloatValue(variant, binding, out float data);
            AnimationUtility.SetEditorCurve(keyframe, binding, new AnimationCurve(new Keyframe(0.0f, data), new Keyframe(1.0f, data)));
          }
        }
      }

      while (keyframePool.Count > 0) {
        DestroyImmediate(keyframePool.Dequeue(), allowDestroyingAssets: true);
      }

      for (int i = 0; i < PerStateData.Count; i++) {
        var state = PerStateData[i];

        if (state.Variant == null) {
          state.Keyframe = keyframeMap[_basePrefab];
        } else {
          state.Keyframe = keyframeMap[state.Variant];
        }

        PerStateData[i] = state;
      }

      _generatedDependencyHash = GetDependencyHash();

      AssetDatabase.SaveAssets();
    }
#endif
  }
}
