from decimal import Decimal as Decimal
import maya.OpenMaya as OpenMaya
import maya.cmds as cmds


objName = "pSphere1"
mSelectionList = OpenMaya.MSelectionList()
mDagPath = OpenMaya.MDagPath()
mObj = OpenMaya.MObject()
mSelectionList.add(objName)
mSelectionList.getDagPath(0,mDagPath)
mSelectionList.getDependNode(0,mObj)

mPointArray = OpenMaya.MPointArray()
currentInMeshMFnMesh = OpenMaya.MFnMesh(mDagPath)
currentInMeshMFnMesh.getPoints(mPointArray, OpenMaya.MSpace.kObject)


# Write position information to a text file 
fileHandle = open("C:/test.txt","w")
fileHandle.write(str(mDagPath.fullPathName())+":"+str(mPointArray.length())+":")
for i in range(0,mPointArray.length()-1):
	#fileHandle.write("["+str(mPointArray[i].x)+","+str(mPointArray[i].y)+","+str(mPointArray[i].z)+"]")
	# mPointArray[i].x = x position of vertex
	# mPointArray[i].y = y position of vertex
	# mPointArray[i].z = z position of vertex	
	fileHandle.write("["+quantize(mPointArray[i].x)+","+quantize(mPointArray[i].y)+","+quantize(mPointArray[i].z)+"]")
fileHandle.close()

# To quantize the position value upto a certain decimal value
def quantize(value,decimals="1.0000"):
	return str(Decimal(str(value)).quantize(Decimal(decimals)))