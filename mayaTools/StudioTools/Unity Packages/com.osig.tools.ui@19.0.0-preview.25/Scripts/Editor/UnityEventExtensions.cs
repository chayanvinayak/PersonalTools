using System;
using System.Collections;
using System.Reflection;
using System.Collections.Generic;
using UnityEngine;
using UnityEditor;
using UnityEngine.Events;

public static class UnityEventExtensions  {


    public static void CopyEventFrom(this UnityEventBase To ,UnityEventBase From) {
        var flags = BindingFlags.Instance | BindingFlags.NonPublic | BindingFlags.FlattenHierarchy;

        var fromGroup = GetFieldBetter(From.GetType(), "m_PersistentCalls").GetValue(From);
        var fromList = fromGroup.GetType().GetField("m_Calls", flags).GetValue(fromGroup) as IList;

        var toGroup = GetFieldBetter(To.GetType(), "m_PersistentCalls").GetValue(To);
        var toList = toGroup.GetType().GetField("m_Calls", flags).GetValue(toGroup) as IList;

        foreach (var obj in fromList) {
            toList.Add(obj);
        }
    }

    public static FieldInfo GetFieldBetter(Type type, string fieldName) {
        while (type != typeof(object)) {
            var field = type.GetField(fieldName, BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance);
            if (field != null) {
                return field;
            }
            type = type.BaseType;
        }
        return null;
    }
}
