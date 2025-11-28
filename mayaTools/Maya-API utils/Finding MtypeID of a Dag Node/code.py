#-------------------------------------------------------
# To findout the MTypeId of different type of objects :-
import maya.OpenMaya as OpenMaya

def checkMTypeId(nodeName):
	mObj = OpenMaya.MObject()
	mSelectionList = OpenMaya.MSelectionList()
	mSelectionList.add(nodeName)
	mSelectionList.getDependNode(0,mObj)
	try:
		#mDagPath.extendToShape()
		mDagPath = OpenMaya.MDagPath()
		mSelectionList.getDagPath(0,mDagPath)
		mFnDagNode = OpenMaya.MFnDagNode(mDagPath)
		mTypeId = mFnDagNode.typeId()
		return mTypeId.id()
	except:
		mFnDependNode = OpenMaya.MFnDependencyNode(mObj)
		mTypeId = mFnDependNode.typeId()
		return mTypeId.id()

print(checkMTypeId("nodeName"))

## OpenMaya api2

import maya.api.OpenMaya as OpenMaya

def checkMTypeId(nodeName):
	mObj = OpenMaya.MObject()
	mSelectionList = OpenMaya.MSelectionList()
	mSelectionList.add(nodeName)
	mObj = mSelectionList.getDependNode(0)
	try:
		#mDagPath.extendToShape()
		mDagPath = OpenMaya.MDagPath()
		mSelectionList.getDagPath(0,mDagPath)
		mFnDagNode = OpenMaya.MFnDagNode(mDagPath)
		mTypeId = mFnDagNode.typeId()
		return mTypeId.id()
	except:
		mFnDependNode = OpenMaya.MFnDependencyNode(mObj)
		mTypeId = mFnDependNode.typeId
		return mTypeId.id()

print(checkMTypeId("nodeName"))

