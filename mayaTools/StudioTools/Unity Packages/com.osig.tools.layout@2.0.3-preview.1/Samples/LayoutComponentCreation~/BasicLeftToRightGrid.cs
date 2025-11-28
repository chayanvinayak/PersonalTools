using UnityEngine;
using OSIG.Tools.Layout;
using OSIG.Tools.Layout.Internals;

/// <summary>
/// This class shows you how you can use OCLayoutComponentFixedSizeWithPadding to make a
/// basic but reactive layout component with a small amount of code.
/// </summary>
public class BasicLeftToRightGrid : OCLayoutComponentFixedSizeWithPadding {

  /// <summary>
  /// The number of grid cells in the X and Y dimension
  /// </summary>
  public Vector2Int GridSize = new Vector2Int(3, 3);

  //The size in meters of each grid cell
  public Vector2 CellSize = new Vector2(1, 1);

  public override Vector3 GetFixedSize() {
    //The FixedSize base component asks us to calculate our size.  We can easily
    //calculate the total amount of size we need by multiplying the number of
    //grid cells by the size of each cell.
    return CellSize * GridSize;
  }

  public override void ArrangeChildren(Pass4Data<OCLayoutInset.AttachStruct> children, LayoutTransform transform) {
    //During the layout process we will be asked to arrange our children.  We are provided the list of children,
    //as well as our own final layout information.

    //We want to lay out children starting from the top-left grid cell
    Vector2Int cellPosition = new Vector2Int(0, GridSize.y - 1);

    //Loop through each child one at a time to calculate their transform.  The order of children
    //is always the same as the order you see in the hierarchy
    for (int i = 0; i < children.Length; i++) {
      //We calculate the transform given a position and size.
      children.Transforms[i] = LayoutTransform.PositionWithSize(cellPosition * CellSize - GridSize * CellSize * 0.5f + CellSize * 0.5f, CellSize);

      //After that, we move over to the next cell to the right.  If we reach the end of the grid we
      //move one cell down and restart at the left cell
      cellPosition.x++;
      if (cellPosition.x == GridSize.x) {
        cellPosition.x = 0;
        cellPosition.y--;
      }
    }
  }
}
