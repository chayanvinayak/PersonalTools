using System;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using UnityEngine;
using UnityEngine.SceneManagement;

// we use reflection, so don't let IL2CPP strip this assembly
[assembly: UnityEngine.Scripting.Preserve]

namespace ITK
{
    public interface IProvide<T>
    {
        T Provide();
    }

    public interface IHaveEditModeDependHelper
    {
        EditModeDependHelper DependHelper { get; }
    }

    public interface ISupportDependCaching
    {
        // just a tag
    }

    [Flags]
    public enum DependFlags
    {
        None = 0,
        Optional = 1 << 0, // if not found, return null without throwing
        Create = 1 << 1, // if not found, create
        Sibling = 1 << 2, // look on sibling components on the target game object
        Parent = 1 << 3, // look in parent
        Ancestor = 1 << 4, // look in parent chain (not including siblings)
        Children = 1 << 5, // look in direct children
        Descendant = 1 << 6, // look in descendants (not including siblings)
        Scene = 1 << 7, // look in scene
        ProvidedSibling = 1 << 8, // look for providers on siblings
        ProvidedParent = 1 << 9, // look for providers on parent
        ProvidedAncestor = 1 << 10, // look for providers on ancestors (not including siblings)
        ProvidedChildren = 1 << 11, // look for providers direct children
        ProvidedDescendant = 1 << 12, // look for providers on descendants (not including siblings)
        ProvidedScene = 1 << 13, // look for providers in the scene
        Default = 1 << 14, // will be DefaultComponent or DefaultProvided depending on the type

        SiblingGameObject = 1 << 15, // look on sibling game objects components
        ProvidedSiblingGameObject = 1 << 16, // look for providers on sibling game objects components

        DefaultComponent = Sibling | Ancestor | Scene,
        DefaultProvided = ProvidedSibling | ProvidedAncestor | ProvidedScene,
    }

    public enum DependReason
    {
        FromExplicit,
        FromCache,
        FromSibling,
        FromSiblingProvider,
        FromParent,
        FromParentProvider,
        FromAncestor,
        FromAncestorProvider,
        FromChildren,
        FromChildrenProvider,
        FromDescendant,
        FromDescendantProvider,
        FromScene,
        FromSceneProvider,
        FromCreation,
        FromSiblingGameObject,
        FromSiblingGameObjectProvider,
        NotFound,
        ResolveAfterCircular,
        ResolveAfterFailure,
        FilterNotFound,
    }

    public struct DependCounters
    {
        public int FromExplicit;
        public int FromCache;
        public int FromSibling;
        public int FromSiblingProvider;
        public int FromParent;
        public int FromParentProvider;
        public int FromAncestor;
        public int FromAncestorProvider;
        public int FromChildren;
        public int FromChildrenProvider;
        public int FromSiblingGameObject;
        public int FromSiblingGameObjectProvider;
        public int FromDescendant;
        public int FromDescendantProvider;
        public int FromScene;
        public int FromSceneProvider;
        public int FromCreation;
        public int NotFound;
        public int ResolveAfterCircular;
        public int ResolveAfterFailure;
        public int FilterNotFound;
    }

    public static class Depend
    {
        const BindingFlags DependBindingFlags = BindingFlags.FlattenHierarchy | BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic;
        const BindingFlags FilterBindingFlags = BindingFlags.FlattenHierarchy | BindingFlags.Instance | BindingFlags.Static | BindingFlags.Public | BindingFlags.NonPublic;
        const BindingFlags WithReasonBindingFlags = BindingFlags.NonPublic | BindingFlags.Static;
        const BindingFlags WithOutReasonBindingFlags = BindingFlags.Public | BindingFlags.Static;

        const DependFlags ExpensiveFlags = DependFlags.Descendant | DependFlags.Scene |
                                           DependFlags.ProvidedDescendant | DependFlags.ProvidedScene;

        static Dictionary<Type, Component> cache = new Dictionary<Type, Component>();
        public static DependCounters Counters;
        public static bool EnableDebugLogging = false;
        public static bool OnlyLogExpensiveSearches = true;

        private static bool ShouldLogReason(DependReason reason, DependFlags flags)
        {
            return EnableDebugLogging && (!OnlyLogExpensiveSearches || reason >= DependReason.FromDescendant && (reason != DependReason.NotFound || (flags & ExpensiveFlags) != 0));
        }

        public static T OnComponent<T>(Component target, string fieldName, T explicitValue, DependFlags flags = DependFlags.DefaultComponent, Func<T, bool> filter = null) where T : Component
        {
            var (value, reason, reasonInfo) = OnComponentWithReason(target, fieldName, explicitValue, flags, filter);
            if (reason == DependReason.FromCreation)
            {
                value = target.gameObject.AddComponent<T>();
            }
            RecordCounterForReason(reason);
            ThrowIfFailure(target, flags, reason, reasonInfo);
            if (ShouldLogReason(reason, flags))
            {
                Debug.Log($"Depend.OnComponent for {target}.{fieldName} resulted in {reason} with flags {flags}.");
            }
            return value;
        }

        public static T OnInterface<T>(Component target, string fieldName, T explicitValue, DependFlags flags = DependFlags.DefaultComponent, Func<T, bool> filter = null) where T : class
        {
            var (value, reason, reasonInfo) = OnInterfaceWithReason(target, fieldName, explicitValue, flags, filter);
            RecordCounterForReason(reason);
            ThrowIfFailure(target, flags, reason, reasonInfo);
            if (ShouldLogReason(reason, flags))
            {
                Debug.Log($"Depend.OnInterface for {target}.{fieldName} resulted in {reason} with flags {flags}.");
            }
            return value;
        }

        public static T OnProvidedObject<T>(Component target, string fieldName, T explicitValue, DependFlags flags = DependFlags.DefaultProvided, Func<T, bool> filter = null) where T : UnityEngine.Object
        {
            var (value, reason, reasonInfo) = OnProvidedObjectWithReason(target, fieldName, explicitValue, flags, filter);
            if (reason == DependReason.FromCreation && typeof(T).IsSubclassOf(typeof(ScriptableObject)))
            {
                value = ScriptableObject.CreateInstance(typeof(T)) as T;
            }
            RecordCounterForReason(reason);
            ThrowIfFailure(target, flags, reason, reasonInfo);
            if (ShouldLogReason(reason, flags))
            {
                Debug.Log($"Depend.OnProvidedObject for {target}.{fieldName} resulted in {reason} with flags {flags}.");
            }
            return value;
        }

        public static T OnProvided<T>(Component target, string fieldName, DependFlags flags = DependFlags.DefaultProvided, Func<T, bool> filter = null)
        {
            var (value, reason, reasonInfo) = OnProvidedWithReason(target, fieldName, flags, filter);
            RecordCounterForReason(reason);
            ThrowIfFailure(target, flags, reason, reasonInfo);
            if (ShouldLogReason(reason, flags))
            {
                Debug.Log($"Depend.OnProvided for {target}.{fieldName} resulted in {reason} with flags {flags}.");
            }
            return value;
        }

        static void RecordCounterForReason(DependReason reason)
        {
            switch (reason)
            {
                case DependReason.FromExplicit:
                    Counters.FromExplicit++;
                    break;
                case DependReason.FromCache:
                    Counters.FromCache++;
                    break;
                case DependReason.FromSibling:
                    Counters.FromSibling++;
                    break;
                case DependReason.FromSiblingProvider:
                    Counters.FromSiblingProvider++;
                    break;
                case DependReason.FromParent:
                    Counters.FromParent++;
                    break;
                case DependReason.FromParentProvider:
                    Counters.FromParentProvider++;
                    break;
                case DependReason.FromAncestor:
                    Counters.FromAncestor++;
                    break;
                case DependReason.FromAncestorProvider:
                    Counters.FromAncestorProvider++;
                    break;
                case DependReason.FromChildren:
                    Counters.FromChildren++;
                    break;
                case DependReason.FromChildrenProvider:
                    Counters.FromChildrenProvider++;
                    break;
                case DependReason.FromDescendant:
                    Counters.FromDescendant++;
                    break;
                case DependReason.FromDescendantProvider:
                    Counters.FromDescendantProvider++;
                    break;
                case DependReason.FromScene:
                    Counters.FromScene++;
                    break;
                case DependReason.FromSceneProvider:
                    Counters.FromSceneProvider++;
                    break;
                case DependReason.FromCreation:
                    Counters.FromCreation++;
                    break;
                case DependReason.NotFound:
                    Counters.NotFound++;
                    break;
                case DependReason.ResolveAfterCircular:
                    Counters.ResolveAfterCircular++;
                    break;
                case DependReason.ResolveAfterFailure:
                    Counters.ResolveAfterFailure++;
                    break;
                case DependReason.FilterNotFound:
                    Counters.FilterNotFound++;
                    break;
            }
        }

        public static void ClearCounters()
        {
            Counters = new DependCounters();
        }

        public static void ClearCache()
        {
            cache.Clear();
        }

        public static void LogCounters()
        {
            Debug.Log($"FromExplicit: {Counters.FromExplicit}");
            Debug.Log($"FromCache: {Counters.FromCache}");
            Debug.Log($"FromSibling: {Counters.FromSibling}");
            Debug.Log($"FromSiblingProvider: {Counters.FromSiblingProvider}");
            Debug.Log($"FromParent: {Counters.FromParent}");
            Debug.Log($"FromParentProvider: {Counters.FromParentProvider}");
            Debug.Log($"FromAncestor: {Counters.FromAncestor}");
            Debug.Log($"FromAncestorProvider: {Counters.FromAncestorProvider}");
            Debug.Log($"FromChildren: {Counters.FromChildren}");
            Debug.Log($"FromChildrenProvider: {Counters.FromChildrenProvider}");
            Debug.Log($"FromDescendant: {Counters.FromDescendant}");
            Debug.Log($"FromDescendantProvider: {Counters.FromDescendantProvider}");
            Debug.Log($"FromScene: {Counters.FromScene}");
            Debug.Log($"FromSceneProvider: {Counters.FromSceneProvider}");
            Debug.Log($"FromCreation: {Counters.FromCreation}");
            Debug.Log($"NotFound: {Counters.NotFound}");
            Debug.Log($"ResolveAfterCircular: {Counters.ResolveAfterCircular}");
            Debug.Log($"ResolveAfterFailure: {Counters.ResolveAfterFailure}");
            Debug.Log($"FilterNotFound: {Counters.FilterNotFound}");
        }

        public static void InjectAwake(Component target)
        {
            InjectAll(target, true);
        }

        public static void InjectStart(Component target)
        {
            InjectAll(target, false);
        }

        static void InjectAll(Component target, bool allowUnresolved)
        {
            // Fields need to be optional when a component is exeuted in edit mode so they don't blow up when not found
            var additionalDependFlags = !Application.isPlaying &&
                                        (target.GetType().GetCustomAttribute<ExecuteInEditMode>() != null ||
                                         target.GetType().GetCustomAttribute<ExecuteAlways>() != null) ? DependFlags.Optional : DependFlags.None;

            ProcessDependFields(target, (field, dependAttrib) =>
            {
                if (!Application.isPlaying && (dependAttrib.Flags & DependFlags.Create) != 0)
                {
                    dependAttrib.Flags &= ~DependFlags.Create; // remove the flag since we're in the editor
                }
                dependAttrib.Flags |= additionalDependFlags;
                object fieldValue = null;
                if (allowUnresolved)
                {
                    // will be null if not resolved
                    (fieldValue, _, _) = EvaluateDependWithReason(target, field, dependAttrib);
                    // ensure we don't try to set a value type to null due to error
                    if (fieldValue == null && field.FieldType.IsValueType)
                        fieldValue = Activator.CreateInstance(field.FieldType);

                }
                else
                {
                    // will throw if not resolved
                    fieldValue = EvaluateDependValue(target, field, dependAttrib);
                }
                field.SetValue(target, fieldValue);
            });
        }

        public static Dictionary<string, UnityEngine.Object> Stash(Component target)
        {
            var stash = new Dictionary<string, UnityEngine.Object>();
            ProcessDependFields(target, (field, dependAttrib) =>
            {
                if (IsObject(field.FieldType))
                {
                    var value = field.GetValue(target) as UnityEngine.Object;
                    stash[field.Name] = field.GetValue(target) as UnityEngine.Object;
                }
            });
            return stash;
        }

        public static bool Restore(Component target, Dictionary<string, UnityEngine.Object> stash)
        {
            bool success = true;
            if (stash != null)
            {
                ProcessDependFields(target, (field, dependAttrib) =>
                {
                    try
                    {
                        if (IsObject(field.FieldType))
                        {
                            if (!stash.ContainsKey(field.Name))
                            {
                                // not considered a failure - we may have just added a property
                                //Debug.LogWarning($"Depend.Restore missing key {field.Name}");
                            }
                            else
                            {
                                var value = stash[field.Name];
                                field.SetValue(target, value == null ? null : value);  // must convert to real null or else setting the value with reflection will blow up.
                            }
                        }
                    }
                    catch (Exception)
                    {
                        // no need to spam logs unless we're debugging this.  The caller will attempt to recover/heal.
                        //Debug.LogWarning($"Depend.Restore failed to restore {field.Name} on {target} - {e}", target);
                        success = false;
                    }
                });
            }
            return success;
        }


        static void ThrowIfFailure(UnityEngine.Object target, DependFlags flags, DependReason reason, object reasonInfo)
        {
            var failure = GetFailureDescription(flags, reason, reasonInfo);
            if (failure != null)
            {
                Debug.LogError("Depend Failure: " + failure);
                throw new Exception($"{target.name}: {failure}");
            }
        }

        internal static string GetFailureDescription(DependFlags flags, DependReason reason, object reasonInfo)
        {
            if (reason == DependReason.NotFound && (flags & DependFlags.Optional) == 0)
            {
                return "Depend could not be resolved. " + reasonInfo;
            }
            else if (reason == DependReason.ResolveAfterCircular)
            {
                return "ResolveAfter produced circular dependencies:\n  " + string.Join("->\n  ", reasonInfo as string[]);
            }
            else if (reason == DependReason.ResolveAfterFailure)
            {
                return "ResolveAfter cannot be resolved: " + reasonInfo;
            }
            else if (reason == DependReason.FilterNotFound)
            {
                return "GameObjectName or FilterMethodName could not be found: " + reasonInfo;
            }
            return null;
        }

        internal static void ProcessDependFields(Component target, Action<FieldInfo, DependAttribute> callback)
        {
            Type targetType = target.GetType();
            foreach (var field in targetType.GetFields(DependBindingFlags))
            {
                var dependAttrib = field.GetCustomAttribute<DependAttribute>();
                if (dependAttrib != null)
                {
                    callback(field, dependAttrib);
                }
            }
        }

        // Jump through some hoops to re-use the List and throw if nested
        static bool usingCachedVisitedNames = false;
        static List<string> cachedVisitedNames = null;

        static List<string> StartVisiting()
        {
            if (usingCachedVisitedNames)
            {
                // This is sort of rare but can happen due to DependFlags.Create (causing the created object to do a nested InjectAwake)
                cachedVisitedNames = null; // don't use the cache.
            }
            if (cachedVisitedNames == null)
            {
                cachedVisitedNames = new List<string>();
            }
            usingCachedVisitedNames = true;
            return cachedVisitedNames;
        }

        static void StopVisiting()
        {
            usingCachedVisitedNames = false;
            cachedVisitedNames.Clear();
        }

        internal static object EvaluateDependValue(UnityEngine.Object targetObject, FieldInfo field, DependAttribute dependAttrib)
        {
            var visitedNames = StartVisiting();
            object result;
            try
            {
                result = EvaluateDependValueCore(targetObject, field, dependAttrib, visitedNames);
            }
            finally
            {
                StopVisiting();
            }
            return result;
        }

        internal static object EvaluateDependValueCore(UnityEngine.Object targetObject, FieldInfo field, DependAttribute dependAttrib, List<string> visitedNames)
        {
            var (filter, _, dependReason, filterReason) = GetFilterMethod(targetObject, field.FieldType, dependAttrib, visitedNames);
            if (dependReason == DependReason.ResolveAfterFailure || dependReason == DependReason.ResolveAfterCircular || dependReason == DependReason.FilterNotFound)
            {
                ThrowIfFailure(targetObject, dependAttrib.Flags, dependReason, filterReason);
            }
            if (IsComponent(field.FieldType))
            {
                return typeof(Depend)
                    .GetMethod(nameof(OnComponent), WithOutReasonBindingFlags)
                    .MakeGenericMethod(field.FieldType)
                    .Invoke(null, new object[] { targetObject, field.Name, field.GetValue(targetObject), dependAttrib.Flags, filter });
            }
            else if (IsObject(field.FieldType))
            {
                return typeof(Depend)
                    .GetMethod(nameof(OnProvidedObject), WithOutReasonBindingFlags)
                    .MakeGenericMethod(field.FieldType)
                    .Invoke(null, new object[] { targetObject, field.Name, field.GetValue(targetObject), dependAttrib.Flags, filter });
            }
            else if (field.FieldType.IsInterface)
            {
                return typeof(Depend)
                    .GetMethod(nameof(OnInterface), WithOutReasonBindingFlags)
                    .MakeGenericMethod(field.FieldType)
                    .Invoke(null, new object[] { targetObject, field.Name, field.GetValue(targetObject), dependAttrib.Flags, filter });
            }
            else
            {
                return typeof(Depend)
                    .GetMethod(nameof(OnProvided), WithOutReasonBindingFlags)
                    .MakeGenericMethod(field.FieldType)
                    .Invoke(null, new object[] { targetObject, field.Name, dependAttrib.Flags, filter });
            }
        }

        internal static (object value, DependReason reason, object reasonInfo) EvaluateDependWithReason(UnityEngine.Object targetObject, FieldInfo field, DependAttribute dependAttrib)
        {
            var visitedNames = StartVisiting();
            (object value, DependReason reason, object reasonInfo) result;
            try
            {
                result = EvaluateDependWithReasonCore(targetObject, field, dependAttrib, visitedNames);
            }
            finally
            {
                StopVisiting();
            }
            return result;
        }

        internal static (object value, DependReason reason, object reasonInfo) EvaluateDependWithReasonCore(UnityEngine.Object targetObject, FieldInfo field, DependAttribute dependAttrib, List<string> visitedNames)
        {
            // Look for circular dependencies
            if (visitedNames.Contains(field.Name))
            {
                visitedNames.Add(field.Name); // add duplicate name to improve error message.
                return (null, DependReason.ResolveAfterCircular, visitedNames.ToArray());
            }
            visitedNames.Add(field.Name);
            var (filter, restore, resolveAfterReason, filterReasonInfo) = GetFilterMethod(targetObject, field.FieldType, dependAttrib, visitedNames);
            if (resolveAfterReason == DependReason.ResolveAfterFailure || resolveAfterReason == DependReason.ResolveAfterCircular || resolveAfterReason == DependReason.FilterNotFound)
            {
                return (null, resolveAfterReason, filterReasonInfo);
            }

            object result;
            if (IsComponent(field.FieldType))
            {
                result = typeof(Depend)
                    .GetMethod(nameof(OnComponentWithReason), WithReasonBindingFlags)
                    .MakeGenericMethod(field.FieldType)
                    .Invoke(null, new object[] { targetObject, field.Name, field.GetValue(targetObject), dependAttrib.Flags, filter });
            }
            else if (IsObject(field.FieldType))
            {
                result = typeof(Depend)
                    .GetMethod(nameof(OnProvidedObjectWithReason), WithReasonBindingFlags)
                    .MakeGenericMethod(field.FieldType)
                    .Invoke(null, new object[] { targetObject, field.Name, field.GetValue(targetObject), dependAttrib.Flags, filter });
            }
            else if (field.FieldType.IsInterface)
            {
                result = typeof(Depend)
                    .GetMethod(nameof(OnInterfaceWithReason), WithReasonBindingFlags)
                    .MakeGenericMethod(field.FieldType)
                    .Invoke(null, new object[] { targetObject, field.Name, field.GetValue(targetObject), dependAttrib.Flags, filter });
            }
            else
            {
                result = typeof(Depend)
                    .GetMethod(nameof(OnProvidedWithReason), WithReasonBindingFlags)
                    .MakeGenericMethod(field.FieldType)
                    .Invoke(null, new object[] { targetObject, field.Name, dependAttrib.Flags, filter });
            }

            restore?.Invoke();
            var value = result.GetType().InvokeMember("Item1", BindingFlags.GetField, null, result, null) as object;
            var reason = (DependReason)result.GetType().InvokeMember("Item2", BindingFlags.GetField, null, result, null);
            var reasonInfo = result.GetType().InvokeMember("Item3", BindingFlags.GetField, null, result, null);
            return (value, reason, reasonInfo);
        }

        internal static bool IsComponent(Type sourceType) => sourceType.IsSubclassOf(typeof(Component));
        internal static bool IsObject(Type sourceType) => sourceType.IsSubclassOf(typeof(UnityEngine.Object));

        static (Delegate, Action, DependReason, object) GetFilterMethod(UnityEngine.Object targetObject, Type sourceType, DependAttribute dependAttrib, List<string> visitedNames)
        {
            Action restore = null;
            object reasonInfo = null;
            DependReason dependReason = DependReason.FromExplicit;
            if (dependAttrib.GameObjectName != null)
            {
                Func<Component, bool> nameFilter = (Component c) => c && c.gameObject && c.gameObject.name == dependAttrib.GameObjectName;
                return (nameFilter, null, dependReason, null);
            }
            if (dependAttrib.FilterMethodName == null) return (null, null, dependReason, null);

            // find method
            var method = targetObject.GetType().GetMethod(dependAttrib.FilterMethodName, FilterBindingFlags);
            if (method == null)
                return (null, null, DependReason.FilterNotFound, dependAttrib.FilterMethodName);

            if (dependAttrib.ResolveAfter != null)
            {
                var resolveAfterField = targetObject.GetType().GetField(dependAttrib.ResolveAfter, DependBindingFlags);
                if (resolveAfterField == null)
                    return (null, null, DependReason.ResolveAfterFailure, dependAttrib.ResolveAfter);
                var resolveAfterAttrib = resolveAfterField.GetCustomAttribute<DependAttribute>(true);
                if (resolveAfterAttrib == null)
                    return (null, null, DependReason.ResolveAfterFailure, dependAttrib.ResolveAfter);
                // We only need the reason here, but
                object newValue;
                var oldValue = resolveAfterField.GetValue(targetObject);
                (newValue, dependReason, reasonInfo) = EvaluateDependWithReasonCore(targetObject, resolveAfterField, resolveAfterAttrib, visitedNames);
                if (dependReason == DependReason.NotFound && (resolveAfterAttrib.Flags & DependFlags.Optional) == 0)
                {
                    dependReason = DependReason.ResolveAfterFailure;
                }
                resolveAfterField.SetValue(targetObject, newValue); // we need to temporarily set the dependent field to its evaluated value so it can be used in the filter method.
                restore = () => resolveAfterField.SetValue(targetObject, oldValue); // we must restore the old value or else the inspector will explicitly set it
            }

            // convert method to delegate
            var delegateType = typeof(Func<,>).MakeGenericType(sourceType, typeof(bool));
            if (method.IsStatic)
            {
                return (Delegate.CreateDelegate(delegateType, method), restore, dependReason, reasonInfo);
            }
            else
            {
                return (Delegate.CreateDelegate(delegateType, targetObject, method), restore, dependReason, reasonInfo);
            }
        }

        static (T value, DependReason reason, object reasonInfo) OnComponentWithReason<T>(Component target, string fieldName, T explicitValue, DependFlags flags, Func<T, bool> filter) where T : Component
        {
            Func<T> sceneSearchCallback = filter == null ? (Func<T>)UnityEngine.Object.FindObjectOfType<T> :
                                                           () => UnityEngine.Object.FindObjectsOfType<T>().Where(filter).FirstOrDefault();
            return OnCommonWithReason(target, fieldName, explicitValue, flags, filter, true, sceneSearchCallback);
        }


        static (T value, DependReason reason, object reasonInfo) OnInterfaceWithReason<T>(Component target, string fieldName, T explicitValue, DependFlags flags, Func<T, bool> filter) where T : class
        {

            Func<T> sceneSearchCallback = null;
            if (filter == null) sceneSearchCallback = () => UnityEngine.Object.FindObjectsOfType<MonoBehaviour>().OfType<T>().FirstOrDefault();
            else sceneSearchCallback = () => UnityEngine.Object.FindObjectsOfType<MonoBehaviour>().OfType<T>().Where(filter).FirstOrDefault();
            return OnCommonWithReason(target, fieldName, explicitValue, flags, filter, false, sceneSearchCallback);
        }

        static (T value, DependReason reason, object reasonInfo) OnCommonWithReason<T>(Component target, string fieldName, T explicitValue, DependFlags flags, Func<T, bool> filter, bool canCreate, Func<T> sceneSearchCallback) where T : class
        {
            object reasonInfo = null;
            // expand Default to DefaultComponent
            if ((flags & DependFlags.Default) != 0) flags |= DependFlags.DefaultComponent;
            bool IsNull(T x)
            {
                // this is a workaround for an issue with Unity null handling.  Components can be "null" objects and so unless we need to ensure that's factored into null checks
                if (x is UnityEngine.Object unityObject)
                {
                    return unityObject == null;
                }
                return x == null;
            }

            var value = explicitValue;
            var reason = IsNull(value) ? DependReason.NotFound : DependReason.FromExplicit;

            // first check the cache - we want to avoid searching if possible
            var supportsCache = filter == null && typeof(ISupportDependCaching).IsAssignableFrom(typeof(T));
            if (IsNull(value) && supportsCache)
            {
                reason = DependReason.FromCache;
                cache.TryGetValue(typeof(T), out var cachedComponent);
                value = cachedComponent as T;
            }

            if (IsNull(value) && (flags & DependFlags.Sibling) != 0)
            {
                reason = DependReason.FromSibling;
                if (filter == null)
                {
                    value = target.GetComponent<T>();
                }
                else
                {
                    value = target.GetComponents<T>().Where(filter).FirstOrDefault();
                }
            }

            if (IsNull(value) && (flags & DependFlags.ProvidedSibling) != 0)
            {
                reason = DependReason.FromSiblingProvider;
                if (filter == null)
                {
                    var provider = target.GetComponent<IProvide<T>>();
                    if (provider != null)
                    {
                        value = provider.Provide();
                        reasonInfo = provider;
                    }
                }
                else
                {
                    foreach (var provider in target.GetComponents<IProvide<T>>())
                    {
                        var p = provider.Provide();
                        if (filter(p))
                        {
                            value = p;
                            reasonInfo = provider;
                            break;
                        }
                    }
                }
            }

            if (IsNull(value) && (flags & DependFlags.Parent) != 0)
            {
                reason = DependReason.FromSibling;
                var parent = target.transform.parent;
                if (parent)
                {
                    if (filter == null)
                    {
                        value = parent.GetComponent<T>();
                    }
                    else
                    {
                        value = parent.GetComponents<T>().Where(filter).FirstOrDefault();
                    }
                }
            }

            if (IsNull(value) && (flags & DependFlags.ProvidedParent) != 0)
            {
                reason = DependReason.FromSiblingProvider;
                var parent = target.transform.parent;
                if (parent)
                {
                    if (filter == null)
                    {
                        var provider = parent.GetComponent<IProvide<T>>();
                        if (provider != null)
                        {
                            value = provider.Provide();
                            reasonInfo = provider;
                        }
                    }
                    else
                    {
                        foreach (var provider in parent.GetComponents<IProvide<T>>())
                        {
                            var p = provider.Provide();
                            if (filter(p))
                            {
                                value = p;
                                reasonInfo = provider;
                                break;
                            }
                        }
                    }
                }
            }

            if (IsNull(value) && (flags & DependFlags.Ancestor) != 0)
            {
                reason = DependReason.FromAncestor;
                var parent = target.transform.parent;
                if (parent)
                {
                    if (filter == null)
                    {
                        value = parent.GetComponentInParent<T>();
                    }
                    else
                    {
                        value = parent.GetComponentsInParent<T>(true).Where(filter).FirstOrDefault();
                    }
                }
            }

            if (IsNull(value) && (flags & DependFlags.ProvidedAncestor) != 0)
            {
                reason = DependReason.FromAncestorProvider;
                var parent = target.transform.parent;
                if (parent)
                {
                    if (filter == null)
                    {
                        var provider = parent.GetComponentInParent<IProvide<T>>();
                        if (provider != null)
                        {
                            value = provider.Provide();
                            reasonInfo = provider;
                        }
                    }
                    else
                    {
                        foreach (var provider in parent.GetComponentsInParent<IProvide<T>>(true))
                        {
                            var p = provider.Provide();
                            if (filter(p))
                            {
                                value = p;
                                reasonInfo = provider;
                                break;
                            }
                        }
                    }
                }
            }

            if (IsNull(value) && (flags & DependFlags.Children) != 0)
            {
                reason = DependReason.FromChildren;
                var childCount = target.transform.childCount;
                for (int i = 0; i < childCount && IsNull(value); ++i)
                {
                    var child = target.transform.GetChild(i);
                    if (filter == null)
                    {
                        value = child.GetComponent<T>();
                    }
                    else
                    {
                        value = child.GetComponents<T>().Where(filter).FirstOrDefault();
                    }
                }
            }

            if (IsNull(value) && (flags & DependFlags.ProvidedChildren) != 0)
            {
                reason = DependReason.FromSiblingProvider;
                var childCount = target.transform.childCount;
                for (int i = 0; i < childCount && IsNull(value); ++i)
                {
                    var child = target.transform.GetChild(i);
                    if (filter == null)
                    {
                        var provider = child.GetComponent<IProvide<T>>();
                        if (provider != null)
                        {
                            value = provider.Provide();
                            reasonInfo = provider;
                        }
                    }
                    else
                    {
                        foreach (var provider in child.GetComponents<IProvide<T>>())
                        {
                            var p = provider.Provide();
                            if (filter(p))
                            {
                                value = p;
                                reasonInfo = provider;
                                break;
                            }
                        }
                    }
                }
            }


            if (IsNull(value) && (flags & DependFlags.SiblingGameObject) != 0)
            {
                reason = DependReason.FromSiblingGameObject;
                var parent = target.transform.parent;
                if (parent)
                {
                    var childCount = parent.childCount;
                    for (int i = 0; i < childCount && IsNull(value); ++i)
                    {
                        var sibling = parent.GetChild(i);
                        if (sibling == target.transform) continue;
                        if (filter == null)
                        {
                            value = sibling.GetComponent<T>();
                        }
                        else
                        {
                            value = sibling.GetComponents<T>().Where(filter).FirstOrDefault();
                        }
                    }
                }
                else // it's so annoying that Unity scenes don't have a single root
                {
                    var roots = SceneManager.GetActiveScene().GetRootGameObjects();
                    for (int i = 0; i < roots.Length && IsNull(value); ++i)
                    {
                        var sibling = roots[i].transform;
                        if (sibling == target.transform) continue;
                        if (filter == null)
                        {
                            value = sibling.GetComponent<T>();
                        }
                        else
                        {
                            value = sibling.GetComponents<T>().Where(filter).FirstOrDefault();
                        }
                    }
                }
            }

            if (IsNull(value) && (flags & DependFlags.ProvidedSiblingGameObject) != 0)
            {
                reason = DependReason.FromSiblingGameObjectProvider;
                var parent = target.transform.parent;
                if (parent)
                {
                    var childCount = parent.childCount;
                    for (int i = 0; i < childCount && IsNull(value); ++i)
                    {
                        var sibling = parent.GetChild(i);
                        if (sibling == target.transform) continue;
                        if (filter == null)
                        {
                            var provider = sibling.GetComponent<IProvide<T>>();
                            if (provider != null)
                            {
                                value = provider.Provide();
                                reasonInfo = provider;
                            }
                        }
                        else
                        {
                            foreach (var provider in sibling.GetComponents<IProvide<T>>())
                            {
                                var p = provider.Provide();
                                if (filter(p))
                                {
                                    value = p;
                                    reasonInfo = provider;
                                    break;
                                }
                            }
                        }
                    }
                }
                else // it's so annoying that Unity scenes don't have a single root
                {
                    var roots = SceneManager.GetActiveScene().GetRootGameObjects();
                    for (int i = 0; i < roots.Length && IsNull(value); ++i)
                    {
                        var sibling = roots[i].transform;
                        if (sibling == target.transform) continue;
                        if (filter == null)
                        {
                            var provider = sibling.GetComponent<IProvide<T>>();
                            if (provider != null)
                            {
                                value = provider.Provide();
                                reasonInfo = provider;
                            }
                        }
                        else
                        {
                            foreach (var provider in sibling.GetComponents<IProvide<T>>())
                            {
                                var p = provider.Provide();
                                if (filter(p))
                                {
                                    value = p;
                                    reasonInfo = provider;
                                    break;
                                }
                            }
                        }
                    }
                }
            }

            if (IsNull(value) && (flags & DependFlags.Descendant) != 0)
            {
                reason = DependReason.FromDescendant;
                var childCount = target.transform.childCount;
                for (int i = 0; i < childCount && IsNull(value); ++i)
                {
                    var child = target.transform.GetChild(i);
                    if (filter == null)
                    {
                        value = child.GetComponentInChildren<T>(true);
                    }
                    else
                    {
                        value = child.GetComponentsInChildren<T>(true).Where(filter).FirstOrDefault();
                    }
                }
            }

            if (IsNull(value) && (flags & DependFlags.ProvidedDescendant) != 0)
            {
                reason = DependReason.FromDescendantProvider;
                var childCount = target.transform.childCount;
                for (int i = 0; i < childCount && IsNull(value); ++i)
                {
                    var child = target.transform.GetChild(i);
                    if (filter == null)
                    {
                        var provider = child.GetComponentInChildren<IProvide<T>>(true);
                        if (provider != null)
                        {
                            value = provider.Provide();
                            reasonInfo = provider;
                        }
                    }
                    else
                    {
                        foreach (var provider in child.GetComponentsInChildren<IProvide<T>>(true))
                        {
                            var p = provider.Provide();
                            if (filter(p))
                            {
                                value = p;
                                reasonInfo = provider;
                                break;
                            }
                        }
                    }
                }
            }

            if (IsNull(value) && (flags & DependFlags.Scene) != 0)
            {
                reason = DependReason.FromScene;
                value = sceneSearchCallback();
            }

            if (IsNull(value) && (flags & DependFlags.ProvidedScene) != 0)
            {
                reason = DependReason.FromSceneProvider;
                if (filter == null)
                {
                    foreach (var provider in UnityEngine.Object.FindObjectsOfType<MonoBehaviour>().OfType<IProvide<T>>())
                    {
                        value = provider.Provide();
                        reasonInfo = provider;
                        break;
                    }
                }
                else
                {
                    foreach (var provider in UnityEngine.Object.FindObjectsOfType<MonoBehaviour>().OfType<IProvide<T>>())
                    {
                        var p = provider.Provide();
                        if (filter(p))
                        {
                            value = p;
                            reasonInfo = provider;
                            break;
                        }
                    }
                }
            }

            if (canCreate && IsNull(value) && (flags & DependFlags.Create) != 0)
            {
                reason = DependReason.FromCreation;
                reasonInfo = target;
            }
            else if (IsNull(value))
            {
                reason = DependReason.NotFound;
                reasonInfo = fieldName;
            }

            if (supportsCache && reason != DependReason.FromCache)
            {
                // add to the cache so it won't have to search next time.
                cache[typeof(T)] = value as Component;
            }

            return (value, reason, reasonInfo);
        }

        static (T value, DependReason reason, object reasonInfo) OnProvidedObjectWithReason<T>(Component target, string fieldName, T explicitValue, DependFlags flags, Func<T, bool> filter = null) where T : UnityEngine.Object
        {
            if (explicitValue != null)
                return (explicitValue, DependReason.FromExplicit, target);
            else
                return OnProvidedWithReason(target, fieldName, flags, filter);
        }

        static (T value, DependReason reason, object reasonInfo) OnProvidedWithReason<T>(Component target, string fieldName, DependFlags flags, Func<T, bool> filter = null)
        {
            // expand Default to DefaultComponent
            if ((flags & DependFlags.Default) != 0) flags |= DependFlags.DefaultProvided;
            DependReason reason = DependReason.NotFound;
            T value = default(T);
            IProvide<T> valueProvider = null;
            object reasonInfo = null;

            if (valueProvider == null && (flags & DependFlags.ProvidedSibling) != 0)
            {
                reason = DependReason.FromSiblingProvider;
                if (filter == null)
                {
                    var provider = target.GetComponent<IProvide<T>>();
                    if (provider != null)
                    {
                        value = provider.Provide();
                        valueProvider = provider;
                    }
                }
                else
                {
                    foreach (var provider in target.GetComponents<IProvide<T>>())
                    {
                        var p = provider.Provide();
                        if (filter(p))
                        {
                            value = p;
                            valueProvider = provider;
                            break;
                        }
                    }
                }
            }


            if (valueProvider == null && (flags & DependFlags.ProvidedParent) != 0)
            {
                reason = DependReason.FromSiblingProvider;
                var parent = target.transform.parent;
                if (parent)
                {
                    if (filter == null)
                    {
                        var provider = parent.GetComponent<IProvide<T>>();
                        if (provider != null)
                        {
                            value = provider.Provide();
                            valueProvider = provider;
                        }
                    }
                    else
                    {
                        foreach (var provider in parent.GetComponents<IProvide<T>>())
                        {
                            var p = provider.Provide();
                            if (filter(p))
                            {
                                value = p;
                                valueProvider = provider;
                                break;
                            }
                        }
                    }
                }
            }

            if (valueProvider == null && (flags & DependFlags.ProvidedAncestor) != 0)
            {
                reason = DependReason.FromAncestorProvider;
                var parent = target.transform.parent;
                if (parent)
                {
                    if (filter == null)
                    {
                        var provider = parent.GetComponentInParent<IProvide<T>>();
                        if (provider != null)
                        {
                            value = provider.Provide();
                            valueProvider = provider;
                        }
                    }
                    else
                    {
                        foreach (var provider in parent.GetComponentsInParent<IProvide<T>>(true))
                        {
                            var p = provider.Provide();
                            if (filter(p))
                            {
                                value = p;
                                valueProvider = provider;
                                break;
                            }
                        }
                    }
                }
            }

            if (valueProvider == null && (flags & DependFlags.ProvidedChildren) != 0)
            {
                reason = DependReason.FromSiblingProvider;
                var childCount = target.transform.childCount;
                for (int i = 0; i < childCount && valueProvider == null; ++i)
                {
                    var child = target.transform.GetChild(i);
                    if (filter == null)
                    {
                        var provider = child.GetComponent<IProvide<T>>();
                        if (provider != null)
                        {
                            value = provider.Provide();
                            valueProvider = provider;
                        }
                    }
                    else
                    {
                        foreach (var provider in child.GetComponents<IProvide<T>>())
                        {
                            var p = provider.Provide();
                            if (filter(p))
                            {
                                value = p;
                                valueProvider = provider;
                                break;
                            }
                        }
                    }
                }
            }

            if (valueProvider == null && (flags & DependFlags.ProvidedDescendant) != 0)
            {
                reason = DependReason.FromDescendantProvider;
                var childCount = target.transform.childCount;
                for (int i = 0; i < childCount && valueProvider == null; ++i)
                {
                    var child = target.transform.GetChild(i);
                    if (filter == null)
                    {
                        var provider = child.GetComponentInChildren<IProvide<T>>(true);
                        if (provider != null)
                        {
                            value = provider.Provide();
                            valueProvider = provider;
                        }
                    }
                    else
                    {
                        foreach (var provider in child.GetComponentsInChildren<IProvide<T>>(true))
                        {
                            var p = provider.Provide();
                            if (filter(p))
                            {
                                value = p;
                                valueProvider = provider;
                                break;
                            }
                        }
                    }
                }
            }

            if (valueProvider == null && (flags & DependFlags.ProvidedScene) != 0)
            {
                reason = DependReason.FromSceneProvider;
                if (filter == null)
                {
                    foreach (var provider in UnityEngine.Object.FindObjectsOfType<MonoBehaviour>().OfType<IProvide<T>>())
                    {
                        value = provider.Provide();
                        valueProvider = provider;
                        break;
                    }
                }
                else
                {
                    foreach (var provider in UnityEngine.Object.FindObjectsOfType<MonoBehaviour>().OfType<IProvide<T>>())
                    {
                        var p = provider.Provide();
                        if (filter(p))
                        {
                            value = p;
                            valueProvider = provider;
                            break;
                        }
                    }
                }
            }

            if (value == null && (flags & DependFlags.Create) != 0 && typeof(T).IsSubclassOf(typeof(ScriptableObject)))
            {
                reason = DependReason.FromCreation;
                reasonInfo = target;
            }
            else if (valueProvider == null)
            {
                reason = DependReason.NotFound;
                reasonInfo = fieldName;
            }
            else
            {
                reasonInfo = valueProvider;
            }

            return (value, reason, reasonInfo);
        }
    }
}
