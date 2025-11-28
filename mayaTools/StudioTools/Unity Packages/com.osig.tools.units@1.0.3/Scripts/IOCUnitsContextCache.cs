
namespace OSIG.Tools.Units {

  /// <summary>
  /// Implement this interface on a MonoBehaviour to get callbacks whenever
  /// the Units context has changed for your GameObject.  You can use this
  /// to mark your own saved context as dirty, or to recalculate it in order
  /// to ensure it is up to date.
  /// </summary>
  public interface IOCUnitsContextCache {

    void OnUnitsContextDirtied();
  }
}
