import maya.OpenMaya as OpenMaya

mObject = OpenMaya.MObject()
mSelectionList = OpenMaya.MSelectionList()
OpenMaya.MGlobal.getActiveSelectionList(mSelectionList)
mIter = OpenMaya.MItSelectionList(mSelectionList)
while( not mIter.isDone() ):
	mObjectLight = OpenMaya.MObject()
	mDagPath = OpenMaya.MDagPath()
	mIter.getDagPath(mDagPath,mObjectLight)
	print mDagPath.fullPathName()
	mIter.next()