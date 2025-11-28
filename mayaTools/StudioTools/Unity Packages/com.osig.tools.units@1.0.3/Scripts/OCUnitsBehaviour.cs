using UnityEngine;

namespace OSIG.Tools.Units {

  /// <summary>
  /// A pre-made class that implenents IOCUnitsContextCache for you.  You can inherit
  /// from this class in order to gain a UnitsContext that you can use to do OCValue
  /// operations.
  /// </summary>
  public abstract class OCUnitsBehaviour : MonoBehaviour, IOCUnitsContextCache {

    private OCUnitsContext _cachedContext = new OCUnitsContext();
    public OCUnitsContext UnitsContext {
      get {
        _cachedContext.UpdateIfDirty(gameObject);
        return _cachedContext;
      }
    }

    public void OnUnitsContextDirtied() {
      _cachedContext.Dirty();
    }

    protected virtual void OnTransformParentChanged() {
      OnUnitsContextDirtied();
    }
  }
}
