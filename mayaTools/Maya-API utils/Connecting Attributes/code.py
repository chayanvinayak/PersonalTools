import maya.OpenMaya as OpenMaya
import maya.cmds as cmds
import sys

mFnDagNode = OpenMaya.MFnDagNode()
mObj_loc1 = mFnDagNode.create(OpenMaya.MTypeId(1280262996), "loc1")
mDagPath = OpenMaya.MDagPath()
mFnDagNode.getPath(mDagPath)


mFnDagNode = OpenMaya.MFnDagNode()
mObj_loc2 = mFnDagNode.create(OpenMaya.MTypeId(1280262996), "loc2")


# connect attribute curveShape.worldSpace[0] -> onCurveScroller.inputCurve
mDagPath.extendToShape()
mFnDependNode_loc1 = OpenMaya.MFnDependencyNode(mDagPath.node())
mFnDependNode_loc2 = OpenMaya.MFnDependencyNode(mObj_loc2)
mDGModifier = OpenMaya.MDGModifier()
mPlug_loc1_worldPosition  = mFnDependNode_loc1.findPlug("worldPosition")
mPlug_loc2_translate  = mFnDependNode_loc2.findPlug("translate")
mDGModifier.connect(mPlug_loc1_worldPosition.elementByLogicalIndex(0) ,  mPlug_loc2_translate)
mDGModifier.doIt()