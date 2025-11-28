import maya.OpenMaya as OpenMaya


def SetTranslation(mObj, x, y, z, space = None):
    mFnTransform = OpenMaya.MFnTransform(mObj)
    mDagPath = OpenMaya.MDagPath()
    mFnTransform.getPath(mDagPath)
    mFnTransform = OpenMaya.MFnTransform()
    mFnTransform.setObject(mDagPath)
    if space == None:
        mFnTransform.setTranslation(OpenMaya.MVector(x,y,z),OpenMaya.MSpace.kWorld)
    else:
        mFnTransform.setTranslation(OpenMaya.MVector(x,y,z),space)
