// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using UnityEngine;

namespace OSIG.Tools.Layout {

  /// <summary>
  /// The IOCLayoutComponent interface defines a collection of getters and methods that can be
  /// used to interact with any layout component in a generic way.  It is also used during callbacks
  /// and to convey information to listeners.
  /// 
  /// An IOCLayoutComponent defines a bounding box that is axis aligned to the local
  /// space of the transform it is attached to.
  /// </summary>
  public interface IOCLayoutComponent {

    Vector3 CurrentSize { get; }
    Vector3 CurrentPosition { get; }
    Quaternion? CurrentRotation { get; }
    Vector3? CurrentScale { get; }

    /// <summary>
    /// Whether or not this layout component is considered the root.  The root
    /// component is any component with no layout component as its direct parent.
    /// </summary>
    bool IsRoot { get; }

  }
}
