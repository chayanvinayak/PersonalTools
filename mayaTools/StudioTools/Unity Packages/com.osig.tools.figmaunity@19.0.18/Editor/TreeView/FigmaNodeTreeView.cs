using System;
using System.Collections.Generic;
using System.Linq;
using UnityEditor.IMGUI.Controls;
using UnityEngine;

namespace FigmaUnity
{
    class FigmaNodeTreeView : TreeView
    {
        private static List<TreeViewItem> _previousTreeViewItems = new List<TreeViewItem>();

        private readonly List<TreeViewItem> _treeViewItems;
        public Action<IList<int>> TreeSelectionChanged;
        public Action<int> TreeDoubleClickedItem;


        public FigmaNodeTreeView(TreeViewState treeViewState, List<TreeViewItem> treeViewItems)
            : base(treeViewState)
        {
            _treeViewItems = treeViewItems;
            Reload();
        }

        protected override TreeViewItem BuildRoot()
        {
            // BuildRoot is called every time Reload is called to ensure that TreeViewItems 
            // are created from data. Here we just create a fixed set of items, in a real world example
            // a data model should be passed into the TreeView and the items created from the model.

            var newTree = !_previousTreeViewItems.SequenceEqual(_treeViewItems);

            // This section illustrates that IDs should be unique and that the root item is required to 
            // have a depth of -1 and the rest of the items increment from that.
            var root = new TreeViewItem { id = 0, depth = -1, displayName = "Nodes" };

            //todo: this is a hack to get around SetupParentsAndChildrenFromDepths reporting incorrect values on second run
            var treeViewItems = _treeViewItems.Select(treeViewItem =>
                    new TreeViewItem(treeViewItem.id, treeViewItem.depth, treeViewItem.displayName)).Skip(1)
                .ToList();

            // Utility method that initializes the TreeViewItem.children and -parent for all items.
            SetupParentsAndChildrenFromDepths(root, treeViewItems);

            _previousTreeViewItems = _treeViewItems;
            //expand root nodes if this is a new tree. otherwise preserve state
            if (newTree)
            {
                var depth1Nodes = treeViewItems.Where(item => item.depth == 0).Select(x => x.id).ToList();
                SetExpanded(depth1Nodes);
            }

            // Return root of the tree
            return root;
        }

        public override void OnGUI(Rect rect)
        {
            base.OnGUI(rect);
        }

        protected override IList<TreeViewItem> BuildRows(TreeViewItem root)
        {
            return base.BuildRows(root);
        }

        protected override bool CanMultiSelect(TreeViewItem item)
        {
            return false;
        }

        protected override void SelectionChanged(IList<int> selectedIds)
        {
            TreeSelectionChanged?.Invoke(selectedIds);
        }

        protected override void DoubleClickedItem(int id)
        {
            TreeDoubleClickedItem?.Invoke(id);
        }
    }
}