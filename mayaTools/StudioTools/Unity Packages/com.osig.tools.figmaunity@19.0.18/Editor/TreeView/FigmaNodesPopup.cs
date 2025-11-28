namespace FigmaUnity
{
    using System;
    using System.Collections.Generic;
    using UnityEditor;
    using UnityEditor.IMGUI.Controls;
    using UnityEngine;

    public class FigmaNodesPopup : PopupWindowContent
    {
        public readonly List<TreeViewItem> _treeViewItems;

        public readonly TreeViewState _state;

        public readonly string _fileName;

        public Action<IList<int>> TreeSelectionChanged;

        public Action<int> TreeDoubleClickedItem;

        public float width;

        public float height;

        public FigmaNodesPopup(List<TreeViewItem> treeViewItems, TreeViewState state, string fileName)
        {
            _treeViewItems = treeViewItems;
            _state = state;
            _fileName = fileName;
            width = EditorGUIUtility.currentViewWidth - 50;
            height = 400;
        }

        public override Vector2 GetWindowSize()
        {
            return new Vector2(width, height);
        }

        private FigmaNodeTreeView _figmaNodeTreeView;

        internal SearchField _searchField;

        public override void OnGUI(Rect rect)
        {
            GUILayout.Label(_fileName, EditorStyles.boldLabel);
            DoToolbar();
            DoTreeView();
        }

        public override void OnOpen()
        {

            _figmaNodeTreeView = new FigmaNodeTreeView(_state, _treeViewItems);
            _figmaNodeTreeView.TreeSelectionChanged += (evt) =>
            {
                //propagate up
                TreeSelectionChanged?.Invoke(evt);
            };
            _figmaNodeTreeView.TreeDoubleClickedItem += i =>
            {
                //propagate up
                TreeDoubleClickedItem?.Invoke(i);
                editorWindow.Close();
            };
            //this.editorWindow.minSize = new Vector2(5000, 5000);
            _searchField = new SearchField();
            _searchField.downOrUpArrowKeyPressed += _figmaNodeTreeView.SetFocusAndEnsureSelectedItem;
        }

        internal void DoToolbar()
        {
            GUILayout.Width(3000);
            GUILayout.ExpandWidth(true);
            GUILayout.BeginHorizontal(EditorStyles.toolbar);
            GUILayout.Space(100);
            GUILayout.FlexibleSpace();
            _figmaNodeTreeView.searchString = _searchField.OnToolbarGUI(_figmaNodeTreeView.searchString);
            GUILayout.EndHorizontal();
        }

        internal void DoTreeView()
        {
            Rect rect = GUILayoutUtility.GetRect(100, 100, height, width);
            _figmaNodeTreeView.OnGUI(rect);
        }

        public override void OnClose()
        {
        }
    }
}
