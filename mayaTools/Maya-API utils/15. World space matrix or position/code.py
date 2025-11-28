import maya.OpenMaya as OpenMaya

mObj = OpenMaya.MObject()
mDagPath = OpenMaya.MDagPath()
mSelectionList = OpenMaya.MSelectionList()
mSelectionList.add("item_penguin_bodyFull_213_SnowsuitBoy")

mSelectionList.getDependNode(0,mObj)
mSelectionList.getDagPath(0,mDagPath)

mFnMesh = OpenMaya.MFnMesh()       
mFnMesh.setObject(mDagPath)

# Function to find out transfrom Matrix 
# which takes MFnTransform as argument
meshMatrix = OpenMaya.MFnTransform.transformationMatrix(OpenMaya.MFnTransform(mObj))

mFnTransform = OpenMaya.MFnTransform()
# Its important to set Dagpath to MFnTransform 
# Maya will not be able to find out the World space position 
# if MObject is given to the MFnTransform
# ----- Maya can only calculate world space positions if it knows the Dag path
mFnTransform.setObject(mDagPath)
world_translation = mFnTransform.getTranslation(OpenMaya.MSpace.kWorld)
print world_translation.x
print world_translation.y
print world_translation.z
