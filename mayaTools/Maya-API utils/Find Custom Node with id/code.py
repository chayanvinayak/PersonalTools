
#-------------------------------------------------------
# To find a custom dependency node by registered nodeID in the scene 
import maya.OpenMaya as OpenMaya

def findDependNodeWithId(node_id):
	mIt = OpenMaya.MItDependencyNodes(OpenMaya.MFn.kDependencyNode)
	while(not mIt.isDone()):
	    mObj_current = mIt.thisNode()
	    mFnDependNode = OpenMaya.MFnDependencyNode(mObj_current)
	    if mFnDependNode.typeId().id() == node_id:
		    print(mFnDependNode.name())
		    return mFnDependNode
	    mIt.next()
	return None


findDependNodeWithId(OpenMaya.MTypeId(0x00136590).id())