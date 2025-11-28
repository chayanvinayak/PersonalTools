using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Linq;
using UnityEditor;
using UnityEngine;

namespace ITK
{
    // To use this class you need to do the following steps
    // 1) Include the EditModeDependHelper boilerplate in your class (copy paste it verbatim form another usage)
    // 2) Implement ISerializationCallbackReceiver and IHaveEditModeDependHelper
    // 3) use DependHelper.InjectAll(this); instead of Depend.InjectAll
    // 4) wrap every method that uses DependHelper or any Depend property in "lock(DependHelper) { DependHelper.Flush() ...}"
    [Serializable, HideInInspector]
    public class EditModeDependHelper
    {
#if UNITY_EDITOR
        [SerializeField] bool hasInjected = false;
        [SerializeField] bool assemblyReloading = false;
        [SerializeField] string[] preInjectKeys;
        [SerializeField] UnityEngine.Object[] preInjectValues;
        [SerializeField] string[] currentKeys;
        [SerializeField] UnityEngine.Object[] currentValues;
#endif

        public void InjectAwake(Component target)
        {
            // This can be true (expected/ignorable) if the helper was serialized & persisted to asset
            // if (hasInjected) {}

            // save the pre-injected values so they can be restored
            // before serializing otherwise the ExecuteInEditMode/ExecuteAlways
            // will cause explicit values to be serialized
#if UNITY_EDITOR
            (preInjectKeys, preInjectValues) = DictionaryToArrays(Depend.Stash(target));
#endif
            Depend.InjectAwake(target);

#if UNITY_EDITOR
            (currentKeys, currentValues) = DictionaryToArrays(Depend.Stash(target)); // we may have serialized old current-values, this ensures they're reset after awake.
            hasInjected = true;
#endif
        }
        public void InjectStart(Component target)
        {
            // Nothing to do here currently, but we wrap it to stay consistent
            Flush(target);
            Depend.InjectStart(target);
        }

        [Conditional("UNITY_EDITOR")]
        public void Flush(Component target)
        {
#if UNITY_EDITOR
            if (!hasInjected) InjectAwake(target); // this is needed because unity reverting in the inspector will cause the serialized prefab (not injected) to stomp over this object
            if (target && hasInjected && !assemblyReloading)
            {
                Depend.Restore(target, ArraysToDictionary(currentKeys, currentValues)); // will no-op if null
                currentKeys = null;
                currentValues = null;
            }
#endif
        }

        // Everything below here shouldn't be called outside the editor
#if UNITY_EDITOR
        public void OnAfterDeserialize(Component target)
        {
            //Flush(target); - don't bother flushing, the next access will handle it
            // don't technically need this, but useful for debugging this delicate flower.
        }

        public bool OnBeforeSerialize(Component target)
        {
            // unfortunately Unity doesn't provide a callback OnAfterSerialize
            // so we have no way to restore the 'currentValues' via everyone agreeing to
            // calling Flush manually before using any Depend.
            if (assemblyReloading)
            {
                return false; // already did this in OnBeforeAssemblyReload
            }

            Flush(target);

            if (hasInjected) // only stash before serializing if we've already injected, otherwise you can end up stomping over a future  injection
            {
                var d = Depend.Stash(target);
                (currentKeys, currentValues) = DictionaryToArrays(d);
            }
            if (!Depend.Restore(target, ArraysToDictionary(preInjectKeys, preInjectValues))) // will no-op if null
            {
                // This can happen if the type has changed, try to transfer over whatever we can, otherwise take current values
                if (currentKeys == null)
                {
                    UnityEngine.Debug.Log("Failed to restore.", target);
                    preInjectKeys = null;
                    preInjectValues = null;
                    hasInjected = false;
                }
                else
                {
                    UnityEngine.Debug.Log("Type change detected - recovering.", target);

                    /*
                    UnityEngine.Debug.Log("SANITY CHECK PRE-INJECT VALUES:");
                    UnityEngine.Debug.Log(string.Join(", ", preInjectKeys));
                    UnityEngine.Debug.Log(string.Join(", ", preInjectValues.Select((v) => v == null ? "null" : v.GetType().ToString())));
                    UnityEngine.Debug.Log("SANITY CHECK CURRENT VALUES:");
                    UnityEngine.Debug.Log(string.Join(", ", currentKeys));
                    UnityEngine.Debug.Log(string.Join(", ", currentValues.Select((v) => v == null ? "null" : v.GetType().ToString())));
                    */

                    var newPreInjectKeys = currentKeys.ToArray();
                    var newPreInjectValues = currentValues.ToArray();
                    if (newPreInjectKeys.Length != newPreInjectValues.Length)
                        UnityEngine.Debug.LogWarning("Restore incountered currupt values.", target);

                    // attempt to copy over the old pre-inject value.  otherwise use the current value.
                    for (var i = 0; i < newPreInjectKeys.Length; ++i)
                    {
                        try
                        {
                            var key = newPreInjectKeys[i];
                            var oldKeyIndex = Array.IndexOf(preInjectKeys, key);

                            if (oldKeyIndex >= 0)
                            {
                                var oldValue = preInjectValues[oldKeyIndex];
                                //string displayType = oldValue == null ? "null" : oldValue.GetType().ToString();
                                //UnityEngine.Debug.Log($"Found old pre-inject value: {key}=>{displayType}");
                                newPreInjectValues[i] = oldValue;  // transfer over the matched pre-inject value
                            }
                            else
                            {
                                //string displayType = newPreInjectValues[i] == null ? "null" : newPreInjectValues[i].GetType().ToString();
                                //UnityEngine.Debug.Log($"Missing pre-inject value, using current value: {key}=>{displayType}");
                            }
                        }
                        catch (Exception e)
                        {
                            UnityEngine.Debug.LogWarning($"Restore failed on field: {newPreInjectKeys[i]} with {e}", target);
                        }
                    }

                    preInjectKeys = newPreInjectKeys;
                    preInjectValues = newPreInjectValues;
                    if (!Depend.Restore(target, ArraysToDictionary(preInjectKeys, preInjectValues)))
                    {
                        // It's not clear how, but it seems pre-inject keys and values can become out of sync.  Maybe race condition somewhere?
                        // For now we will just try to restore back to a sane state...
                        UnityEngine.Debug.LogWarning("Failed to recover, attempting to heal.", target);

                        var oldPreDict = ArraysToDictionary(preInjectKeys, preInjectValues);
                        var newPreDict = new Dictionary<string, UnityEngine.Object>();
                        Depend.ProcessDependFields(target, (field, _) =>
                        {
                            try
                            {
                                if (Depend.IsObject(field.FieldType))
                                {
                                    if (!oldPreDict.ContainsKey(field.Name))
                                    {
                                        if (oldPreDict[field.Name] == null)
                                            newPreDict[field.Name] = null;
                                        else if (oldPreDict[field.Name].GetType() == field.FieldType)
                                            newPreDict[field.Name] = oldPreDict[field.Name];
                                        else
                                            newPreDict[field.Name] = null;
                                    }
                                    else
                                    {
                                        newPreDict[field.Name] = null;
                                    }
                                }
                            }
                            catch (Exception e)
                            {
                                UnityEngine.Debug.LogWarning($"Healing failed for {field.Name} on {target} - {e}", target);
                            }
                        });

                        (preInjectKeys, preInjectValues) = DictionaryToArrays(newPreDict);

                        //UnityEngine.Debug.Log("SANITY CHECK HEALED PRE-INJECT VALUES:");
                        //UnityEngine.Debug.Log(string.Join(", ", preInjectKeys));
                        //UnityEngine.Debug.Log(string.Join(", ", preInjectValues.Select((v) => v == null ? "null" : v.GetType().ToString())));

                        if (!Depend.Restore(target, ArraysToDictionary(preInjectKeys, preInjectValues)))
                        {
                            UnityEngine.Debug.LogWarning("Failed to heal, giving up.", target);
                        }
                        else
                        {
                            UnityEngine.Debug.LogWarning($"Healing successfull, please verify integrety of {target}", target);
                            return true; // TODO: do we need to force SavePrefabAsset?  Seems to only go away after it's forced to save it back to the asset
                        }
                    }
                    else
                    {
                        UnityEngine.Debug.Log("Recovery successfull.", target);
                        return true;
                    }
                }
            }
            return false;
        }

        public void OnBeforeAssemblyReload(Component target)
        {
            OnBeforeSerialize(target); // we need to flush to a serialized state now, because by the time OnBeforeSerialize is called next, some of the references may be destroyed already.
            assemblyReloading = true; // we need to track this so we can avoid capturing the current values in a broken state.
        }

        public void OnAfterAssemblyReload(Component target)
        {
            assemblyReloading = false;
        }

        public void OnDestroy(Component target)
        {
            // Apparently Unity will re-use instances of class in some sort of pooling mechanism.
            // we need to reset the state to avoid it being applied to another component instance.
            hasInjected = false;
            assemblyReloading = false;
            preInjectKeys = null;
            preInjectValues = null;
            currentKeys = null;
            currentValues = null;
        }

        internal int SetSerializedValue(Component target, string key, UnityEngine.Object value)
        {
            if (preInjectValues != null)
            {
                var dict = ArraysToDictionary(preInjectKeys, preInjectValues);
                dict[key] = value;
                (preInjectKeys, preInjectValues) = DictionaryToArrays(dict);
                return Array.IndexOf(dict.Keys.ToArray(), key);
            }
            return -1;
        }

        (string[] keys, UnityEngine.Object[] values) DictionaryToArrays(Dictionary<string, UnityEngine.Object> dict)
        {
            return (dict?.Keys.ToArray(), dict?.Values.ToArray());
        }

        Dictionary<string, UnityEngine.Object> ArraysToDictionary(string[] keys, UnityEngine.Object[] values)
        {
            var dict = keys == null || keys.Length == 0 ? null : new Dictionary<string, UnityEngine.Object>();
            if (dict != null)
            {
                for (int i = 0; i < keys.Length; ++i)
                {
                    dict[keys[i]] = values[i];
                }
            }
            return dict;
        }
#endif
    }
}
