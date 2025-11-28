import glob
import os, sys
import maya.cmds as cmds
import maya.mel as mel
import maya.OpenMaya as om
import maya.OpenMayaAnim as oma

# Add the directory of the current script to sys.path
try:
	current_dir = os.path.dirname(os.path.abspath(__file__))
except:
	current_dir = r'D:\gitRepo\PersonalTools\mayaTools\Rhyme_project\FacialMocap\blendshape_scripts'
if current_dir not in sys.path:
    sys.path.append(current_dir)

import blendShapeLib


blendshapeNodeName = "arKitBlendShapes"
arKitPoseNames = ["browDown_L","browDown_R", "browInnerUp","browOuterUp_L","browOuterUp_R",
					  "cheekPuff","cheekSquint_L","cheekSquint_R","eyeBlink_L", "eyeBlink_R", 
					  "eyeLookDown_L", "eyeLookDown_R", "eyeLookIn_L", "eyeLookIn_R", "eyeLookOut_L", 
					  "eyeLookOut_R", "eyeLookUp_L","eyeLookUp_R","eyeSquint_L","eyeSquint_R","eyeWide_L",
					  "eyeWide_R","jawForward","jaw_L","jawOpen","jaw_R","mouthClose","mouthDimple_L",
					  "mouthDimple_R","mouthFrown_L","mouthFrown_R","mouthFunnel","mouth_L","mouthLowerDown_L",
					  "mouthLowerDown_R","mouthPress_L","mouthPress_R","mouthPucker","mouth_R","mouthRollLower",
					  "mouthRollUpper","mouthShrugLower","mouthShrugUpper","mouthSmile_L","mouthSmile_R","mouthStretch_L",
					  "mouthStretch_R","mouthUpperUp_L","mouthUpperUp_R","noseSneer_L","noseSneer_R","tongueOut"]

def importARKitBlendshapes(baseMeshName, path):
	# This function imports all the blendshape meshes from the provided path 
	# and then create blendshape deformer on baseMesh for all the imported meshes	
	files = glob.glob(path)
	
	meshNames = []
	for item in files:
		item = item.replace("\\","/")
		fileName = os.path.basename(item).split(".")[0]
		print(fileName)
		mel.eval('file -import -type "OBJ"  -ignoreVersion -ra true -mergeNamespacesOnClash false -rpr "' + fileName + '" -options "mo=1;lo=0"  -pr  -importTimeRange "combine" "' + item + '";')
		#mel.eval('file -r -type "OBJ"  -ignoreVersion -gl -mergeNamespacesOnClash false -namespace "moCap" -options "mo=1;lo=0" "' + item + '";')
		meshName = fileName
		
		# We have to rename 2 layers as "Dwn" in Zbrush 
		# due to the character limit of layer name
		if "Dwn" in meshName:
			meshName = meshName.replace("Dwn", "Down")

		cmds.rename(fileName + "_ZBrushPolyMesh3D", meshName)
		cmds.polySoftEdge("|" + meshName,a=180,ch=0)
		meshNames.append(meshName)
	return meshNames
  
def arrangeBlendShapes(meshNames, offsetX = 1, offsetY = 1):
	# This function arranges all the selected blendshapes side by side in the world
	if (meshNames == None):
		items = cmds.ls(sl=True)
	else:
		items = meshNames
	y=1
	x=1
	grpName = 'blendshapes'
	cmds.group(em=True, name=grpName)
	for item in items:
		item = "|" + item
		cmds.setAttr(item + ".translateX", y*3)
		cmds.setAttr(item + ".translateY", x*4 + 25)
		if (y<6):
			y += offsetY
		else:
			y = offsetY
			x += offsetX
		cmds.parent(item, "|" + grpName)	


def connectBlendshapesWithBaseMesh(orderedBlendShapeNamesForArKit, baseMeshName, arKitBlendshapeNodeName, zbrushBlendshapeNodeName):
	for i in range(len(orderedBlendShapeNamesForArKit)):
		cmds.select(orderedBlendShapeNamesForArKit[i], add=True)
	cmds.select(baseMeshName, add=True)
	try:
		cmds.blendShape(frontOfChain=True,n=arKitBlendshapeNodeName)
		# automatic=True - cause problem in fbx export
		#cmds.blendShape(automatic=True,n=blendshapeNodeName)
	except:
		print("can not find blendshape " + arKitBlendshapeNodeName) 
	
	# We are adding an intermediate blendshape for blink so that eyelids dont penetrate with eyeballs
	print (arKitBlendshapeNodeName, baseMeshName)
	setupEyeBlink(zbrushBlendshapeNodeName,orderedBlendShapeNamesForArKit)
	return blendshapeNodeName
	
def setupARkitBlendshape(mesh_name, blendshapeName = "arKitBlendShapes"):
	blendShape = blendShapeLib.get_facial_blendshape(mesh_name)
	if blendShape == None:
		try:
			cmds.blendShape(frontOfChain=True,n=blendshapeName)
			# automatic=True - cause problem in fbx export
			#cmds.blendShape(automatic=True,n=blendshapeNodeName)
		except:
			print("can not find blendshape " + blendshapeName)

def setupEyeBlink(zbrushBlendshapeNodeName, orderedBlendShapeNamesForArKit):
	blendshapes_attached_to_zbrushBlendshapeNode = blendShapeLib.get_blendshape_all_target_indices(zbrushBlendshapeNodeName)
	eyeBlinkInBetweenLShapeName = ""
	eyeBlinkInBetweenLShapeName = ""
	eyeBlinkInBetweenLShapeIndex = -1
	eyeBlinkInBetweenRShapeIndex = -1
	eyeBlinkLPlug = -1
	eyeBlinkRPlug = -1


	# Find Plug number of EyeBlinks in ArKitBlendshape
	for i in range(len(orderedBlendShapeNamesForArKit)):
		print (orderedBlendShapeNamesForArKit[i])
		if orderedBlendShapeNamesForArKit[i] == None:
			continue
		if "eyeBlink_L" in orderedBlendShapeNamesForArKit[i]:
			eyeBlinkLPlug = i
		if "eyeBlink_R" in orderedBlendShapeNamesForArKit[i]:
			eyeBlinkRPlug = i
		if eyeBlinkLPlug > -1 and eyeBlinkRPlug > -1:
			continue	

	# Find EyeBlinkInter meshnames attached to ZbrushBlendshapes
	# as they are not connected to ArKitBlendshape
	for i in range(len(blendshapes_attached_to_zbrushBlendshapeNode)):
		if "eyeBlinkInter_L" in blendshapes_attached_to_zbrushBlendshapeNode[i]:
			eyeBlinkInBetweenLShapeIndex = i
		if "eyeBlinkInter_R" in blendshapes_attached_to_zbrushBlendshapeNode[i]:
			eyeBlinkInBetweenRShapeIndex = i

	if (eyeBlinkInBetweenRShapeIndex == -1):
		print ("eyeBlinkInBetweenRShape not found. Existing.. ")
		return
	if (eyeBlinkInBetweenLShapeIndex == -1):
		print ("eyeBlinkInBetweenLShape not found. Existing.. ")
		return	

	eyeBlinkInBetweenLShapeName = blendShapeLib.get_connected_mesh_for_blendshape_index(zbrushBlendshapeNodeName, eyeBlinkInBetweenLShapeIndex)
	eyeBlinkInBetweenRShapeName = blendShapeLib.get_connected_mesh_for_blendshape_index(zbrushBlendshapeNodeName, eyeBlinkInBetweenRShapeIndex)

	if eyeBlinkLPlug == -1 or eyeBlinkRPlug == -1:
		print("EyeBlink blendshape could not be found")
	else:
		cmds.blendShape(blendshapeNodeName, edit=True, ib=True, t=(baseMeshName, eyeBlinkLPlug, eyeBlinkInBetweenLShapeName, 0.5) )
		cmds.blendShape(blendshapeNodeName, edit=True, ib=True, t=(baseMeshName, eyeBlinkRPlug, eyeBlinkInBetweenRShapeName, 0.5) )

# def connectBlendShapeWithMoCapFileReader(arKitPoseNames, blendshapeNodeName, prefix ="", moCapDataReaderNodeName = "MocapDataReader1"):
# 	dataReaderNodeName = cmds.ls(moCapDataReaderNodeName)
# 	if dataReaderNodeName == []:
# 		dataReaderNodeName = cmds.createNode("MocapDataReader")
# 	else:
# 		dataReaderNodeName = dataReaderNodeName[0]
# 	i = 0
# 	poseName = arKitPoseNames[0]
# 	for poseName in arKitPoseNames:
# 		try:
# 			cmds.connectAttr(dataReaderNodeName + ".poseLerp[" + str(i) + "]", blendshapeNodeName + "." + poseName,f=True)
# 		except:
# 			#print(sys.exc_info())
# 			print("Couldn't connect : " + prefix + poseName)
# 		i = i + 1;

def connectBlendShapeWithMoCapFileReader(arKitPoseNames, blendshapeNodeName, orderedPoseNamesOfBlendshape, prefix ="", moCapDataReaderNodeName = "MocapDataReader1"):
	dataReaderNodeName = cmds.ls(moCapDataReaderNodeName)
	if dataReaderNodeName == []:
		dataReaderNodeName = cmds.createNode("MocapDataReaderWithCurve")
	else:
		dataReaderNodeName = dataReaderNodeName[0]

	for i in range(len(arKitPoseNames)):
		poseName = arKitPoseNames[i]
		blendshapePlugName = orderedPoseNamesOfBlendshape[i]
		sourcePlug = dataReaderNodeName + "." + orderedPoseNamesOfBlendshape[i]
		destPlug = blendshapeNodeName + "." + orderedPoseNamesOfBlendshape[i]
		try:
			cmds.connectAttr(sourcePlug, destPlug ,f=True)
		except:
			try:
				if "Down" in destPlug:
					destPlug = destPlug.replace("Down", "Dwn")
				cmds.connectAttr(sourcePlug, destPlug,f=True)
			except:
				#print(sys.exc_info())
				print("Couldn't connect : " + prefix + poseName)

		
	#cmds.connectAttr -f MocapDataReader1.poseLerp[0] model:arKitBlendShapes.browDown_L;


# -----------------------------------------------------------------------------------------------

arKitPoseNames = [
	"browDown_L","browDown_R", "browInnerUp","browOuterUp_L","browOuterUp_R",
	"cheekPuff","cheekSquint_L","cheekSquint_R","eyeBlink_L", "eyeBlink_R", 
	"eyeLookDown_L", "eyeLookDown_R", "eyeLookIn_L", "eyeLookIn_R", "eyeLookOut_L", 
	"eyeLookOut_R", "eyeLookUp_L","eyeLookUp_R","eyeSquint_L","eyeSquint_R","eyeWide_L",
	"eyeWide_R","jawForward","jaw_L","jawOpen","jaw_R","mouthClose","mouthDimple_L",
	"mouthDimple_R","mouthFrown_L","mouthFrown_R","mouthFunnel","mouth_L","mouthLowerDown_L",
	"mouthLowerDown_R","mouthPress_L","mouthPress_R","mouthPucker","mouth_R","mouthRollLower",
	"mouthRollUpper","mouthShrugLower","mouthShrugUpper","mouthSmile_L","mouthSmile_R","mouthStretch_L",
	"mouthStretch_R","mouthUpperUp_L","mouthUpperUp_R","noseSneer_L","noseSneer_R","tongueOut"
]



meshNames = cmds.ls(sl =True)
baseMeshName = meshNames[0]
arKitblendshapeNodeName = "arKitBlendShapes"
zbrushblendshapeNodeName = "model:facialBlendshapes:cat_Blendshape"
# Run these in rig file - To connect blendshapes with base mesh and MoCapDataReader node

prefix = "model:"
orderedIndicesOfBlendshapeForArKit,orderedPoseNamesOfBlendshapeForArKit, orderedBlendShapesForArKit = blendShapeLib.get_blendshape_target_indices_of_poses(zbrushblendshapeNodeName, arKitPoseNames)
arKitblendshapeNodeName = connectBlendshapesWithBaseMesh(orderedBlendShapesForArKit, baseMeshName, arKitblendshapeNodeName, zbrushblendshapeNodeName)
connectBlendShapeWithMoCapFileReader(arKitPoseNames, blendshapeNodeName, orderedPoseNamesOfBlendshapeForArKit, prefix)
