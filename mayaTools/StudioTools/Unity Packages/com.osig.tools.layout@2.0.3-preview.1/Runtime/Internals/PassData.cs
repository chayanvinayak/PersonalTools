// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

using UnityEngine;

namespace OSIG.Tools.Layout.Internals {

  public struct Pass1Data<T> where T : struct, IAttachStruct {
    public int Length;

    public RBuffer<T> Data;
    public RBuffer<Vector3> MinSizes;
    public RBuffer<Vector3> MaxSizes;

    public float Time;
    public int Frame;
  }

  public struct Pass2Data<T> where T : struct, IAttachStruct {
    public int Length;

    public RBuffer<T> Data;
    public RBuffer<Vector3> MinSizes;
    public RBuffer<Vector3> MaxSizes;
    public RWBuffer<Vector3> ProposedSizes;

    public float Time;
    public int Frame;
  }

  public struct Pass3Data<T> where T : struct, IAttachStruct {
    public int Length;

    public RBuffer<T> Data;
    public RBuffer<Vector3> MinSizes;
    public RBuffer<Vector3> MaxSizes;
    public RBuffer<Vector3> ProposedSizes;
    public RBuffer<Vector3> FinalSizes;

    public float Time;
    public int Frame;
  }

  public struct Pass4Data<T> where T : struct, IAttachStruct {
    public int Length;

    public RBuffer<T> Data;
    public RBuffer<Vector3> MinSizes;
    public RBuffer<Vector3> MaxSizes;
    public RBuffer<Vector3> ProposedSizes;
    public RBuffer<Vector3> FinalSizes;
    public RWBuffer<LayoutTransform> Transforms;

    public float Time;
    public int Frame;
  }
}
