import maya.OpenMaya as OpenMaya

# MObject
mObj = OpenMaya.MObject()
mSelectionList = OpenMaya.MSelectionList()
mSelectionList.add("pPlane1")
mSelectionList.getDependNode(0,mObj)

# Dag Path
mDagPath = OpenMaya.MDagPath()
mSelectionList.getDagPath(0,mDagPath)
#OpenMaya.MFnDagNode(mObj).getPath(mDagPath)


print mDagPath.fullPathName()
mDagPath.extendToShape()
print mDagPath.fullPathName()
# MFnMesh

mFnMesh = OpenMaya.MFnMesh(mDagPath)
mFnDagNode = OpenMaya.MFnDagNode(mObj)
print mFnDagNode.fullPathName()
print mFnMesh.fullPathName()

# Dependency Graph Node

mFnDependencyNode = OpenMaya.MFnDependencyNode(mObj)
mFnDependencyNode.name()
# -------------  mFnDependencyNode.getConnections()

mPlugArray = OpenMaya.MPlugArray()
mFnMesh.getConnections(mPlugArray)

print mPlugArray[0].name()
print mPlugArray[1].name()



connectPlug_mPlugArray = OpenMaya.MPlugArray()
mPlugArray[1].connectedTo(connectPlug_mPlugArray,True,False)
print connectPlug_mPlugArray[0].name()


mFnDependencyNode = OpenMaya.MFnDependencyNode(connectPlug_mPlugArray[0].node())
mFnDependencyNode.name()
widthPlug = mFnDependencyNode.findPlug("width")
heightPlug = mFnDependencyNode.findPlug("height")
widthPlug.setInt(mFnDependencyNode.findPlug("subdivisionsWidth").asInt())
heightPlug.setInt(mFnDependencyNode.findPlug("subdivisionsHeight").asInt())







# Another way

# X # mFnDependencyNode.findPlug("inMesh")

# inMesh Plug  
inMeshPlug = mFnMesh.findPlug("inMesh")
inMeshPlug.name()
inMesh_mObj = inMeshPlug.node() 

#
connectPlug = OpenMaya.MPlugArray()
#srcPlug = OpenMaya.MPlug()

inMeshPlug.connectedTo(connectPlug,True,False)
srcPlug = connectPlug[0].name()
connectPlug.length()
mFnDependencyNode = OpenMaya.MFnDependencyNode(srcPlug.node())
mFnDependencyNode.name()
widthPlug = mFnDependencyNode.findPlug("width")
heightPlug = mFnDependencyNode.findPlug("height")
widthPlug.setInt(mFnDependencyNode.findPlug("subdivisionsWidth").asInt())
heightPlug.setInt(mFnDependencyNode.findPlug("subdivisionsHeight").asInt())