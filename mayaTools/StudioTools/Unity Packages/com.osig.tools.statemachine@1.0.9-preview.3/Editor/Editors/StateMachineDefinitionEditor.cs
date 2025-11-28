// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using System;
using System.Linq;
using System.Collections;
using System.Collections.Generic;
using System.Reflection;
using UnityEngine;
using UnityEditor;
using UnityEditorInternal;
using UnityEngine.Assertions;
using UnityEngine.Profiling;

namespace OSIG.Tools.StateMachines {

  [CustomEditor(typeof(StateMachineDefinition))]
  public class StateMachineDefinitionEditor : Editor {

    private const string PAGE_STATE_PREFIX_KEY = "Protokit_StateMachine_DefinitionPage_";
    private const string LAYER_ID_PREFIX_KEY = "Protokit_StateMachine_LayerFor_";

    public enum PageType {
      States = 0,
      Transitions = 1,
      Layers = 2,
      Components = 3
    }

    public PageType Page {
      get {
        return (PageType)SessionState.GetInt(PAGE_STATE_PREFIX_KEY + target.GetInstanceID(), defaultValue: 0);
      }
      set {
        SessionState.SetInt(PAGE_STATE_PREFIX_KEY + target.GetInstanceID(), (int)value);
      }
    }

    public int LayerId {
      get {
        return SessionState.GetInt(LAYER_ID_PREFIX_KEY + target.GetInstanceID(), defaultValue: 0);
      }
      set {
        SessionState.SetInt(LAYER_ID_PREFIX_KEY + target.GetInstanceID(), value);
      }
    }

    public StateMachineLayerDefinition Layer {
      get {
        var id = LayerId;
        var layersProp = serializedObject.FindProperty(StateMachineDefinition.LAYERS_PROP);
        for (int i = 0; i < target.Layers.Count; i++) {
          if (target.Layers[i].Id == id) {
            return target.Layers[i];
          }
        }

        return target.Layers[0];
      }
      set {
        LayerId = value.Id;
      }
    }

    public new StateMachineDefinition target {
      get {
        return base.target as StateMachineDefinition;
      }
    }

    private ReorderableList _stateList;
    private ReorderableList _layersList;
    private ReorderableList _transitionList;
    private List<UnityEditor.Editor> _componentEditors = new List<UnityEditor.Editor>();

    private float[] _stateListCachedHeights = new float[32];

    private SerializedProperty _showStateDataProperty;
    private bool _cachedShowStateDataBool;

    protected void OnEnable() {
      _showStateDataProperty = serializedObject.FindProperty(StateMachineDefinition.SHOW_STATE_DATA_PROP);

      _stateList = new ReorderableList(serializedObject, serializedObject.FindProperty(StateMachineDefinition.STATES_PROP));
      _stateList.drawHeaderCallback = DrawStatesHeader;
      _stateList.drawElementCallback = DrawState;
      _stateList.elementHeightCallback = GetStateHeight;
      _stateList.onReorderCallbackWithDetails = OnStatesReordered;
      _stateList.onAddCallback = OnStateAdded;

      _layersList = new ReorderableList(serializedObject, serializedObject.FindProperty(StateMachineDefinition.LAYERS_PROP));
      _layersList.drawHeaderCallback = DrawLayersHeader;
      _layersList.drawElementCallback = DrawLayer;
      _layersList.onCanRemoveCallback = CanRemoveLayer;
      _layersList.onAddCallback = AddLayer;
      _layersList.onRemoveCallback = RemoveLayer;
      _layersList.elementHeight = EditorGUIUtility.singleLineHeight;
    }

    protected void OnDisable() {
      foreach (var editor in _componentEditors) {
        DestroyImmediate(editor);
      }
      _componentEditors.Clear();
    }

    public override void OnInspectorGUI() {
      StateRef.PushContext(target.StateRefContext);
      LayerRef.PushContext(target.LayerRefContext);

      try {
        _stateList.serializedProperty.serializedObject.Update();

        SyncComponentEditors();
        DeleteUnownedAssets();

        using (var check = new EditorGUI.ChangeCheckScope()) {
          DrawToolbar();

          GUILayout.Space(15);

          switch (Page) {
            case PageType.States:
              DrawStatesPage();
              break;
            case PageType.Transitions:
              DrawTransitionsPage();
              break;
            case PageType.Layers:
              DrawLayersPage();
              break;
            case PageType.Components:
              DrawComponentsPage();
              break;
          }

          if (check.changed) {
            serializedObject.ApplyModifiedProperties();
          }
        }
      } finally {
        StateRef.PopContext();
        LayerRef.PopContext();
      }
    }

    private void SyncComponentEditors() {
      for (int i = target.Components.Count - 1; i >= 0; i--) {
        if (target.Components[i] == null) {
          target.Components.RemoveAt(i);
        }
      }

      while (_componentEditors.Count > target.Components.Count) {
        DestroyImmediate(_componentEditors[_componentEditors.Count - 1]);
        _componentEditors.RemoveAt(_componentEditors.Count - 1);
      }
      while (_componentEditors.Count < target.Components.Count) {
        _componentEditors.Add(null);
      }

      var statesProp = serializedObject.FindProperty(StateMachineDefinition.STATES_PROP);

      for (int i = 0; i < _componentEditors.Count; i++) {
        var editor = _componentEditors[i];
        if (editor != null && (editor.target == null || editor.serializedObject == null)) {
          DestroyImmediate(editor);
          editor = null;
        }

        CreateCachedEditor(target.Components[i], null, ref editor);
        if (editor == null) {
          Debug.LogWarning($"Could not create custom editor for {target.Components[i]}, falling back to default editor.");
          CreateCachedEditor(target.Components[i], typeof(StateMachineDefinitionComponentEditor), ref editor);
        }

        _componentEditors[i] = editor;

        editor.serializedObject.Update();
      }

      for (int i = 0; i < _componentEditors.Count; i++) {
        bool didModify = false;
        var perStateDataProp = _componentEditors[i].serializedObject.FindProperty(StateMachineDefinitionComponent.PER_STATE_DATA_PROPERTY);
        if (perStateDataProp != null) {
          while (perStateDataProp.arraySize < statesProp.arraySize) {
            perStateDataProp.InsertArrayElementAtIndex(perStateDataProp.arraySize);
            didModify = true;
          }
          while (perStateDataProp.arraySize > statesProp.arraySize) {
            perStateDataProp.DeleteArrayElementAtIndex(perStateDataProp.arraySize - 1);
            didModify = true;
          }
        }

        if (didModify) {
          _componentEditors[i].serializedObject.ApplyModifiedProperties();
        }
      }
    }

    private void DeleteUnownedAssets() {
      var path = AssetDatabase.GetAssetPath(target);
      if (string.IsNullOrEmpty(path)) {
        return;
      }

      HashSet<UnityEngine.Object> ownedAssets = new HashSet<UnityEngine.Object>();
      void DiscoverOwnedAssets(UnityEngine.Object ownedAsset) {
        if (ownedAssets.Contains(ownedAsset)) {
          return;
        }

        ownedAssets.Add(ownedAsset);
        if (!(ownedAsset is ISubAssetOwner subAssetOwner)) {
          return;
        }

        foreach (var subAsset in subAssetOwner.OwnedAssets) {
          DiscoverOwnedAssets(subAsset);
        }
      }

      DiscoverOwnedAssets(target);

      var assets = AssetDatabase.LoadAllAssetsAtPath(path);
      bool didDeleteAny = false;
      foreach (var asset in assets) {
        if (!ownedAssets.Contains(asset)) {
          DestroyImmediate(asset, allowDestroyingAssets: true);
          didDeleteAny = true;
        }
      }

      if (didDeleteAny) {
        AssetDatabase.SaveAssets();
      }
    }

    #region STATES PAGE

    private void DrawStatesPage() {
      Profiler.BeginSample("Draw States Page");
      bool hasStateData = false;
      foreach (var componentEditor in _componentEditors) {
        if (componentEditor.serializedObject.FindProperty(StateMachineDefinitionComponent.PER_STATE_DATA_PROPERTY) != null) {
          hasStateData = true;
          break;
        }
      }

      if (hasStateData) {
        EditorGUILayout.PropertyField(_showStateDataProperty);
      }

      Profiler.BeginSample("Cache State Heights");
      _cachedShowStateDataBool = _showStateDataProperty.boolValue;
      CacheStateHeights();
      Profiler.EndSample();

      Profiler.BeginSample("Do Layout List");
      _stateList.DoLayoutList();
      Profiler.EndSample();
      Profiler.EndSample();
    }

    private void CacheStateHeights() {
      int arraySize = _stateList.serializedProperty.arraySize;

      if (_stateListCachedHeights.Length < arraySize) {
        _stateListCachedHeights = new float[arraySize * 2];
      }

      float baseHeight = EditorGUIUtility.singleLineHeight;
      if (_cachedShowStateDataBool && _componentEditors.Count > 0) {
        baseHeight += 8;
      }

      for (int i = 0; i < arraySize; i++) {
        _stateListCachedHeights[i] = baseHeight;
      }

      if (_cachedShowStateDataBool && _componentEditors.Count > 0 && arraySize > 0) {
        foreach (var componentEditor in _componentEditors) {
          var dataArray = componentEditor.serializedObject.FindProperty(StateMachineDefinitionComponent.PER_STATE_DATA_PROPERTY);
          if (dataArray != null) {
            Assert.AreEqual(dataArray.arraySize, arraySize);

            var element = dataArray.GetArrayElementAtIndex(0);
            for (int i = 0; i < arraySize; i++) {
              _stateListCachedHeights[i] += EditorGUI.GetPropertyHeight(element);
              element.NextVisible(enterChildren: false);
            }
          }
        }
      }
    }

    private void DrawStatesHeader(Rect rect) {
      EditorGUI.LabelField(rect, "States");
    }

    private void DrawState(Rect rect, int index, bool isActive, bool isFocused) {
      Profiler.BeginSample("Draw State");
      try {
        Rect labelRect = rect;
        labelRect.height = EditorGUIUtility.singleLineHeight;

        if (_cachedShowStateDataBool && _componentEditors.Count > 0) {
          rect.y += 4;
          labelRect.y += 4;

          GUI.color = new Color(0, 0, 0, 0.2f);
          GUI.DrawTexture(labelRect, Texture2D.whiteTexture);
          GUI.color = Color.white;
        }

        var stateDef = _stateList.serializedProperty.GetArrayElementAtIndex(index);
        var stateName = stateDef.FindPropertyRelative(nameof(StateDefinition.Name));

        using (var check = new EditorGUI.ChangeCheckScope()) {
          string newValue = EditorGUI.DelayedTextField(labelRect, GUIContent.none, stateName.stringValue).Trim();
          newValue = StateUtils.TryConvertToValidStateName(newValue);

          if (check.changed && newValue != null) {
            bool anyConflict = false;
            for (int i = 0; i < _stateList.serializedProperty.arraySize; i++) {
              if (i == index) continue;

              var otherProp = _stateList.serializedProperty.GetArrayElementAtIndex(i);
              var otherNameProp = otherProp.FindPropertyRelative(nameof(StateDefinition.Name));
              if (otherNameProp.stringValue == newValue) {
                anyConflict = true;
                break;
              }
            }

            if (!anyConflict) {
              stateName.stringValue = newValue;
            }
          }
        }

        Rect propertiesRect = rect;
        propertiesRect.y += EditorGUIUtility.singleLineHeight;

        if (_cachedShowStateDataBool) {
          foreach (var componentEditor in _componentEditors) {
            var stateDataArray = componentEditor.serializedObject.FindProperty(StateMachineDefinitionComponent.PER_STATE_DATA_PROPERTY);
            if (stateDataArray != null) {
              var dataProp = stateDataArray.GetArrayElementAtIndex(index);
              float height = EditorGUI.GetPropertyHeight(dataProp, includeChildren: true);

              using (var check = new EditorGUI.ChangeCheckScope()) {
                propertiesRect.height = height;

                if (componentEditor.target is IHasCustomPerComponentTitle customTitle) {
                  EditorGUI.PropertyField(propertiesRect, dataProp, customTitle.PerComponentTitle, includeChildren: true);
                } else {
                  EditorGUI.PropertyField(propertiesRect, dataProp, includeChildren: true);
                }

                propertiesRect.y += propertiesRect.height;

                if (check.changed) {
                  componentEditor.serializedObject.ApplyModifiedProperties();
                }
              }
            }
          }
        }
      } finally {
        Profiler.EndSample();
      }
    }

    private float GetStateHeight(int index) {
      return _stateListCachedHeights[index];
    }

    private void OnStatesReordered(ReorderableList list, int a, int b) {
      foreach (var componentEditor in _componentEditors) {
        var dataArray = componentEditor.serializedObject.FindProperty(StateMachineDefinitionComponent.PER_STATE_DATA_PROPERTY);
        if (dataArray == null) {
          continue;
        }

        dataArray.MoveArrayElement(a, b);
        dataArray.serializedObject.ApplyModifiedProperties();
      }
    }

    private void OnStateAdded(ReorderableList list) {
      var states = list.serializedProperty;
      var newStateIndex = states.arraySize;

      states.InsertArrayElementAtIndex(newStateIndex);
      var newState = states.GetArrayElementAtIndex(newStateIndex);

      var stateId = newState.FindPropertyRelative(StateDefinition.PROPERTY_ID);
      var stateName = newState.FindPropertyRelative(StateDefinition.PROPERTY_NAME);

      var nextStateId = serializedObject.FindProperty(StateMachineDefinition.NEXT_STATE_ID_PROP);

      stateId.intValue = nextStateId.intValue++;

      int nameSuffix = 1;
      string namePrefix = "State ";
      while (true) {
        stateName.stringValue = namePrefix + nameSuffix;

        bool anyConflicts = false;
        for (int i = 0; i < newStateIndex; i++) {
          var otherElementName = list.serializedProperty.GetArrayElementAtIndex(i).FindPropertyRelative(nameof(StateDefinition.Name)).stringValue;
          if (otherElementName == stateName.stringValue) {
            anyConflicts = true;
            break;
          }
        }

        if (!anyConflicts) {
          break;
        }

        nameSuffix++;
      }
    }

    #endregion

    #region TRANSITIONS PAGE

    private StateMachineLayerDefinition _transitionLayer;

    public void DrawTransitionsPage() {
      if (target.Layers.Count > 1) {
        using (var check = new EditorGUI.ChangeCheckScope()) {
          _transitionLayer = SelectLayer(_transitionLayer, new GUIContent("Editing Layer"));

          if (check.changed) {
            _transitionList = null;
          }
        }

        GUILayout.Space(15);
      }

      GUILayout.Label("Default Transition", EditorStyles.boldLabel);

      SerializedProperty selectedLayerProp = null;
      var layers = serializedObject.FindProperty(StateMachineDefinition.LAYERS_PROP);
      for (int i = 0; i < layers.arraySize; i++) {
        var layerDef = layers.GetArrayElementAtIndex(i);
        var layerId = layerDef.FindPropertyRelative(nameof(StateMachineLayerDefinition.Id));

        if (layerId.intValue == _transitionLayer.Id) {
          selectedLayerProp = layerDef;
          break;
        }
      }

      var defaultTransition = selectedLayerProp.FindPropertyRelative(nameof(StateMachineLayerDefinition.DefaultTransition));
      EditorGUILayout.PropertyField(defaultTransition, includeChildren: true);

      if (_transitionList == null) {
        _transitionList = new ReorderableList(serializedObject, selectedLayerProp.FindPropertyRelative(nameof(StateMachineLayerDefinition.TransitionOverrides)));
        _transitionList.drawHeaderCallback = DrawTransitionList;
        _transitionList.elementHeightCallback = TransitionElementHeight;
        _transitionList.drawElementCallback = DrawTransitionElement;
      }

      GUILayout.Space(30);

      _transitionList.DoLayoutList();
    }

    private void DrawTransitionList(Rect rect) {
      EditorGUI.LabelField(rect, "Custom Transitions");
    }

    private void DrawTransitionElement(Rect rect, int index, bool isActive, bool isFocused) {
      EditorGUI.PropertyField(rect, _transitionList.serializedProperty.GetArrayElementAtIndex(index), includeChildren: true);
    }

    private float TransitionElementHeight(int index) {
      return EditorGUI.GetPropertyHeight(_transitionList.serializedProperty.GetArrayElementAtIndex(index), includeChildren: true) + 5;
    }

    #endregion

    #region LAYERS PAGE

    private void DrawLayersPage() {
      _layersList.DoLayoutList();
    }

    private void DrawLayersHeader(Rect rect) {
      EditorGUI.LabelField(rect, "Layers");
    }

    private void DrawLayer(Rect rect, int index, bool isActive, bool isFocused) {
      var layerProp = _layersList.serializedProperty.GetArrayElementAtIndex(index);
      var layerNameProp = layerProp.FindPropertyRelative(nameof(StateMachineLayerDefinition.Name));

      Rect labelRect = rect;
      labelRect.width = EditorGUIUtility.labelWidth;

      Rect propertyRect = rect;
      propertyRect.width -= labelRect.width;
      propertyRect.x += labelRect.width;

      EditorGUI.LabelField(labelRect, layerNameProp.name);

      using (new EditorGUI.DisabledGroupScope(layerNameProp.stringValue == "Main"))
      using (var check = new EditorGUI.ChangeCheckScope()) {
        string newValue = EditorGUI.DelayedTextField(propertyRect, layerNameProp.stringValue).Trim();
        newValue = StateUtils.TryConvertToValidStateName(newValue);

        if (check.changed && newValue != null) {
          bool anyConflict = false;
          for (int i = 0; i < _layersList.serializedProperty.arraySize; i++) {
            if (i == index) continue;

            var otherProp = _layersList.serializedProperty.GetArrayElementAtIndex(i);
            var otherNameProp = otherProp.FindPropertyRelative(nameof(StateMachineLayerDefinition.Name));
            if (otherNameProp.stringValue == newValue) {
              anyConflict = true;
              break;
            }
          }

          if (!anyConflict) {
            layerNameProp.stringValue = newValue;
          }
        }
      }
    }

    string[] _layerContent;
    private StateMachineLayerDefinition SelectLayer(StateMachineLayerDefinition def, GUIContent label) {
      if (target.Layers.Count == 1) {
        return target.Layers[0];
      }

      if (_layerContent == null || _layerContent.Length != target.Layers.Count) {
        _layerContent = new string[target.Layers.Count];
      }

      int selectedIndex = 0;
      for (int i = 0; i < _layerContent.Length; i++) {
        _layerContent[i] = target.Layers[i].Name;
        if (def.Name == _layerContent[i]) {
          selectedIndex = i;
        }
      }

      selectedIndex = EditorGUILayout.Popup(label, selectedIndex, _layerContent);
      return target.Layers[selectedIndex];
    }

    private bool CanRemoveLayer(ReorderableList list) {
      return list.serializedProperty.arraySize > 1;
    }

    private void AddLayer(ReorderableList list) {
      int insertIndex = list.serializedProperty.arraySize;
      list.serializedProperty.InsertArrayElementAtIndex(insertIndex);
      var newElement = list.serializedProperty.GetArrayElementAtIndex(insertIndex);

      var idProp = newElement.FindPropertyRelative(nameof(StateMachineLayerDefinition.Id));
      var nameProp = newElement.FindPropertyRelative(nameof(StateMachineLayerDefinition.Name));

      var nextIdProp = serializedObject.FindProperty(StateMachineDefinition.NEXT_LAYER_ID_PROP);
      idProp.intValue = nextIdProp.intValue++;

      int nameSuffix = 1;
      string namePrefix = "Layer";
      while (true) {
        nameProp.stringValue = namePrefix + " " + nameSuffix;

        bool anyConflicts = false;
        for (int i = 0; i < insertIndex; i++) {
          var otherElementName = list.serializedProperty.GetArrayElementAtIndex(i).FindPropertyRelative(nameof(StateMachineLayerDefinition.Name)).stringValue;
          if (otherElementName == nameProp.stringValue) {
            anyConflicts = true;
            break;
          }
        }

        if (!anyConflicts) {
          break;
        }

        nameSuffix++;
      }
    }

    private void RemoveLayer(ReorderableList list) {
      var layerToRemove = list.serializedProperty.GetArrayElementAtIndex(list.index);
      var layerName = layerToRemove.FindPropertyRelative(nameof(StateMachineLayerDefinition.Name));

      if (layerName.stringValue == "Main") {
        return;
      }

      int desiredLength = list.serializedProperty.arraySize - 1;
      while (list.serializedProperty.arraySize != desiredLength) {
        list.serializedProperty.DeleteArrayElementAtIndex(list.index);
      }
    }

    #endregion

    #region COMPONENTS PAGE

    [NonSerialized]
    private UnityEditor.Editor _draggedEditor;
    public void DrawComponentsPage() {
      if (Event.current.type == EventType.DragUpdated) {
        UnityEngine.Object draggedObject = DragAndDrop.objectReferences.FirstOrDefault();

        if (draggedObject != null) {
          foreach (var editor in _componentEditors) {
            if (editor.target == draggedObject) {
              _draggedEditor = editor;
            }
          }
        }

        Repaint();
      }

      List<float> yPositions = new List<float>();

      foreach (var editor in _componentEditors) {
        var target = editor.target as StateMachineDefinitionComponent;

        Rect r = GUILayoutUtility.GetRect(0, EditorGUIUtility.singleLineHeight);
        r.x -= 12;
        r.width += 12;

        yPositions.Add(r.yMin);

        target.IsExpanded = EditorGUI.InspectorTitlebar(r, target.IsExpanded, editor);

        if (target.IsExpanded) {
          editor.OnInspectorGUI();
        }

        GUILayout.Space(4);
      }

      Rect afterRect = GUILayoutUtility.GetRect(0, 0);
      yPositions.Add(afterRect.yMin);

      int GetClosestIndex() {
        int closestIndex = 0;
        for (int i = 1; i < yPositions.Count; i++) {
          if (Mathf.Abs(Event.current.mousePosition.y - yPositions[i]) < Mathf.Abs(Event.current.mousePosition.y - yPositions[closestIndex])) {
            closestIndex = i;
          }
        }
        return closestIndex;
      }

      if (Event.current.type == EventType.Repaint && _draggedEditor != null) {
        float closestY = yPositions[GetClosestIndex()];

        Handles.color = new Color(0.0f, 0.0f, 1.0f);
        Handles.DrawAAPolyLine(6, new Vector2(afterRect.xMin, closestY), new Vector2(afterRect.xMax, closestY));
        DragAndDrop.visualMode = DragAndDropVisualMode.Move;
      }

      if ((Event.current.type == EventType.DragPerform || Event.current.type == EventType.DragExited) && _draggedEditor != null) {
        //Apply drag and drop

        int indexOfDragged = _componentEditors.IndexOf(_draggedEditor);
        int insertIndex = GetClosestIndex();

        if (insertIndex > indexOfDragged) {
          insertIndex--;
        }

        var component = _draggedEditor.target as StateMachineDefinitionComponent;

        EditorApplication.delayCall += () => {
          target.Components.RemoveAt(indexOfDragged);
          target.Components.Insert(insertIndex, component);
        };

        _draggedEditor = null;
      }

      GUILayout.Space(10);

      using (new GUILayout.HorizontalScope()) {
        GUILayout.FlexibleSpace();
        bool shouldAdd = GUILayout.Button("Add Component", GUILayout.Height(25));
        GUILayout.FlexibleSpace();

        if (shouldAdd) {
          GenericMenu menu = new GenericMenu();

          Dictionary<string, int> _prevOrder = new Dictionary<string, int>();

          foreach (var tuple in TypeCache.GetTypesDerivedFrom<StateMachineDefinitionComponent>().
                                Where(t => !t.IsAbstract).
                                Select(type => (type, attr: type.GetCustomAttribute<AddComponentMenu>())).
                                Select(tuple => (tuple.type, name: tuple.attr?.componentMenu ?? tuple.type.Name, order: tuple.attr?.componentOrder ?? 0)).
                                OrderBy(tuple => tuple.order).
                                ThenBy(tuple => tuple.name)) {

            int prevOrder = -1000;
            string parent = tuple.name;
            while (true) {
              if (parent == "") {
                prevOrder = -1000;
                break;
              }

              parent = StateUtils.GetParentState(parent);
              if (_prevOrder.TryGetValue(parent, out prevOrder)) {
                break;
              }
            }

            if (prevOrder != -1000) {
              if (prevOrder / 100 != tuple.order / 100) {
                if (parent == "") {
                  menu.AddSeparator(parent);
                } else {
                  menu.AddSeparator(parent + "/");
                }
              }
            }

            parent = tuple.name;
            while (true) {
              if (parent == "") {
                break;
              }
              parent = StateUtils.GetParentState(parent);
              _prevOrder[parent] = tuple.order;
            }

            bool disallowMultiple = tuple.type.GetCustomAttribute<DisallowMultipleComponent>() != null;
            if (disallowMultiple && target.Components.Any(c => c.GetType() == tuple.type)) {
              menu.AddDisabledItem(new GUIContent(tuple.name));
            } else {
              menu.AddItem(new GUIContent(tuple.name), on: false, () => {
                EditorApplication.delayCall += () => {
                  serializedObject.ApplyModifiedProperties();

                  target.AddComponent(tuple.type);

                  serializedObject.Update();

                  Repaint();
                };
              });
            }
          }
          menu.ShowAsContext();
        }
      }
    }

    #endregion

    private void DrawToolbar() {
      var options = new GUILayoutOption[] { GUILayout.ExpandWidth(false), GUILayout.Height(21) };

      var statesContent = new GUIContent("States");
      var transitionsContent = new GUIContent("Transitions");
      var componentsContent = new GUIContent("Components");
      var layersContent = new GUIContent("Layers");
      var refreshContent = EditorGUIUtility.IconContent("d_Refresh");

      float GetWidth(GUIContent content, GUIStyle style) {
        return style.CalcSize(content).x;
      }

      void DrawToolbarButton(Rect rect, GUIContent title, PageType targetPage, GUIStyle style) {
        using (var check = new EditorGUI.ChangeCheckScope()) {
          bool isPressed = Page == targetPage;
          isPressed = GUI.Toggle(rect, isPressed, title, style);

          if (check.changed) {
            Page = targetPage;
          }
        }
      }

      GUILayout.Space(5);

      Rect rr = GUILayoutUtility.GetRect(0, 20);

      float statesWidth = GetWidth(statesContent, EditorStyles.miniButtonLeft);
      float transitionsWidth = GetWidth(transitionsContent, EditorStyles.miniButtonMid);
      float componentsWidth = GetWidth(componentsContent, EditorStyles.miniButtonMid);
      float layersWidth = GetWidth(layersContent, EditorStyles.miniButtonRight);
      float refreshWidth = GetWidth(refreshContent, EditorStyles.miniButton);

      float extraSpace = rr.width;
      extraSpace -= statesWidth + transitionsWidth + componentsWidth + layersWidth;
      extraSpace -= refreshWidth;
      if (extraSpace < 0) {
        extraSpace = 0;
      }

      float extraAfter = Mathf.Max(0, (extraSpace - refreshWidth) / 2);
      float extraBefore = extraSpace - extraAfter;

      rr.x += extraBefore;
      rr.width = statesWidth;
      DrawToolbarButton(rr, statesContent, PageType.States, EditorStyles.miniButtonLeft);
      rr.x += rr.width;
      rr.width = transitionsWidth;
      DrawToolbarButton(rr, transitionsContent, PageType.Transitions, EditorStyles.miniButtonMid);
      rr.x += rr.width;
      rr.width = componentsWidth;
      DrawToolbarButton(rr, componentsContent, PageType.Components, EditorStyles.miniButtonMid);
      rr.x += rr.width;
      rr.width = layersWidth;
      DrawToolbarButton(rr, layersContent, PageType.Layers, EditorStyles.miniButtonRight);

      if (target.DoesDataNeedBaking) {
        rr.x += rr.width;
        rr.x += extraAfter;
        rr.width = refreshWidth;
        if (GUI.Button(rr, refreshContent, EditorStyles.miniButton)) {
          target.BakeData();
        }
      }
    }
  }
}
