#13. Accessing and Passing pointers

# Creating a double Pointer
value = OpenMaya.MScriptUtil()
value.createFromDouble(0.0)
value_Pointer = left.asDoublePtr()

# Passing the Pointer
mFnCamera.getRenderingFrustum(_______,value_Pointer,_____,________,______)

# Reading back the value from the pointer
print OpenMaya.MScriptUtil().getDouble(leftPtr)


''' Example in which a we are finding out Rendering Frustrum of a camera by passing double pointers in "getRenderingFrustum" function.  '''

import maya.OpenMaya as OpenMaya

mObj = OpenMaya.MObject()
mDagPath = OpenMaya.MDagPath()
mSelectionList = OpenMaya.MSelectionList()
mSelectionList.add("persp")

mSelectionList.getDependNode(0,mObj)
mSelectionList.getDagPath(0,mDagPath)

mFnCamera = OpenMaya.MFnCamera()
mFnCamera.setObject(mDagPath)

'''
 Setting a pointer using MScriptUtil()
 '''
left = OpenMaya.MScriptUtil()
left.createFromDouble(0.0)
leftPtr = left.asDoublePtr()

right = OpenMaya.MScriptUtil()
right.createFromDouble(0.0)
rightPtr = right.asDoublePtr()

bottom = OpenMaya.MScriptUtil()
bottom.createFromDouble(0.0)
bottomPtr = bottom.asDoublePtr()

top = OpenMaya.MScriptUtil()
top.createFromDouble(0.0)
topPtr = top.asDoublePtr()

cam = OpenMaya.MDagPath()
cam.fullPathName()
mFnCamera.getPath(cam)


windowAspect = mFnCamera.aspectRatio()
applyOverscan = False
applySqueeze = False
applyPanZoom = False

'''

This function takes *double as argument

getRenderingFrustum(double windowAspect, double &left, double &right, double &bottom, double &top)

'''
mFnCamera.getRenderingFrustum(windowAspect,leftPtr,rightPtr,bottomPtr,topPtr)

'''
Reading the value from a pointer
'''
print OpenMaya.MScriptUtil().getDouble(leftPtr)
print OpenMaya.MScriptUtil().getDouble(rightPtr)
print OpenMaya.MScriptUtil().getDouble(bottomPtr)
print OpenMaya.MScriptUtil().getDouble(topPtr)
