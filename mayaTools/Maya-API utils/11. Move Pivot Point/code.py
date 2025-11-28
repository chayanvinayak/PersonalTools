import maya.OpenMaya as OpenMaya

# Moving the pivot point to the 1st vertex of the mesh 
#  Steps :
#  1. Find out the position of 1st vertex of the mesh.
#  2. Moving the pivot point to the position of 1st vertex

meshName = "item_penguin_hand_5000_GBillysSilverDrum"
mObject  =  OpenMaya.MObject()
mDagPath =  OpenMaya.MDagPath()

mSelectionList = OpenMaya.MSelectionList()
mSelectionList.add(meshName)
mSelectionList.getDagPath(0,mDagPath)
mSelectionList.getDependNode(0,mObject)

# Reading the vertex positions 
mFnMesh = OpenMaya.MFnMesh()
mPointArray = OpenMaya.MPointArray()

mFnMesh.setObject(mDagPath)
mFnMesh.getPoints(mPointArray,OpenMaya.MSpace.kObject)


# Setting the pivot point

mFnTransform = OpenMaya.MFnTransform()
mFnTransform.setObject(mDagPath)

# To move the pivot completely we will have to move rotate pivot and scale pivot ( translation pivot is the same as translate pivot ) 
mFnTransform.setScalePivot(mPointArray[0],OpenMaya.MSpace.kObject,True)
mFnTransform.setRotatePivot(mPointArray[0],OpenMaya.MSpace.kObject,True)