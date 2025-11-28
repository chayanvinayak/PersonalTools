using UnityEngine;

namespace OSIG.Tools.Units {

  /// <summary>
  /// Represents a context object that is able to convert from OCUnits
  /// values to world-space Meters.
  /// </summary>
  public interface IOCUnitsContext {

    /// <summary>
    /// Whether or not the context is dirty and needs to be updated.
    /// </summary>
    bool IsDirty { get; }

    /// <summary>
    /// Mark the context as dirty.
    /// </summary>
    void Dirty();

    /// <summary>
    /// Updates the context with the given GameObject, but only if
    /// the context is currently dirty.
    /// </summary>
    void UpdateIfDirty(GameObject target);

    /// <summary>
    /// Gets the conversion ratio of the provided units to world-space Meters.
    /// Multiplying a raw value by the returned ratio will convert any raw
    /// value to world-space Meters.
    /// </summary>
    float GetConversionRatio(OCUnits Units);
  }
}
