// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System.Linq;
using System.Collections.Generic;
using UnityEngine;
using UnityEditor;

namespace OSIG.Tools.StateMachines {

  [CustomPropertyDrawer(typeof(StatesRef))]
  public class StatesRefPropertyDrawer : PropertyDrawer {

    private const string NO_STATES = "No States";
    private const string ALL_STATES = "All States";
    private const string MULTIPLE_STATES = "Multiple...";
    private const string INLINE_STATES_SEPARATOR = "  &  ";

    //We retain some static data structures to avoid the need to re-allocate them 
    //every frame.  OnGUI is guaranteed to be called on the main thread, and so there
    //is no risk of a race condition
    private static Dictionary<int, int> _idToIndex = new Dictionary<int, int>();
    private static HashSet<int> _enabledIndices = new HashSet<int>();

    public override void OnGUI(Rect rect, SerializedProperty property, GUIContent label) {
      if (StateRef.Context == null) {
        return;
      }

      var idsProp = property.FindPropertyRelative(StatesRef.IDS_PROPERTY_NAME);

      UpdateStaticData(idsProp);

      EditorGUI.BeginProperty(rect, label, property);

      var controlRect = EditorGUI.PrefixLabel(rect, label);
      var buttonLabel = GetButtonLabel(availableWidth: controlRect.width);
      bool shouldOpenMneu = EditorGUI.DropdownButton(controlRect, buttonLabel, FocusType.Keyboard);

      if (shouldOpenMneu) {
        ShowPopupMenu(idsProp);
      }

      EditorGUI.EndProperty();
    }

    private static void UpdateStaticData(SerializedProperty idsProp) {
      _idToIndex.Clear();
      _enabledIndices.Clear();

      for (int i = 0; i < StateRef.Context.StateCount; i++) {
        _idToIndex[StateRef.Context.GetStateId(i)] = i;
      }

      for (int i = 0; i < idsProp.arraySize; i++) {
        var id = idsProp.GetArrayElementAtIndex(i).intValue;
        if (_idToIndex.TryGetValue(id, out var index)) {
          _enabledIndices.Add(index);
        }
      }
    }

    private static GUIContent GetButtonLabel(float availableWidth) {
      string buttonString;

      if (_enabledIndices.Count == 0) {
        buttonString = NO_STATES;
      } else if (_enabledIndices.Count == StateRef.Context.StateCount) {
        buttonString = ALL_STATES;
      } else if (_enabledIndices.Count == 1) {
        buttonString = StateRef.Context.GetFlatStateName(_enabledIndices.ElementAt(0));
      } else {
        var orderedNames = _enabledIndices.OrderBy(i => i).Select(StateRef.Context.GetFlatStateName);
        buttonString = string.Join(INLINE_STATES_SEPARATOR, orderedNames);

        //Switch to the multiple-state label if the inline label is too wide
        if (GUI.skin.button.CalcSize(new GUIContent(buttonString)).x > availableWidth) {
          buttonString = MULTIPLE_STATES;
        }
      }

      return new GUIContent(buttonString);
    }

    private static void ShowPopupMenu(SerializedProperty idsProp) {
      GenericMenu menu = new GenericMenu();

      AddNoneMenuItem(menu, idsProp);
      AddAllMenuItem(menu, idsProp);

      menu.AddSeparator("");

      for (int i = 0; i < StateRef.Context.StateCount; i++) {
        AddSingleStateMenuItem(menu, idsProp, i);
      }

      menu.ShowAsContext();
    }

    private static void AddNoneMenuItem(GenericMenu menu, SerializedProperty idsProp) {
      menu.AddItem(new GUIContent(NO_STATES), on: _enabledIndices.Count == 0, () => {
        idsProp.arraySize = 0;
        idsProp.serializedObject.ApplyModifiedProperties();
      });
    }

    private static void AddAllMenuItem(GenericMenu menu, SerializedProperty idsProp) {
      //Neeed to make a copy of the ids in the current context, Menu delegate is invoked
      //at a later time when the context might have changed
      List<int> allIdsInContext = new List<int>();
      for (int i = 0; i < StateRef.Context.StateCount; i++) {
        allIdsInContext.Add(StateRef.Context.GetStateId(i));
      }

      bool areAllSelected = _enabledIndices.Count == StateRef.Context.StateCount;

      menu.AddItem(new GUIContent(ALL_STATES), on: areAllSelected, () => {
        idsProp.arraySize = allIdsInContext.Count;
        for (int i = 0; i < allIdsInContext.Count; i++) {
          idsProp.GetArrayElementAtIndex(i).intValue = allIdsInContext[i];
        }
        idsProp.serializedObject.ApplyModifiedProperties();
      });
    }

    private static void AddSingleStateMenuItem(GenericMenu menu, SerializedProperty idsProp, int stateIndex) {
      GenericMenu.MenuFunction onClickAction;

      var stateId = StateRef.Context.GetStateId(stateIndex);
      var stateName = StateRef.Context.GetFlatStateName(stateIndex);
      var isStateEnabled = _enabledIndices.Contains(stateIndex);

      //The menu provides a "toggle" interface, but we need to perform a different kind of 
      //action based on the state, either adding or removing from the enabled list
      if (isStateEnabled) {
        //Find the index in the serialized property where this state ID is stored
        //We will simply delete that element of the array to simulate "unchecking"
        //the option
        int indexOfStateInProperty = 0;
        while (idsProp.GetArrayElementAtIndex(indexOfStateInProperty).intValue != stateId) {
          indexOfStateInProperty++;
        }

        onClickAction = () => {
          idsProp.DeleteArrayElementAtIndex(indexOfStateInProperty);
          idsProp.serializedObject.ApplyModifiedProperties();
        };
      } else {
        //Adding is much simpler, simply insert a new element and assign
        //it the ID in question
        onClickAction = () => {
          idsProp.InsertArrayElementAtIndex(0);
          idsProp.GetArrayElementAtIndex(0).intValue = stateId;
          idsProp.serializedObject.ApplyModifiedProperties();
        };
      }

      menu.AddItem(new GUIContent(stateName), isStateEnabled, onClickAction);
    }

    public override float GetPropertyHeight(SerializedProperty property, GUIContent label) {
      return StateRef.Context == null ? 0 : EditorGUIUtility.singleLineHeight;
    }
  }
}
