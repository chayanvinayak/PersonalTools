using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEditor;
using UnityEditor.EditorTools;
using OSIG.Tools.Layout;
using OSIG.Tools.Units;
using UnityEngine.UI;
using System.Reflection;

using System.Linq;


namespace OSIG.Tools.Layout {
  public struct LineRect {
    public LineRect(Transform Xform) : this() {
      PairedTransform = Xform;
      rectlines = null;
      Vector3 transformSize = DSToolUtilities.GetTransformSize(Xform);
      RectSize = new Vector3(transformSize.x * 0.5f, transformSize.y * 0.5f, Xform.localPosition.z);
      Vector3 rectPos = Xform.position;//this is used if LineRect is paired with root transform
      if (PairedTransform.parent != null) {
        rectPos = PairedTransform.parent.InverseTransformPoint(Xform.position);
      }
      corner1 = new Vector3(rectPos.x + rectSize.x, rectPos.y + rectSize.y, rectSize.z); // Top Left
      corner2 = new Vector3(rectPos.x + -rectSize.x, rectPos.y + rectSize.y, rectSize.z); // Top Right
      corner3 = new Vector3(rectPos.x + -rectSize.x, rectPos.y + -rectSize.y, rectSize.z); // Bottom Right
      corner4 = new Vector3(rectPos.x + rectSize.x, rectPos.y + -rectSize.y, rectSize.z); // Bottom Left
      if (PairedTransform.parent != null)//Otherwise LineRect.Center starts at origin
      {
        center = Xform.parent.InverseTransformPoint(Xform.position);
      }

      LayoutComponent = Xform.GetComponent<OCLayoutComponentBase>();
      UpdateRectlines();

      LineThicknesses = new int[4] { 1, 1, 1, 1 };
    }
    public Transform PairedTransform;
    public object this[string propertyName] {
      get {
        // probably faster without reflection:
        // like:  return Properties.Settings.Default.PropertyValues[propertyName]
        // instead of the following
        var myType = typeof(LineRect);
        PropertyInfo myPropInfo = myType.GetProperty(propertyName);
        return myPropInfo.GetValue(this, null);
      }
      set {
        var myType = typeof(LineRect);
        PropertyInfo myPropInfo = myType.GetProperty(propertyName);
        myPropInfo.SetValue(this, value, null);
      }
    }

    public List<Neighbor> Neighbors;
    public List<Vector3> CurrentSnaplines;
    public Vector3[] SnapTargetLines;
    public Vector3 GetCornerPositionByIndex(int cornerIndex) {
      Vector3 cornerPosition = Vector3.zero;
      switch (cornerIndex) {
        case 1:
          cornerPosition = Corner1;
          break;
        case 2:
          cornerPosition = Corner2;
          break;
        case 3:
          cornerPosition = Corner3;
          break;
        case 4:
          cornerPosition = Corner4;
          break;
      }
      return cornerPosition;
    }
    public void SetCornerByIndex(int corner, Vector3 value) {
      switch (corner) {

        case 1:
          Corner1 = value;
          break;
        case 2:
          Corner2 = value;
          break;
        case 3:
          Corner3 = value;
          break;
        case 4:
          Corner4 = value;
          break;
      }
      UpdateCenterAndLines();
    }
    //public void SetCenter(Vector3 newCenter)
    //{
    //    Center = newCenter;
    //    //CornersFromCenterAndSize();
    //}

    private Vector3 center;
    ///<summary>
    ///LineRect's position in parent space
    ///</summary>
    public Vector3 Center {
      get {
        return center;
      }
      set {
        center = value;
        //CornersFromCenterAndSize(); will cause loop
      }
    }
    private Vector3 rectSize;
    public Vector3 RectSize {
      get {
        return UpdateRectSize();
      }
      set {
        rectSize = value;
        CornersFromCenterAndSize();
      }
    }

    private void UpdateCenterAndLines() {
      Vector3 newValue = (Corner1 + Corner2 + Corner3 + Corner4) / 4;
      Center = newValue;

      UpdateRectlines();
    }
    public void UpdateRectlines() {
      Vector3[] newRectLines = new Vector3[]
      {
             Corner1,
             Corner2,
             Corner2,
             Corner3,
             Corner3,
             Corner4,
             Corner4,
             Corner1
      };
      Rectlines = newRectLines;
    }

    public void CornersFromCenterAndSize() {
      if (PairedTransform.parent != null)//Corners in the space of the pairedTransform parent
      {
        Corner1 = PairedTransform.parent.InverseTransformPoint(new Vector3(rectSize.x, rectSize.y, rectSize.z)); // Top Left
        Corner2 = PairedTransform.parent.InverseTransformPoint(new Vector3(-rectSize.x, rectSize.y, rectSize.z)); // Top Right
        Corner3 = PairedTransform.parent.InverseTransformPoint(new Vector3(-rectSize.x, -rectSize.y, rectSize.z)); // Bottom Right
        Corner4 = PairedTransform.parent.InverseTransformPoint(new Vector3(rectSize.x, -rectSize.y, rectSize.z)); // Bottom Left
      } else//if this LineRect is on a root transform, corners are in local space
        {
        Corner1 = new Vector3(rectSize.x, rectSize.y, rectSize.z); // Top Left
        Corner2 = new Vector3(-rectSize.x, rectSize.y, rectSize.z); // Top Right
        Corner3 = new Vector3(-rectSize.x, -rectSize.y, rectSize.z); // Bottom Right
        Corner4 = new Vector3(rectSize.x, -rectSize.y, rectSize.z); // Bottom Left
      }
      UpdateCenterAndLines();
    }

    private Vector3 UpdateRectSize() {
      Vector3 newRectSize = Vector3.zero;
      newRectSize.x = Mathf.Abs(Corner3.x - Corner1.x);
      newRectSize.y = Mathf.Abs(Corner3.y - Corner1.y);
      return newRectSize;
    }
    private Vector3 corner1; // Top Left
    public Vector3 Corner1 {
      get => corner1;
      private set {
        corner1 = value;
        corner4.x = corner1.x;
        corner2.y = corner1.y;
      }
    }
    private Vector3 corner2; // Top Right
    public Vector3 Corner2 {
      get => corner2;
      private set {
        corner2 = value;
        corner3.x = corner2.x;
        corner1.y = corner2.y;
      }
    }
    private Vector3 corner3; // Bottom Right
    public Vector3 Corner3 {
      get => corner3;
      private set {
        corner3 = value;
        corner2.x = corner3.x;
        corner4.y = corner3.y;
      }
    }
    private Vector3 corner4; // Bottom Left
    public Vector3 Corner4 {
      get => corner4;
      private set {
        corner4 = value;
        corner1.x = corner4.x;
        corner3.y = corner4.y;
      }
    }

    private Vector3[] rectlines;
    public Vector3[] Rectlines {
      get => rectlines;
      set => rectlines = value;
    }

    public OCLayoutComponentBase LayoutComponent;
    private List<int> editableCorners;
    public List<int> EditableCorners {
      get {
        return UpdateEditableCorners();
      }
      set => editableCorners = value;
    }
    public int[] LineThicknesses;

    private List<int> UpdateEditableCorners() {
      List<int> newEditableCorners = new List<int> { 1, 2, 3, 4 };
      if (LayoutComponent != null) {
        if (LayoutComponent.GetType() == typeof(OCLayoutStack)
            || LayoutComponent.GetType() == typeof(OCLayoutInset)) {
          newEditableCorners = new List<int>();
          return newEditableCorners;
        }
        OCInsetAttachData data = LayoutComponent.GetAttachData() as OCInsetAttachData;
        if (data != null) {
          if (data.GetType() == typeof(OCStackAttachData)) {
            newEditableCorners = new List<int>();
            List<int> Xcorners = EditableCornersPerAxis(data.GetXAlignment(), 0);
            List<int> Ycorners = EditableCornersPerAxis(data.GetYAlignment(), 1);

            foreach (int corner in Ycorners) {
              if (Xcorners.Contains(corner)) {
                newEditableCorners.Add(corner);
              }
            }
          }
        }
      }
      return newEditableCorners;
    }

    private List<int> EditableCornersPerAxis(OCLayoutPadding.Alignment alignment, int axis) {
      List<int> cornersPerAxis = new List<int>();
      switch (alignment) {
        case OCLayoutPadding.Alignment.Center:
          if (axis == 0) cornersPerAxis = new List<int> { 1, 2, 3, 4 };
          if (axis == 1) cornersPerAxis = new List<int> { 1, 2, 3, 4 };
          break;
        case OCLayoutPadding.Alignment.NegIn:
          if (axis == 0)//LeftIn
          {
            cornersPerAxis = new List<int> { 1, 4 };
            LineThicknesses[1] = 3;
          }
          if (axis == 1)//BottomIn
          {
            cornersPerAxis = new List<int> { 1, 2 };
            LineThicknesses[2] = 3;
          }
          break;
        case OCLayoutPadding.Alignment.NegOut:
          if (axis == 0)//LeftOut
          {
            cornersPerAxis = new List<int> { 1, 4 };
            LineThicknesses[1] = 3;
          }
          if (axis == 1)//BottomOut
          {
            cornersPerAxis = new List<int> { 1, 2 };
            LineThicknesses[2] = 3;
          }
          break;
        case OCLayoutPadding.Alignment.PosIn:
          if (axis == 0)//RightIn
          {
            cornersPerAxis = new List<int> { 2, 3 };
            LineThicknesses[3] = 3;
          }
          if (axis == 1)//TopIn
          {
            cornersPerAxis = new List<int> { 3, 4 };
            LineThicknesses[0] = 3;
          }
          break;
        case OCLayoutPadding.Alignment.PosOut:
          //nothing for now
          break;
        case OCLayoutPadding.Alignment.CenterFill:
          if (axis == 0) cornersPerAxis = new List<int> { 1, 2, 3, 4 };
          if (axis == 1) cornersPerAxis = new List<int> { 1, 2, 3, 4 };
          break;
      }
      return cornersPerAxis;
    }

    Vector3 GetMidPoint(Vector3 pos1, Vector3 pos2) {
      Vector3 midPoint = Vector3.zero;
      midPoint = pos1 + (pos2 - pos1) / 2f;
      return midPoint;
    }
  }

  public struct SnapData {
    public int SnapAxis;
    public float SnapTarget;
    public float DistanceOnSnapAxis;
    public float NeighborDistance;

    public SnapData(int snapAxis, float snapTarget, float distanceOnSnapAxis, float neighborDistance) {
      SnapAxis = snapAxis;
      SnapTarget = snapTarget;
      DistanceOnSnapAxis = distanceOnSnapAxis;
      NeighborDistance = neighborDistance;
    }
  }

  public struct Neighbor {
    public Transform Xform;
    public MonoBehaviour RelevantComponent;
    public LineRect NeighborLineRect;

    public Neighbor(Transform xform, MonoBehaviour relevantComponent, LineRect neighborLineRect) {
      Xform = xform;
      RelevantComponent = relevantComponent;
      NeighborLineRect = neighborLineRect;
    }
  }

  public static class DSToolUtilities {
    private static readonly float STANDALONE_PLACEMENT_DISTANCE = 2;
    public static void PositionInLayout(Vector3 localTargetPos, OCInsetAttachData data, LineRect lineRect, Transform parentTransform) {
      if (data.GetPaddingType() == OCLayoutPadding.PaddingType.Absolute) {
        //Center-Center
        OCValue offsetX = localTargetPos.x.AsMeters();
        OCValue offsetY = localTargetPos.y.AsMeters();
        data.SetXOffset(offsetX);
        data.SetYOffset(offsetY);
      } else //Relative
        {
        Vector3 parentSize = GetTransformSize(parentTransform);
        //X padding
        CalculateRelativePadding(localTargetPos[0], data, lineRect.RectSize[0], parentSize[0], data.GetXAlignment(), 0);
        //Y padding
        CalculateRelativePadding(localTargetPos[1], data, lineRect.RectSize[1], parentSize[1], data.GetYAlignment(), 1);
      }
    }

    public static void CalculateRelativePadding(float localTargetPosValue, OCInsetAttachData data, float rectSpan, float parentSpan, OCLayoutPadding.Alignment alignment, int axis) {
      bool isSTackAttach = false;
      if (data.GetType() == typeof(OCStackAttachData)) {
        isSTackAttach = true;
      }
      switch (alignment) {
        case OCLayoutPadding.Alignment.Center:
          float multiplier = isSTackAttach ? 1f : 2f;
          OCValue padCenter = (localTargetPosValue * multiplier).AsMeters();
          if (axis == 0) data.SetPaddingLeft(padCenter);
          if (axis == 1) data.SetPaddingBottom(padCenter);
          break;
        case OCLayoutPadding.Alignment.NegIn:
          OCValue padNegIn = (parentSpan / 2 + localTargetPosValue - rectSpan / 2).AsMeters();
          if (axis == 0) data.SetPaddingLeft(padNegIn);
          if (axis == 1) data.SetPaddingBottom(padNegIn);
          break;
        case OCLayoutPadding.Alignment.NegOut:
          OCValue padNegOut = (-parentSpan / 2 - localTargetPosValue - rectSpan / 2).AsMeters();
          if (axis == 0) data.SetPaddingRight(padNegOut);
          if (axis == 1) data.SetPaddingTop(padNegOut);
          //nothing for now
          break;
        case OCLayoutPadding.Alignment.PosIn:
          OCValue padPosIn = (parentSpan / 2 - localTargetPosValue - rectSpan / 2).AsMeters();
          if (axis == 0) data.SetPaddingRight(padPosIn);
          if (axis == 1) data.SetPaddingTop(padPosIn);
          break;
        case OCLayoutPadding.Alignment.PosOut:
          OCValue padPosOut = (-parentSpan / 2 + localTargetPosValue - rectSpan / 2).AsMeters();
          if (axis == 0) data.SetPaddingLeft(padPosOut);
          if (axis == 1) data.SetPaddingBottom(padPosOut);
          //nothing for now
          break;
        case OCLayoutPadding.Alignment.CenterFill:
          OCValue padCenterFill = (localTargetPosValue * 2f).AsMeters();
          if (axis == 0) {
            if (localTargetPosValue > 0) data.SetPaddingLeft(padCenterFill);
            if (localTargetPosValue < 0) data.SetPaddingRight(-padCenterFill);
          }
          if (axis == 1) {
            if (localTargetPosValue < 0) data.SetPaddingTop(-padCenterFill);
            if (localTargetPosValue > 0) data.SetPaddingBottom(padCenterFill);
          }
          break;
      }
      EditorUtility.SetDirty(data);
    }

    public static void SetComponentSize(GameObject go, LineRect lineRect) {
      OCLayoutSize layoutSize = go.GetComponent<OCLayoutSize>();
      if (layoutSize != null) {
        OCValue widthOCValue = lineRect.RectSize.x.AsMeters();
        OCValue heightOCValue = lineRect.RectSize.y.AsMeters();
        layoutSize.SetWidth(widthOCValue);
        layoutSize.SetHeight(heightOCValue);
        EditorUtility.SetDirty(layoutSize);
        return;
      }
      OCLayoutText layoutText = go.GetComponent<OCLayoutText>();
      if (layoutText != null) {
        OCValue widthOCValue = lineRect.RectSize.x.AsMeters();
        OCValue heightOCValue = lineRect.RectSize.y.AsMeters();
        layoutText.SetWidth(widthOCValue);
        layoutText.SetHeight(heightOCValue);
        EditorUtility.SetDirty(layoutText);
        return;
      }
      RectTransform rectTransform = go.GetComponent<RectTransform>();
      if (rectTransform != null) {
        rectTransform.SetSizeWithCurrentAnchors(RectTransform.Axis.Horizontal, lineRect.RectSize.x);
        rectTransform.SetSizeWithCurrentAnchors(RectTransform.Axis.Vertical, lineRect.RectSize.y);
        return;
      }
    }

    public static Vector3 GetMidPoint(Vector3 pos1, Vector3 pos2) {
      Vector3 midPoint = Vector3.zero;
      midPoint = pos1 + (pos2 - pos1) / 2f;
      return midPoint;
    }

    public static GUIContent PixelLabel(GameObject go, LineRect newRect) {
      GUIContent newGUIContent = new GUIContent();
      OCUnitsContext context = new OCUnitsContext(go);
      OCValue pixelWidth = context.Convert(newRect.RectSize.x, OCUnits.Pixels);
      OCValue pixelHeight = context.Convert(newRect.RectSize.y, OCUnits.Pixels);
      string widthString = new OCValue(newRect.RectSize.x, OCUnits.Meters).GetPixels(context).ToString("F0");
      string heightString = new OCValue(newRect.RectSize.y, OCUnits.Meters).GetPixels(context).ToString("F0");
      newGUIContent = new GUIContent("W:" + widthString + "\nH:" + heightString);
      return newGUIContent;
    }

    public static LineRect SnappedLineRect(Transform go, LineRect currentLineRect, int cornerDragIndex) {
      float SnapDistancMultiplier = .5f;
      float SnapDistance = HandleUtility.GetHandleSize(currentLineRect.PairedTransform.parent.TransformPoint(currentLineRect.Center)) * SnapDistancMultiplier;
      float neighborThreshold = 10f;//currently arbitrary distance for including a Neighbor in snap calculation

      LineRect snappedRect =  /* copy of */currentLineRect;

      snappedRect.CurrentSnaplines = new List<Vector3>();

      snappedRect.Neighbors = FindAndBuildNeighbors(go);


      for (int h = 0; h < 2; h++)//for each axis -
      {
        SnapData closestSnapOnThisAxis = new SnapData();
        List<SnapData> snapDatas = new List<SnapData>();

        int axisToSnap = h;
        List<float> snapTargets = BuildSnapTargets(snappedRect, cornerDragIndex, axisToSnap); //features of object
        List<float> snapLines = BuildSnapLines(snappedRect.Neighbors, currentLineRect.PairedTransform, axisToSnap);


        foreach (Neighbor neighbor in snappedRect.Neighbors) {
          foreach (float snapTarget in snapTargets) {
            foreach (float snapline in snapLines) {
              //if within simple threshold check
              float candidateDistance = Mathf.Abs(snapTarget - snapline);
              float neighborDistance = (snappedRect.Center - neighbor.NeighborLineRect.Center).magnitude;
              if (candidateDistance < SnapDistance
                  && neighborDistance < neighborThreshold) {
                float distanceOnSnapAxis = snapline - (snapTarget);
                snapDatas.Add(new SnapData(axisToSnap, snapTarget, distanceOnSnapAxis, neighborDistance));
              }
            }
          }
        }
        //iterate through snap distances finding shortest distance
        for (int f = 0; f < snapDatas.Count; f++) {
          if (Mathf.Abs(snapDatas[f].DistanceOnSnapAxis) < Mathf.Abs(closestSnapOnThisAxis.DistanceOnSnapAxis)
              || closestSnapOnThisAxis.DistanceOnSnapAxis == 0
              || snapDatas[f].NeighborDistance < closestSnapOnThisAxis.NeighborDistance) {
            closestSnapOnThisAxis = snapDatas[f];
          }
        }
        if (closestSnapOnThisAxis.DistanceOnSnapAxis != 0) {
          AddClosestSnapLine(snappedRect, closestSnapOnThisAxis);
        }
        //Final step: Update snappedRect -  Move center or corner along its paired axis
        if (cornerDragIndex == 5)//For position snapping
        {
          Vector3 newPosition = currentLineRect.PairedTransform.InverseTransformPoint(snappedRect.Center);
          newPosition[closestSnapOnThisAxis.SnapAxis] += closestSnapOnThisAxis.DistanceOnSnapAxis;
          snappedRect.Center = currentLineRect.PairedTransform.TransformPoint(newPosition);
        } else //For corner snapping
          {
          Vector3 newPosition = snappedRect.GetCornerPositionByIndex(cornerDragIndex);
          newPosition[closestSnapOnThisAxis.SnapAxis] += closestSnapOnThisAxis.DistanceOnSnapAxis;
          snappedRect.SetCornerByIndex(cornerDragIndex, newPosition);
        }
      }
      return snappedRect;

    }
    public static List<Neighbor> FindAndBuildNeighbors(Transform xform) {

      List<Neighbor> newNeighbors = new List<Neighbor>();
      Transform parentTransform = xform.transform.parent;

      {
        //get canidiates from siblings in the hierarchy
        for (int i = 0; i < parentTransform.childCount; i++) {
          Transform childTransform = parentTransform.GetChild(i).gameObject.GetComponent<RectTransform>();
          if (childTransform != null && childTransform.transform != xform && childTransform.localRotation == Quaternion.identity) {
            MonoBehaviour relevantComponent = GetLayoutComponent(childTransform);
            LineRect newLineRect = new LineRect(childTransform);
            Neighbor newNeighbor = new Neighbor(childTransform, relevantComponent, newLineRect);
            newNeighbors.Add(newNeighbor);
          }
        }
        if (parentTransform.localRotation == Quaternion.identity) {
          MonoBehaviour parentRelevantComponent = GetLayoutComponent(parentTransform);
          LineRect parentLineRect = new LineRect(parentTransform);
          Neighbor parentNeighbor = new Neighbor(parentTransform, parentRelevantComponent, parentLineRect);
          newNeighbors.Add(parentNeighbor);
        }
      }
      return newNeighbors;
    }
    public static MonoBehaviour GetLayoutComponent(Transform xform) {
      OCLayoutSize ocLayoutSize = xform.GetComponent<OCLayoutSize>();
      if (ocLayoutSize != null) {
        return ocLayoutSize;
      }
      OCLayoutText ocLayoutText = xform.GetComponent<OCLayoutText>();
      if (ocLayoutText != null) {
        return ocLayoutText;
      }
      OCLayoutStack ocLayoutStack = xform.GetComponent<OCLayoutStack>();
      if (ocLayoutStack != null) {
        return ocLayoutStack;
      }
      OCLayoutInset ocLayoutInset = xform.GetComponent<OCLayoutInset>();
      if (ocLayoutInset != null) {
        return ocLayoutInset;
      }
      return null;
    }

    public static List<float> BuildSnapTargets(LineRect currentLineRect, int dragIndex, int axis) {
      List<float> newSnapTargets = new List<float>();
      //based on dragIndex, build list of features that can snap to SnapLines
      if (dragIndex == 5) //add two edges and center
      {
        Vector3 adjustedCenter = currentLineRect.Center;
        float newTarg1 = adjustedCenter[axis] - currentLineRect.RectSize[axis] / 2;
        newSnapTargets.Add(newTarg1);
        float newTarg2 = adjustedCenter[axis];
        newSnapTargets.Add(newTarg2);
        float newTarg3 = adjustedCenter[axis] + currentLineRect.RectSize[axis] / 2;
        newSnapTargets.Add(newTarg3);
      }
      if (dragIndex > 0 && dragIndex < 5) {
        float draggedPositionOnSnapAxis = currentLineRect.GetCornerPositionByIndex(dragIndex)[axis];
        float newTarg1 = draggedPositionOnSnapAxis;
        newSnapTargets.Add(newTarg1);
      }
      return newSnapTargets;
    }

    //passing in Transform of the snapping LineRect as xform so it can be used for translating spaces
    public static List<float> BuildSnapLines(List<Neighbor> neighbors, Transform xform, int axis) {
      List<float> newSnapLines = new List<float>();
      //build list of potential Snaplines by
      //      iterating through neighbors
      for (int i = 0; i < neighbors.Count; i++) {
        LineRect neighborLineRect = neighbors[i].NeighborLineRect;
        Vector3 adjustedCenter = neighborLineRect.Center;
        newSnapLines.Add(adjustedCenter[axis] + neighborLineRect.RectSize[axis] / 2);
        newSnapLines.Add(adjustedCenter[axis]);
        newSnapLines.Add(adjustedCenter[axis] - neighborLineRect.RectSize[axis] / 2);
      }
      return newSnapLines;
    }


    public static Vector3[] BuildSnapTargetLines(LineRect snappedRect, List<float> snapTargets, int axis) {
      int drawAxis = 0;
      if (axis == 0) {
        drawAxis = 1;
      }
      Vector3[] snapTargetLines = new Vector3[6];
      for (int i = 0; i < 3; i++) {
        Vector3 newStartPoint = snappedRect.Center;
        //Vector3 newStartPoint = Vector3.zero;

        newStartPoint[axis] = snapTargets[i];
        newStartPoint[drawAxis] = snappedRect.Center[drawAxis] + .5f;
        snapTargetLines[i * 2] = newStartPoint;
        Vector3 newEndPoint = snappedRect.Center;
        //Vector3 newEndPoint = Vector3.zero;

        newEndPoint[axis] = snapTargets[i];
        newEndPoint[drawAxis] = snappedRect.Center[drawAxis] - .5f;
        snapTargetLines[(i * 2) + 1] = newEndPoint;
      }
      return snapTargetLines;
    }
    public static void AddClosestSnapLine(LineRect rectangle, SnapData snapData)//TODO Put in space of parent by starting with neighbor pos
    {
      if (snapData.DistanceOnSnapAxis != 0) {
        int drawAxis = 0;
        if (snapData.SnapAxis == 0) {
          drawAxis = 1;
        }
        //currentSnapline endpoints
        //Vector3 snapLineStarrt = rectangle.Center;
        Vector3 snapLineStarrt = Vector3.zero;
        snapLineStarrt[snapData.SnapAxis] = snapData.SnapTarget + snapData.DistanceOnSnapAxis;
        snapLineStarrt[drawAxis] = 20f;

        //Vector3 snapLineEnd = rectangle.Center;
        Vector3 snapLineEnd = Vector3.zero;
        snapLineEnd[snapData.SnapAxis] = snapData.SnapTarget + snapData.DistanceOnSnapAxis;
        snapLineEnd[drawAxis] = -20f;
        rectangle.CurrentSnaplines.Add(snapLineStarrt);
        rectangle.CurrentSnaplines.Add(snapLineEnd);
      }
    }

    public static Vector3 GetTransformSize(Transform xform) {
      Vector3 size = Vector3.zero;
      RectTransform rectTransform = xform.GetComponent<RectTransform>();
      if (rectTransform != null) {
        size = rectTransform.sizeDelta;
      }
      OCLayoutComponentBase ocLayout = xform.GetComponent<OCLayoutComponentBase>();
      if (ocLayout != null) {
        size = ocLayout.CurrentSize;
      }

      return size;
    }

    public enum DragFlags { DragPosition, DragCorner, DragEdge } //determines which SnapTargets and what gets modified at end
    public enum SnapFlags { Edges, Centers } //determines which SnapLines


    public static TargetInfo GetSceneTarget() {
      RectTransform closestTarget = null;
      float closestEdgeDistance = float.MaxValue;
      float closestRayDistance = float.MaxValue;

      var ray = HandleUtility.GUIPointToWorldRay(Event.current.mousePosition);

      var targets = GetTargetRects();

      foreach (var target in targets) {
        //TODO: DrawRectHighlight(target, AssetPalletPreferences.CanvasOutlineColor);

        Plane plane = new Plane(target.transform.forward, target.transform.position);
        plane.Raycast(ray, out float distance);

        if (distance <= 0) {
          continue;
        }

        var edgeDistance = CalculateEdgeDistance(target, ray.GetPoint(distance));

        //Always accept a parent with a smaller edge distance
        //For parents with equal edge distances, accept the one that is closer to the camera
        if (edgeDistance < closestEdgeDistance ||
           (edgeDistance == closestEdgeDistance && distance < closestRayDistance)) {
          closestTarget = target;
          closestRayDistance = distance;
          closestEdgeDistance = edgeDistance;
        }
      }

      //Reject the best canvas if we are too far from its edge
      //but only if we are dragging instances that are ok being placed
      //outside of a canvas
      if /* TODO: (DraggingInstances.Values.All(CanBePlacedStandalone) && */
          (closestEdgeDistance > STANDALONE_PLACEMENT_DISTANCE) {
        closestTarget = null;
      }

      var currentStage = UnityEditor.SceneManagement.PrefabStageUtility.GetCurrentPrefabStage();

      //Calculate the destination scene based on the chosen target
      Scene targetScene;
      if (closestTarget != null) {
        targetScene = closestTarget.gameObject.scene;
      } else {
        if (currentStage != null) {
          targetScene = currentStage.scene;
        } else {
          targetScene = SceneManager.GetActiveScene();
        }
      }

      return new TargetInfo() {
        Parent = closestTarget,
        Scene = targetScene,
        WorldPosition = ray.GetPoint(closestTarget == null ? 5 : closestRayDistance)
      };
    }

    private static List<RectTransform> GetTargetRects() {
      var stage = UnityEditor.SceneManagement.PrefabStageUtility.GetCurrentPrefabStage();
      List<RectTransform> targets;
      if (stage != null) {
        targets = stage.FindComponentsOfType<Canvas>().
                        Where(c => c.isRootCanvas).
                        Select(c => {
                          if (c.transform.parent == null) {
                            return stage.prefabContentsRoot.transform.GetComponent<RectTransform>();
                          } else {
                            return c.GetComponent<RectTransform>();
                          }
                        }).
                        ToList();
      } else {
        targets = new List<RectTransform>();
        for (int i = 0; i < SceneManager.sceneCount; i++) {
          var scene = SceneManager.GetSceneAt(i);
          foreach (var root in scene.GetRootGameObjects()) {
            targets.AddRange(root.GetComponentsInChildren<Canvas>().
                                  Where(c => c.isRootCanvas).
                                  Select(c => c.GetComponent<RectTransform>()));
          }
        }
      }

      return targets;
    }

    private static void DrawRectHighlight(RectTransform transform, Color color, float inflate = 0) {
      var highlightRect = transform.rect;
      float highlightSize = HandleUtility.GetHandleSize(transform.position) * inflate;
      highlightRect.position -= Vector2.one * highlightSize;
      highlightRect.size += Vector2.one * 2 * highlightSize;
      //TODO: DrawWireRect(highlightRect, color, transform.localToWorldMatrix);
    }

    private static float CalculateEdgeDistance(RectTransform transform, Vector3 worldPoint) {
      var localPoint = transform.InverseTransformPoint(worldPoint);

      //Reflect into positive quadrant
      localPoint.x = Mathf.Abs(localPoint.x);
      localPoint.y = Mathf.Abs(localPoint.y);

      var targetRect = transform.rect;
      var targetExtent = targetRect.size / 2;
      var toCenter = (Vector2)localPoint - targetRect.center;
      var toEdge = Vector2.Max(Vector3.zero, toCenter - targetExtent);

      return toEdge.magnitude;
    }

    public struct TargetInfo {
      public RectTransform Parent;
      public Scene Scene;
      public Vector3 WorldPosition;
    }

    private static bool CanBePlacedStandalone(GameObject instance) {
      return instance.GetComponent<Canvas>() != null ||
             instance.GetComponent<CanvasRenderer>() == null;
    }
  }
}
