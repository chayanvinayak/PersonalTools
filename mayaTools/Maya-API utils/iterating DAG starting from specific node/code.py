import maya.OpenMaya as OpenMaya


def traverseStartingFrom(objName):
	mObj = OpenMaya.MObject()
	mSel = OpenMaya.MSelectionList()
	mDagPath = OpenMaya.MDagPath()
	mFnDependNode = OpenMaya.MFnDependencyNode()
	
	
	mSel.add(objName)
	mSel.getDependNode(0,mObj)
	mSel.getDagPath(0,mDagPath)

	mIt  = OpenMaya.MItDag(OpenMaya.MItDag.kDepthFirst)
	mIt.reset(mObj,OpenMaya.MItDag.kDepthFirst)
	#mIt  = OpenMaya.MItDag(OpenMaya.MItDag.kDepthFirst, OpenMaya.MFn.kJoint)
	#mIt.reset(mObj,OpenMaya.MItDag.kDepthFirst, OpenMaya.MFn.kJoint)
	
	while(not mIt.isDone()):
		mObj_current = mIt.currentItem()
		mFnDependNode.setObject(mObj_current)
		print mFnDependNode.name()
		mIt.next()
		
		
traverseStartingFrom("joint5")