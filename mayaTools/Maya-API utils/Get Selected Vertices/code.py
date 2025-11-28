import maya.OpenMaya as OpenMaya
import sys

def GetSelectedVertices():
    activeSelectionList = OpenMaya.MSelectionList()
    OpenMaya.MGlobal.getActiveSelectionList(activeSelectionList)
    mDagPath = OpenMaya.MDagPath()
    mObj = OpenMaya.MObject()
    mFnComponent = OpenMaya.MFnComponent()
    objectComponent = []
    for i in xrange(activeSelectionList.length()):
        activeSelectionList.getDagPath(i, mDagPath, mObj)
        mFnComponent.setObject(mObj)
        objectComponents = []
        if (mObj.apiTypeStr() == "kMeshVertComponent"):
            meshIt = OpenMaya.MItMeshVertex(mDagPath, mObj)
            mPointWPos = OpenMaya.MPoint()
            while not meshIt.isDone():
                objectComponents.append(meshIt.index())
                mPointWPos = meshIt.position(OpenMaya.MSpace.kWorld)
                meshIt.next()
            objectComponent.append([mDagPath, objectComponents])

    return objectComponent