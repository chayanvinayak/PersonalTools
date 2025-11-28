OpenMaya.MFn.kLight
mObject = OpenMaya.MObject()
mSelectionList = OpenMaya.MSelectionList()
OpenMaya.MGlobal.getActiveSelectionList(mSelectionList)
mIter = OpenMaya.MItSelectionList(mSelectionList,OpenMaya.MFn.kLight)
while( not mIter.isDone() ):
	mObjectLight = OpenMaya.MObject()
	mDagPath = OpenMaya.MDagPath()
	mIter.getDagPath(mDagPath,mObjectLight)
	print mDagPath.fullPathName()
	mIter.next()