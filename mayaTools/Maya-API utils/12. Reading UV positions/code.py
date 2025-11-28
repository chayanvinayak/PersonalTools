import maya.OpenMaya as OpenMaya

# Finding out the UV positions of vertices of a mesh  

meshName = "plane1"
#mObject  =  OpenMaya.MObject()
mDagPath =  OpenMaya.MDagPath()

mSelectionList = OpenMaya.MSelectionList()
mSelectionList.add(meshName)
mSelectionList.getDagPath(0,mDagPath)
#mSelectionList.getDependNode(0,mObject)


mFnMesh = OpenMaya.MFnMesh()
mFnMesh.setObject(mDagPath)

# getting the Object space vertex positions 
mPointArray = OpenMaya.MPointArray()
mFnMesh.getPoints(mPointArray,OpenMaya.MSpace.kObject)


# getting UV sets name
uvSets = []
mFnMesh.getUVSetNames(uvSets)

# getting UV information 
mFloatArray_u = OpenMaya.MFloatArray()
mFloatArray_v = OpenMaya.MFloatArray()
mFnMesh.getUVs(mFloatArray_u,mFloatArray_v,uvSets[0])

print str(mFloatArray_u)
print str(mFloatArray_v)