# Iterating over Time node
#

import maya.OpenMaya as OpenMaya

mIt = OpenMaya.MItDependencyNodes(OpenMaya.MFn.kTime)
while(not mIt.isDone()):
    mObj_current = mIt.item()
    mFnDependNode = OpenMaya.MFnDependencyNode(mObj_current)
    print(mFnDependNode.name())
    mIt.next()