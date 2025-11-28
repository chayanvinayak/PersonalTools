import maya.OpenMaya as OpenMaya

# MObject
mObj = OpenMaya.MObject()
mSelectionList = OpenMaya.MSelectionList()
mSelectionList.add("pPlane1")
mSelectionList.getDependNode(0,mObj)


# Dag Path
mDagPath = OpenMaya.MDagPath()
OpenMaya.MFnDagNode(mObj).getPath(mDagPath)

mDagPath.extendToShape()
mDagPath.fullPathName()
# MFnMesh

mFnMesh = OpenMaya.MFnMesh(mDagPath)
mFnDagNode = OpenMaya.MFnDagNode(mObj)


# Dependency Node

mFnDependencyNode = OpenMaya.MFnDependencyNode(mObj)
mFnDependencyNode.name()
# X # mFnDependencyNode.findPlug("inMesh")

# inMesh Plug  
inMeshPlug = mFnMesh.findPlug("inMesh")
inMeshPlug.name()
inMesh_mObj = inMeshPlug.node() 

#
connectPlug = OpenMaya.MPlugArray()
#srcPlug = OpenMaya.MPlug()





inMeshPlug.connectedTo(connectPlug,True,False)
srcPlug = connectPlug[0]
connectPlug.length()
mFnDependencyNode = OpenMaya.MFnDependencyNode(srcPlug.node())
mFnDependencyNode.name()
widthPlug = mFnDependencyNode.findPlug("width")
heightPlug = mFnDependencyNode.findPlug("height")
widthPlug.setInt(mFnDependencyNode.findPlug("subdivisionsWidth").asInt())
heightPlug.setInt(mFnDependencyNode.findPlug("subdivisionsHeight").asInt())
