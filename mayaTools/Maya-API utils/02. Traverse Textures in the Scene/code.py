import maya.OpenMaya as OpenMaya

mItDependNode = OpenMaya.MItDependencyNodes(OpenMaya.MFn.kTexture2d)
#mItDependNode = OpenMaya.MItDependencyNodes(OpenMaya.MFn.kFileTexture )
mFnDependNode = OpenMaya.MFnDependencyNode()
while(not mItDependNode.isDone()):
	currentObject = mItDependNode.item()
	mFnDependNode.setObject(currentObject)
	node_type = currentObject.apiTypeStr()
	name = mFnDependNode.name()
	print name, node_type
	mItDependNode.next()