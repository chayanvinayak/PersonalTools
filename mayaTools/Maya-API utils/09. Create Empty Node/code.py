def createEmptyNode(name,parentNode=None):
	mFnDagNode = OpenMaya.MFnDagNode()
	try:
        # 1481003597 - is the code of transform Node
		if parentNode:
			return mFnDagNode.create(OpenMaya.MTypeId(1481003597),name,parentNode)
		else:
			return mFnDagNode.create(OpenMaya.MTypeId(1481003597),name)
	except:
		print sys.exc_info()
		return "error"


#-------------------------------------------------------
# To findout the MTypeId of different type of objects :-
import maya.OpenMaya as OpenMaya

nodeName = "object_Name"
mObj = OpenMaya.MObject()
mSelectionList = OpenMaya.MSelectionList()
mSelectionList.add(nodeName)
mSelectionList.getDependNode(0,mObj)
mFnDagNode = OpenMaya.MFnDagNode(mObj)
mTypeId = mFnDagNode.typeId()

typeId = mTypeId.id()

