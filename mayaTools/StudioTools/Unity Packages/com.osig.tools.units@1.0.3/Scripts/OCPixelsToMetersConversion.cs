
namespace OSIG.Tools.Units {

  public enum OCPixelsToMetersConversion {
    /// <summary>
    /// When using this mode, a pixel is given a uniform world size regardless of context.
    /// </summary>
    PixelsToMeters,

    /// <summary>
    /// When using this mode, a pixel is first converted to degrees, and then converted to meters
    /// using the current degrees-to-meters conversion.
    /// </summary>
    PixelsPerDegree
  }
}
