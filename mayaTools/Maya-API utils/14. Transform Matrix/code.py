# Finding Transform Matrix
# In the following example we are finding the transform matrix of a camera

import maya.OpenMaya as OpenMaya

mObj = OpenMaya.MObject()
mDagPath = OpenMaya.MDagPath()
mSelectionList = OpenMaya.MSelectionList()
mSelectionList.add("persp")

mSelectionList.getDependNode(0,mObj)
mSelectionList.getDagPath(0,mDagPath)

mFnCamera = OpenMaya.MFnCamera()       
mFnCamera.setObject(mDagPath)

# Function to find out transfrom Matrix 
# which takes MFnTransform as argument
cameraMatrix = OpenMaya.MFnTransform.transformationMatrix(OpenMaya.MFnTransform(mObj))