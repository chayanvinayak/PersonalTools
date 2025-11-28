# This function iterate through all the shading engine inside the scene
# and it will find out all the mesh-shape nodes attached to the shading engine
mItDependNode = OpenMaya.MItDependencyNodes(OpenMaya.MFn.kShadingEngine)
mFnDependNode = OpenMaya.MFnDependencyNode()
while(not mItDependNode.isDone()):
	mObj = mItDependNode.item()
	mFnDependNode.setObject(mObj)
	mPlug = mFnDependNode.findPlug("dagSetMembers")
	numElements =  mPlug.numElements()
	unused_shadingEngines = []
	if numElements>=1:
		print "Plug name :"+ mPlug.name()
		for i in xrange(numElements):
			elementPlug =  mPlug.elementByPhysicalIndex(i)
			mPlugArray = OpenMaya.MPlugArray()
			elementPlug.connectedTo(mPlugArray,True,False)
			mObj_connectedObject = mPlugArray[0].node()
			print OpenMaya.MFnDependencyNode(mObj_connectedObject).name()
		print "----------------"
	else:
		unused_shadingEngines.append(mObj)
	mItDependNode.next()



# Another example 
# Grouping Objects in the scene based on materials/shading engine
def groupBasedOnMaterials():
	'''
	This method is used to group meshes under one group based on the shader applied on them.
	If there are three shaders in the scene and three meshes having their unique shaders, this 
	function will create three groups based on the names of shaders and it will place the mesh 
	inside each group based on shader applied on mesh.  
	'''
	mItDependNode = OpenMaya.MItDependencyNodes(OpenMaya.MFn.kShadingEngine)
	mFnDependNode = OpenMaya.MFnDependencyNode()
	while(not mItDependNode.isDone()):
		mObj = mItDependNode.item()
		mFnDependNode.setObject(mObj)
		mPlug = mFnDependNode.findPlug("dagSetMembers")
		numElements =  mPlug.numElements()
		unused_shadingEngines = []
		if numElements>=1:
			#print "Plug name :"+ mPlug.name()
			connectedObjects = []
			shaderName = mFnDependNode.name()
			print "Shader : " + shaderName
			for i in xrange(numElements):
				elementPlug =  mPlug.elementByPhysicalIndex(i)
				mPlugArray = OpenMaya.MPlugArray()
				elementPlug.connectedTo(mPlugArray,True,False)
				mObj_connectedObject = mPlugArray[0].node()
				# get parent of shape node
				mDagPath_connectedObjectShapeNode = OpenMaya.MDagPath()
				OpenMaya.MFnDagNode(mObj_connectedObject).getPath(mDagPath_connectedObjectShapeNode)
				mDagPath_connectedObjectShapeNode.pop()
				mDagPath_connectedObjectTransNode = mDagPath_connectedObjectShapeNode
				connectedObjects.append(mDagPath_connectedObjectTransNode)
				print OpenMaya.MFnDependencyNode(mObj_connectedObject).name()
			print "----------------"
			
			# 1. create an empty group
			mFnDagNode = OpenMaya.MFnDagNode()
			groupNode = mFnDagNode.create(OpenMaya.MTypeId(1481003597),shaderName.replace("SG",""))
			mObj_parent = groupNode
			# 2. adding connected meshes into the group
			for i in xrange(len(connectedObjects)):
				mDagPath_child = connectedObjects[i]
				
				mSel = OpenMaya.MSelectionList()
				mObj_child = OpenMaya.MObject()
				
				mSel.add(OpenMaya.MFnDagNode(mDagPath_child).name())
				mSel.getDependNode(0,mObj_child)
				
				mFnDagNode_parent = OpenMaya.MFnDagNode(mObj_parent)
				mFnDagNode_child = OpenMaya.MFnDagNode(mObj_child)
				# Set child
				mFnDagNode_parent.addChild(mObj_child)
			
		else:
			unused_shadingEngines.append(mObj)
		mItDependNode.next()