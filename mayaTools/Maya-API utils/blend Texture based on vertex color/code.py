import sys
import maya.OpenMaya as OpenMaya
import maya.OpenMayaMPx as OpenMayaMPx


mObject = OpenMaya.MObject()
mSelectionList = OpenMaya.MSelectionList()
mDagPath = OpenMaya.MDagPath()
OpenMaya.MGlobal.getActiveSelectionList(mSelectionList)
mSelectionList.getDagPath(0,mDagPath)

mFnMesh = OpenMaya.MFnMesh(mDagPath)
mColorArray = OpenMaya.MColorArray()
mFnMesh.getVertexColors(mColorArray)