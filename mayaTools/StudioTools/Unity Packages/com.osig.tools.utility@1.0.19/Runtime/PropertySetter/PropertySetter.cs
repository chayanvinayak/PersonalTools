// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System;
using System.Reflection;
using UnityEngine;

namespace OSIG.Tools.PropertySetter {

  /// <summary>
  /// This class allows you to set arbitrary properties on the same GameObject.  It is a lightweight
  /// alternative to UnityEvent.
  /// </summary>
  [Serializable]
  public class PropertySetter<T> : PropertySetterBase, ISerializationCallbackReceiver {

    /// <summary>
    /// Assigns the value to the linked property.  Will not error if there is no link.
    /// </summary>
    public void SetValue(T t) {
      if (_cachedSetter == null) {
        _cachedSetter = CreateSetter();
      }

      //We have to check for null here because target can get destroyed
      if (Target != null) {
        _cachedSetter.Invoke(t);
      }
    }

    /// <summary>
    /// Clears the link this setter might have.  Any further calls to SetValue will have
    /// no effect.
    /// </summary>
    public void ClearLink() {
      Target = null;
      Name = null;
      Setter = SetterType.Method;

      _cachedSetter = _nullSetter;
    }

    #region IMPLEMENTATION

    [NonSerialized]
    private Action<T> _cachedSetter;
    private static Action<T> _nullSetter = (t) => { };

    private Action<T> CreateSetter() {
      if (Target == null) {
        return _nullSetter;
      }

      switch (Setter) {
        case SetterType.Property: return CreateSetterFromProperty();
        case SetterType.Method: return CreateSetterFromMethod();
      }

      throw new InvalidOperationException($"Invalid setter type {Setter}");
    }

    private Action<T> CreateSetterFromProperty() {
      Action<T> setter = _nullSetter;
      foreach (var property in Target.GetType().GetProperties(BindingFlags.Public | BindingFlags.Instance)) {
        if (property.Name == Name &&
            property.PropertyType == typeof(T) &&
            property.CanWrite) {
          setter = (Action<T>)property.SetMethod.CreateDelegate(typeof(Action<T>), Target);
          break;
        }
      }

      return setter;
    }

    private Action<T> CreateSetterFromMethod() {
      Action<T> setter = _nullSetter;
      foreach (var method in Target.GetType().GetMethods(BindingFlags.Public | BindingFlags.Instance)) {
        if (!method.IsSpecialName &&
            method.Name == Name &&
            method.ReturnType == typeof(void) &&
            method.GetParameters().Length == 1 &&
            method.GetParameters()[0].ParameterType == typeof(T)) {
          setter = (Action<T>)method.CreateDelegate(typeof(Action<T>), Target);
        }
      }

      return setter;
    }

    void ISerializationCallbackReceiver.OnBeforeSerialize() { }

    void ISerializationCallbackReceiver.OnAfterDeserialize() {
      _cachedSetter = null;
    }

    #endregion
  }
}
