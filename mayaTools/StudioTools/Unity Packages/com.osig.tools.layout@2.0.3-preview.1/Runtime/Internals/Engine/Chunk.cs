// (c) Meta Platforms, Inc. and affiliates. Confidential and proprietary.

namespace OSIG.Tools.Layout.Engine {

  internal struct Chunk {
    public int TypeIndex;
    public ComponentBuffer Buffer;

    public Chunk(int typeIndex, int capacity = 32) {
      TypeIndex = typeIndex;
      Buffer = new ComponentBuffer(capacity);
    }
  }
}
