import maya.OpenMaya as OpenMaya
# Setting Parent or Child of a node

parentNodeName = "parentMesh"
childNodeName = "childMesh"

# We need MObject, MSelectionList and MFnDagNode ( Dag Node function set for this )

parentMObj = OpenMaya.MObject()
childMObj = OpenMaya.MObject()
mSelectionList = OpenMaya.MSelectionList()


mSelectionList.add(parentNodeName)
mSelectionList.add(childNodeName)

# get dependency node of parent and child from 0,1 place of selection list respectively
mSelectionList.getDependNode(0,parentMObj)
mSelectionList.getDependNode(1,childMObj)

# Set DagNode Function sets 

parentMFnDagNode = OpenMaya.MFnDagNode(parentMObj)
childMFnDagNode = OpenMaya.MFnDagNode(childMObj)

# SET CHILD
parentMFnDagNode.addChild(childMObj)