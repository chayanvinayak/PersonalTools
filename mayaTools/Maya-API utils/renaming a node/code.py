import maya.OpenMaya as OpenMaya

def rename(objectName, newName):
    mSel = OpenMaya.MSelectionList()
    mObj = OpenMaya.MObject()
    mFnDependencyNode = OpenMaya.MFnDependencyNode()
    mSel.add(objectName)
    mSel.getDependNode(0,mObj)
    mFnDependencyNode.setObject(mObj)
    mFnDependencyNode.setName(newName)
