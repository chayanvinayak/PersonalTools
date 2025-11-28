// Accessing DagPath from MObject


mFnTransform = OpenMaya.MFnTransform(mObj)
mDagPath = OpenMaya.MDagPath()
mFnTransform.getPath(mDagPath)

or 

mFnMesh = OpenMaya.MFnMesh(mObj)
mDagPath = OpenMaya.MDagPath()
mFnMesh.getPath(mDagPath)
