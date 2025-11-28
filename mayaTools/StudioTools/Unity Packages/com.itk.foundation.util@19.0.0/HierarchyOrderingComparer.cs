using System;
using System.Collections.Generic;
using UnityEngine;

namespace ITK
{
    /// <summary>
    /// Compares the hierarchy order of two transforms.  When used for sorting, will sort
    /// transforms in the order they are seen in the hierarchy view, with elements near
    /// the top of the hierarchy appearing in the list before elements near the bottom.
    /// Parent transforms also appear in the list before their children.
    /// 
    /// Note that this comparer ignores root-level ordering, two transforms that have
    /// different roots will always compare equal to each other.
    /// </summary>
    public class HierarchyOrderingComparer : IComparer<Transform>, IComparer<GameObject>
    {
        public static readonly HierarchyOrderingComparer Default = new HierarchyOrderingComparer();

        private static List<Transform> _tempPathA = new List<Transform>();
        private static List<Transform> _tempPathB = new List<Transform>();

        public int Compare(GameObject gameObjectA, GameObject gameObjectB) 
        {
            return Compare(gameObjectA.transform, gameObjectB.transform);
        }

        public int Compare(Transform childA, Transform childB) 
        {
            //Early out if the roots are different, cannot compare        
            if (childA.root != childB.root)
            {
                return 0;
            }

            //Also early out if the transforms are the same
            if (childA == childB)
            {
                return 0;
            }

            try
            {
                //Build the paths from child to root for each transform
                while (childA != null)
                {
                    _tempPathA.Add(childA);
                    childA = childA.parent;
                }

                while (childB != null)
                {
                    _tempPathB.Add(childB);
                    childB = childB.parent;
                }

                //We will iterate backwards from root to child
                //We skip the first element in the path because we already know the
                //roots are the same
                int indexA = _tempPathA.Count - 2;
                int indexB = _tempPathB.Count - 2;
                while (true)
                {
                    //If the A path has run out, that means that A is an ancestor of B, and so A comes first in the hierarchy ordering
                    if (indexA < 0)
                    {
                        return -1;
                    }

                    //If the B path has run out, that means that B is an ancestor of A, and so B comes first in the hierarchy ordering
                    if (indexB < 0)
                    {
                        return 1;
                    }

                    Transform transformA = _tempPathA[indexA];
                    Transform transformB = _tempPathB[indexB];

                    if (transformA != transformB)
                    {
                        //The younger sibling is the one that comes first in the hierarchy ordering
                        return transformA.GetSiblingIndex() - transformB.GetSiblingIndex();
                    }

                    indexA--;
                    indexB--;
                }
            }
            finally
            {
                _tempPathA.Clear();
                _tempPathB.Clear();
            }
        }
    }
}
