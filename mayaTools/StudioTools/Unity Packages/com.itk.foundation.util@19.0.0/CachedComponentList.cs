using System.Collections.Generic;
using UnityEngine;

namespace ITK
{
    public class CachedComponentList<T> : List<T> 
    {
        public void Refresh(MonoBehaviour componentContainer)
        {
            Clear();
            componentContainer.GetComponents(this);
        }
    }
}
