# 
# 05. Going from Shape node to transform node & vice versa
#As dag node is composed of 
#1. Transform Node
#2. Shape Node

# When you create/attach a Mfn - function set to a MObject
# some function sets work on shape node and 
# some work on transform node 
# eg.      MFnDependencyNode() works on shape node.
# 	       dependNodeFn = OpenMaya.MFnDependencyNode(x.parent(0))
#	       dependNodeFn.name() xxxxShape1   --> will return
 
# --- In those cases if we have to find a plug on shape node on transform node 
#     we need to switch from shape node to transform node or vice versa.



import maya.OpenMaya as OpenMaya

dagIterator = OpenMaya.MItDag( OpenMaya.MItDag.kDepthFirst,OpenMaya.MFn.kLight )
dagNodeFn = OpenMaya.MFnDagNode()
while( not dagIterator.isDone() ):            
	# Obtain the current item.
	currentObj = dagIterator.currentItem()
	# Make our dag node function set operate on the current object.
	dagNodeFn.setObject( currentObj )
	# Extract the dag node information to print.
	name = dagNodeFn.name()
	type = currentObj.apiTypeStr()
	path = dagNodeFn.fullPathName()

		
	dependNodeFn = OpenMaya.MFnDependencyNode(currentObj)
	
	# To go to Transform node from Shape Node
	# choose MFn - function se based on what type of object you are working on 
	# eg. in this case I am working on light so it is MFnLight
	lightMFn = OpenMaya.MFnLight(currentObj)
	parentObj = lightMFn.parent(0)
	dependNodeFn = OpenMaya.MFnDependencyNode(parentObj)
	dependNodeFn.name()
	
	# translateX plug is on transform Node 
	translate = dependNodeFn.findPlug("translateX")
	print translate.asDouble()
	
	
	# To go to Shape node from Transform Node

	transformMFn = OpenMaya.MFnTransform(parentObj)
	childObj = transformMFn.child(0)	
	dependNodeFn = OpenMaya.MFnDependencyNode(childObj)
	dependNodeFn.name()

	# colorR plug is on shape Node 
	color = dependNodeFn.findPlug("colorR")
	print color.asDouble()	
	
	dagIterator.next()