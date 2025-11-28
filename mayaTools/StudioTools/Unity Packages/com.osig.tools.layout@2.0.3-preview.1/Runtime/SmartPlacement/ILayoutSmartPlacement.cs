// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

namespace OSIG.Tools.Layout.SmartPlacement {

  public interface ILayoutSmartPlacement {

    /// <summary>
    /// Begins smart placement using this placement object.  The smart placement
    /// will begin targeting the provided layout object, which will be smart placed
    /// as a child of the smart placement instance.
    /// 
    /// This method returns a PlacementHandle, which can be used to control the
    /// smart placement.  To conclude the smart placement, call EndPlacement
    /// on the returned PlacementHandle.
    /// </summary>
    PlacementHandle BeginSmartPlacement(OCLayoutComponentBase target, bool useDefaultAttachData = true);

  }
}
