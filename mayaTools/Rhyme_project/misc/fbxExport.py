import maya.OpenMaya as OpenMaya
import maya.cmds as cmds

deleteSimulationNodesAfterBakingJoints()

def deleteSimulationNodesAfterBakingJoints:
	''' 
	This function deletes all of the following from the scene:
		1. Ik and effector
		2. Nucleus

	'''
	dagIterator = OpenMaya.MItDag( OpenMaya.MItDag.kDepthFirst,OpenMaya.MFn.kInvalid )
	dagNodeFn = OpenMaya.MFnDagNode()
	# Traverse the scene.
	while( not dagIterator.isDone() ):            
	    # Obtain the current item.
	    currentObj = dagIterator.currentItem()
	    depth = dagIterator.depth()
	    
	    # Make our dag node function set operate on the current object.
	    dagNodeFn.setObject( currentObj )
	               
	    # Extract the dag node information to print.
	    name = dagNodeFn.name()
	    type = currentObj.apiTypeStr()
	    path = dagNodeFn.fullPathName()
	    # Delete ik and effectors
		# Delete nucleus

		# TODO : find apiTypeStr of nucleus and include it here
	    if(type == "kIkHandle" or type == "kIkEffector"):
	        cmds.Delete(path)  
	        
	    # Increment to the next item.
	    dagIterator.next()


# mSelectionList = OpenMaya.MSelectionList()
# OpenMaya.MGlobal.getActiveSelectionList(mSelectionList)
# mIter = OpenMaya.MItSelectionList(mSelectionList)
# while( not mIter.isDone() ):
#     mObjectItem = OpenMaya.MObject()
#     mDagPath = OpenMaya.MDagPath()
#     mIter.getDagPath(mDagPath)
#     mIter.getDependNode(mObjectItem)
#     print(mDagPath.fullPathName())
#     print(mObjectItem.apiTypeStr())
#     mIter.next()
