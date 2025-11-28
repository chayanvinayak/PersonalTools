import sys, os
import maya.cmds as cmds
import maya.OpenMaya as OpenMaya
import maya.OpenMayaMPx as OpenMayaMPx
import maya.mel as mel

k_faceMoCapPrefix = "cvg_faceControlSet"
k_poseCombiner_nodeId = 0x00136587
k_pose_nodeId = 0x00136588
k_poseLerp_nodeId = 0x00136586
k_faceCtrl_nodeId = 0x00136589
k_mocapFileReader_nodeId = 0x00136590
k_holdMatrix_nodeId = 1146112077
k_posePrefix = "cvg_"
k_restPosePrefix = "restPos"
# arKitPoseNames = ["eyeBlink_L", "eyeBlink_R", "eyeLookDown_L", "eyeLookDown_R", "eyeLookIn_L", "eyeLookIn_R", "eyeLookOut_L", 
# 				  "eyeLookOut_R", "eyeLookUp_L","eyeLookUp_R","eyeSquint_L","eyeSquint_R","eyeWide_L","eyeWide_R","jawForward",
# 				  "jawLeft","jawRight","jawOpen","mouthClose","mouthFunnel","mouthPucker","mouthLeft","mouthRight","mouthSmile_L",
# 				  "mouthSmile_R","mouthFrown_L","mouthFrown_R","mouthDimple_L","mouthDimple_R","mouthStretch_L","mouthStretch_R",
# 				  "mouthRollLower","mouthRollUpper","mouthShrugLower","mouthShrugUpper","mouthPress_L","mouthPress_R","mouthLowerDown_L",
# 				  "mouthLowerDown_R","mouthUpperUp_L","mouthUpperUp_R","browDown_L","browDown_R","browInnerUp","browOuterUp_L",
# 				  "browOuterUp_R","cheekPuff","cheekSquint_L","cheekSquint_R","noseSneer_L","noseSneer_R","tongueOut"]

# arKitPoseNames = ["eyeBlinkLeft", "eyeBlinkRight", "eyeLookDownLeft", "eyeLookDownRight", "eyeLookUpLeft","eyeLookUpRight","eyeSquintLeft","eyeSquintRight","eyeWideLeft","eyeWideRight","jawForward",
# 				  "jawLeft","jawRight","jawOpen","mouthClose","mouthFunnel","mouthPucker","mouthLeft","mouthRight","mouthSmileLeft",
# 				  "mouthSmileRight","mouthFrownLeft","mouthFrownRight","mouthRollLower","mouthRollUpper","mouthLowerDownLeft",
# 				  "mouthLowerDownRight","mouthUpperUpLeft","mouthUpperUpRight","browDownLeft","browDownRight","browInnerUp","browOuterUpLeft",
# 				  "browOuterUpRight","cheekPuff","cheekSquintLeft","cheekSquintRight","noseSneerLeft","noseSneerRight","tongueOut"]

#orderOfPosesInUnityClip
arKitPoseNames = ["browDown_L","browDown_R", "browInnerUp","browOuterUp_L","browOuterUp_R",
				  "cheekPuff","cheekSquint_L","cheekSquint_R","eyeBlink_L", "eyeBlink_R", 
				  "eyeLookDown_L", "eyeLookDown_R", "eyeLookIn_L", "eyeLookIn_R", "eyeLookOut_L", 
				  "eyeLookOut_R", "eyeLookUp_L","eyeLookUp_R","eyeSquint_L","eyeSquint_R","eyeWide_L",
				  "eyeWide_R","jawForward","jawLeft","jawOpen","jawRight","mouthClose","mouthDimple_L",
				  "mouthDimple_R","mouthFrown_L","mouthFrown_R","mouthFunnel","mouthLeft","mouthLowerDown_L",
				  "mouthLowerDown_R","mouthPress_L","mouthPress_R","mouthPucker","mouthRight","mouthRollLower",
				  "mouthRollUpper","mouthShrugLower","mouthShrugUpper","mouthSmile_L","mouthSmile_R","mouthStretch_L",
				  "mouthStretch_R","mouthUpperUp_L","mouthUpperUp_R","noseSneer_L","noseSneer_R","tongueOut"]

def GetTimeNode():
	mIt = OpenMaya.MItDependencyNodes(OpenMaya.MFn.kTime)
	mFnDependNode_time = None
	while(not mIt.isDone()):
		mObj_current = mIt.item()
		mFnDependNode_time = OpenMaya.MFnDependencyNode(mObj_current)
		mIt.next()
	return mFnDependNode_time

def findDependNodesWithId(node_id):
	mIt = OpenMaya.MItDependencyNodes(OpenMaya.MFn.kDependencyNode)
	mFnDependNodes = []
	while(not mIt.isDone()):
		mObj_current = mIt.thisNode()
		mFnDependNode = OpenMaya.MFnDependencyNode(mObj_current)
		if mFnDependNode.typeId().id() == node_id:
			mFnDependNodes.append(mFnDependNode)
		mIt.next()
	return mFnDependNodes

def GetSelected():
	# Returns MDagPathArray of all selected transform nodes
	activeSelectionList = OpenMaya.MSelectionList()
	OpenMaya.MGlobal.getActiveSelectionList(activeSelectionList)
	mDagPathArray_items = OpenMaya.MDagPathArray()

	for i in range(activeSelectionList.length()):
		mDagPath = OpenMaya.MDagPath()
		mObj = OpenMaya.MObject()
		activeSelectionList.getDagPath(i, mDagPath, mObj)
		mDagPathArray_items.append(mDagPath)
	return mDagPathArray_items



def CreateFaceCtrls(mDagPathArray_faceControls):
	mFnDependNode_faceCtrlNode = OpenMaya.MFnDependencyNode()
	mObj_faceCtrlNode = mFnDependNode_faceCtrlNode.create(OpenMaya.MTypeId(k_faceCtrl_nodeId), k_faceMoCapPrefix)
	mPlug_matrix_faceCtrl  = mFnDependNode_faceCtrlNode.findPlug("matrix")
	mDGModifier = OpenMaya.MDGModifier()
	for i in range(mDagPathArray_faceControls.length()):
		mFnDependNode = OpenMaya.MFnDependencyNode(mDagPathArray_faceControls[i].node())
		mPlug_matrix = mFnDependNode.findPlug("matrix")

		mFnDependNode_composeMatrix = OpenMaya.MFnDependencyNode()
		mFnDependNode_composeMatrix.create(OpenMaya.MTypeId(1476395777), mFnDependNode.name() + "_compMat")

		mPlug_inTrans_compM = mFnDependNode_composeMatrix.findPlug("inputTranslate")
		mPlug_inRot_compM = mFnDependNode_composeMatrix.findPlug("inputRotate")
		mPlug_inScale_compM = mFnDependNode_composeMatrix.findPlug("inputScale")

		mPlug_trans_Ctrlr = mFnDependNode.findPlug("translate")
		mPlug_rot_Ctrlr = mFnDependNode.findPlug("rotate")
		mPlug_scale_Ctrlr = mFnDependNode.findPlug("scale")

		mDGModifier.connect(mPlug_trans_Ctrlr, mPlug_inTrans_compM)
		mDGModifier.connect(mPlug_rot_Ctrlr, mPlug_inRot_compM)
		mDGModifier.connect(mPlug_scale_Ctrlr, mPlug_inScale_compM)
		mDGModifier.doIt()


		mPlug_outputMatrix_compM = mFnDependNode_composeMatrix.findPlug("outputMatrix")
		mDGModifier.connect(mPlug_outputMatrix_compM, mPlug_matrix_faceCtrl.elementByLogicalIndex(i))
		mDGModifier.doIt()

		# Also attach holdMatrix node to each matrix element of FaceControl_node
		# which will be used later to edit and save poses
		mFnDepend_holdMatrix = OpenMaya.MFnDependencyNode()
		mFnDepend_holdMatrix.create(OpenMaya.MTypeId(k_holdMatrix_nodeId), mFnDependNode.name()+ "_matHolder")
		mPlug_inMatrix_holdMatrix = mFnDepend_holdMatrix.findPlug("inMatrix")
		mDGModifier.connect(mPlug_matrix_faceCtrl.elementByLogicalIndex(i), mPlug_inMatrix_holdMatrix)
		mDGModifier.doIt()		
	return mFnDependNode_faceCtrlNode
	

def CreateRestPosFromFaceCtrlNode(mFnDependNode_faceCtrlNode):
	mFnDependNode_restPose = OpenMaya.MFnDependencyNode()
	mObj_restPos = mFnDependNode_restPose.create(OpenMaya.MTypeId(k_pose_nodeId), k_restPosePrefix)
	mPlug_matrix_restPose  = mFnDependNode_restPose.findPlug("inMatrix")
	mPlug_matrix_faceCtrl  = mFnDependNode_faceCtrlNode.findPlug("matrix")
	mPlug_name_restPose = mFnDependNode_restPose.findPlug("name")
	mPlug_name_restPose.setString("RestPose")
	mDGModifier = OpenMaya.MDGModifier() 
	for i in range(mPlug_matrix_faceCtrl.evaluateNumElements()):
		mDGModifier.connect(mPlug_matrix_faceCtrl.elementByLogicalIndex(i), mPlug_matrix_restPose.elementByLogicalIndex(i) )
		mDGModifier.doIt()
	return mFnDependNode_restPose



def CreateArKitPoses(mFnDependNode_restPose): 
	mPlug_outMatrix_restPose  = mFnDependNode_restPose.findPlug("outMatrix")
	numElements = mFnDependNode_restPose.findPlug("inMatrix").numElements()
	array_mFnDependNode_poses = []
	mDGModifier = OpenMaya.MDGModifier() 
	for i in range(len(arKitPoseNames)):
		mFnDependNode_pose = OpenMaya.MFnDependencyNode()
		mObj_Pose = mFnDependNode_pose.create(OpenMaya.MTypeId(k_pose_nodeId), arKitPoseNames[i])
		mPlug_inMatrix_pose  = mFnDependNode_pose.findPlug("inMatrix")
		mPlug_name_pose = mFnDependNode_pose.findPlug("name")
		mPlug_name_pose.setString(arKitPoseNames[i])
		array_mFnDependNode_poses.append(mFnDependNode_pose)
		for j in range(numElements):
			mDGModifier.connect(mPlug_outMatrix_restPose.elementByLogicalIndex(j), mPlug_inMatrix_pose.elementByLogicalIndex(j) )
			mDGModifier.doIt()
		# It is important to run a separate loop otherwise if the plug property is set to Delete when disconnected
		# only one element of plug will keep overwriting everytime 
		# eg: tAttr.setDisconnectBehavior(OpenMaya.MFnAttribute.kDelete)
		for j in range(numElements):
			mDGModifier.disconnect(mPlug_outMatrix_restPose.elementByLogicalIndex(j), mPlug_inMatrix_pose.elementByLogicalIndex(j) )
			mDGModifier.doIt()
	return array_mFnDependNode_poses

	
def CreatePoseLerpForPoses(mFnDependNode_restPose, array_mFnDependNode_poses):	
	mFnDependNode_fileReader = OpenMaya.MFnDependencyNode()
	# Create MoCapDataReader node and connect it with "blend" of all PoseLerp nodes
	#  +-----------------+							+---------------+					  +----------+
	#  | MocapFileReader |(PoseLerp[i])  --> (inputB) | AdditiveBlend | (output)  --> (blend)| PoseLerp |
	#  |_________________|							|_______________|					  |__________|
	#
	#

	mDGModifier = OpenMaya.MDGModifier()

	mFnDependNode_fileReader.create(OpenMaya.MTypeId(k_mocapFileReader_nodeId), "MoCapFileReader")
	mPlug_poseLerp_fileReader  = mFnDependNode_fileReader.findPlug("poseLerp")
	array_mFnDependNode_poseLerps = []
	for i in range(len(array_mFnDependNode_poses)):
		mFnDependNode_posLerp = OpenMaya.MFnDependencyNode()
		mFnDependNode_posLerp.create(OpenMaya.MTypeId(k_poseLerp_nodeId ), array_mFnDependNode_poses[i].name() + "_lerp")
		array_mFnDependNode_poseLerps.append(mFnDependNode_posLerp)

		mFnDependNode_posLerpBlend = OpenMaya.MFnDependencyNode()
		mFnDependNode_posLerpBlend.create(OpenMaya.MTypeId(1094861132), array_mFnDependNode_poses[i].name() + "_lerpBlend")
		mPlug_inputB_poseLerpBlendNode = mFnDependNode_posLerpBlend.findPlug("inputB")
		mPlug_output_poseLerpBlendNode = mFnDependNode_posLerpBlend.findPlug("output")

		mPlug_restMat_lerp = mFnDependNode_posLerp.findPlug("restMat")
		mPlug_inMatrix_lerp  = mFnDependNode_posLerp.findPlug("inMatrix")
		mPlug_outMatrix_pose  = array_mFnDependNode_poses[i].findPlug("outMatrix")
		mPlug_outMatrix_restPose  = mFnDependNode_restPose.findPlug("outMatrix")

		mPlug_blend_posLerp  = mFnDependNode_posLerp.findPlug("blend")
		mDGModifier.connect(mPlug_poseLerp_fileReader.elementByLogicalIndex(i), mPlug_inputB_poseLerpBlendNode)
		mDGModifier.doIt()

		mDGModifier.connect(mPlug_output_poseLerpBlendNode, mPlug_blend_posLerp)
		mDGModifier.doIt()
		
		
		for j in range(mPlug_outMatrix_restPose.numElements()):
			mDGModifier.connect(mPlug_outMatrix_restPose.elementByLogicalIndex(j), mPlug_restMat_lerp.elementByLogicalIndex(j) )
			mDGModifier.doIt()
			
		for j in range(mPlug_outMatrix_restPose.numElements()):
			mDGModifier.connect(mPlug_outMatrix_pose.elementByLogicalIndex(j), mPlug_inMatrix_lerp.elementByLogicalIndex(j) )
			mDGModifier.doIt()
	return array_mFnDependNode_poseLerps


def CreatePoseCombinerForEachController(array_mFnDependNode_poseLerps, mFnDependNode_restPose, mDagPathArray_faceControls):
	mPlug_outMatrix_restPose  = mFnDependNode_restPose.findPlug("outMatrix")
	mDGModifier = OpenMaya.MDGModifier()
	array_mFnDependNode_decomposeMatrix = []
	for i in range(mPlug_outMatrix_restPose.numElements()):
		mFnDependNode_posCombiner = OpenMaya.MFnDependencyNode()
		faceCtrlObj_name = mDagPathArray_faceControls[i].partialPathName().strip("|")
		mFnDependNode_posCombiner.create(OpenMaya.MTypeId(k_poseCombiner_nodeId ), faceCtrlObj_name + "_combiner")
		
		# Step 1: Create one "PoseCombiner" node and one "decomposeMatrix" node for each controller which in this case is each matrix input of a pose node
		mFnDependNode_decompMat = OpenMaya.MFnDependencyNode()
		mFnDependNode_decompMat.create(OpenMaya.MTypeId(1476395776), faceCtrlObj_name + "_decomp")	
		array_mFnDependNode_decomposeMatrix.append(mFnDependNode_decompMat)
		# Step 2: connect "PoseCombiner" node and "decomposeMatrix" node
		mPlug_outMat_combiner = mFnDependNode_posCombiner.findPlug("outMatrix")
		mPlug_inMat_decompMat = mFnDependNode_decompMat.findPlug("inputMatrix")
		mDGModifier.connect(mPlug_outMat_combiner, mPlug_inMat_decompMat)
		mDGModifier.doIt()
		
		
	
		# Step 3: collect matrix inputs from all the poses and connect them woth	
		mPlug_restPosMatrix_combiner  =  mFnDependNode_posCombiner.findPlug("restPoseMat")
		mPlug_inMatrix_combiner  = mFnDependNode_posCombiner.findPlug("inMatrix")
		mDGModifier.connect(mPlug_outMatrix_restPose.elementByLogicalIndex(i), mPlug_restPosMatrix_combiner )
		mDGModifier.doIt()
		for j in range(len(array_mFnDependNode_poseLerps)):
			mPlug_outMatrix_pose  = array_mFnDependNode_poseLerps[j].findPlug("outMatrix")
			mDGModifier.connect(mPlug_outMatrix_pose.elementByLogicalIndex(i), mPlug_inMatrix_combiner.elementByLogicalIndex(j) )
			mDGModifier.doIt()
		
	return array_mFnDependNode_decomposeMatrix
		

def ConnectDecomposeMatrixWithFaceControllers(array_mFnDependNode_decomposeMatrix, mFnDependNode_faceCtrlNode, mDagPathArray_faceControls, mFnDependNode_restPose):
	# Step 1: Disconnect faceControl--> RestPos connections otherwise connections will be cyclic 
	#		 after dcomposeMatrix will be connected to face controllers
		

	mPlug_inMatrix_restPose  = mFnDependNode_restPose.findPlug("inMatrix")
	mPlug_matrix_faceCtrl  = mFnDependNode_faceCtrlNode.findPlug("matrix")	

	for i in range(mPlug_matrix_faceCtrl.evaluateNumElements()):
		mDGModifier = OpenMaya.MDGModifier()
		mDGModifier.disconnect(mPlug_matrix_faceCtrl.elementByLogicalIndex(i), mPlug_inMatrix_restPose.elementByLogicalIndex(i) )
		mDGModifier.doIt()

	# Step 2: Connect decompose matrix with animBlendnode which then connects to face controller.
	for i in range(len(array_mFnDependNode_decomposeMatrix)):

		# DecomposeMatrix plugs
		mFnDependNode_decompMat = array_mFnDependNode_decomposeMatrix[i]
		mPlug_outTransX_decompMat = mFnDependNode_decompMat.findPlug("outputTranslateX")
		mPlug_outTransY_decompMat = mFnDependNode_decompMat.findPlug("outputTranslateY")
		mPlug_outTransZ_decompMat = mFnDependNode_decompMat.findPlug("outputTranslateZ")

		mPlug_outRotX_decompMat = mFnDependNode_decompMat.findPlug("outputRotateX")
		mPlug_outRotY_decompMat = mFnDependNode_decompMat.findPlug("outputRotateY")
		mPlug_outRotZ_decompMat = mFnDependNode_decompMat.findPlug("outputRotateZ")

		mPlug_outScaleX_decompMat = mFnDependNode_decompMat.findPlug("outputScaleX")
		mPlug_outScaleY_decompMat = mFnDependNode_decompMat.findPlug("outputScaleY")
		mPlug_outScaleZ_decompMat = mFnDependNode_decompMat.findPlug("outputScaleZ")
		
		# Facecontroller plugs
		mFnDagNode_faceCtrlObj = OpenMaya.MFnDagNode(mDagPathArray_faceControls[i].node())
		mPlug_translateX_faceCtrl = mFnDagNode_faceCtrlObj.findPlug("translateX")
		mPlug_translateY_faceCtrl = mFnDagNode_faceCtrlObj.findPlug("translateY")
		mPlug_translateZ_faceCtrl = mFnDagNode_faceCtrlObj.findPlug("translateZ")

		mPlug_rotX_faceCtrl = mFnDagNode_faceCtrlObj.findPlug("rotateX")
		mPlug_rotY_faceCtrl = mFnDagNode_faceCtrlObj.findPlug("rotateY")
		mPlug_rotZ_faceCtrl = mFnDagNode_faceCtrlObj.findPlug("rotateZ")

		mPlug_scaleX_faceCtrl = mFnDagNode_faceCtrlObj.findPlug("scaleX")
		mPlug_scaleY_faceCtrl = mFnDagNode_faceCtrlObj.findPlug("scaleY")
		mPlug_scaleZ_faceCtrl = mFnDagNode_faceCtrlObj.findPlug("scaleZ")



		# Create animBlend-Linear Node for each plug
		blendLinear_inPlugs = [mPlug_outTransX_decompMat, mPlug_outTransY_decompMat, mPlug_outTransZ_decompMat,
					mPlug_outScaleX_decompMat, mPlug_outScaleX_decompMat, mPlug_outScaleX_decompMat]
		blendLinear_outPlugs = [mPlug_translateX_faceCtrl, mPlug_translateY_faceCtrl, mPlug_translateZ_faceCtrl,
					mPlug_scaleX_faceCtrl, mPlug_scaleY_faceCtrl, mPlug_scaleZ_faceCtrl]

		array_BlendNodes = []
		
		for j in range(len(blendLinear_inPlugs)):
			mFnDependNode_animBlendNode = OpenMaya.MFnDependencyNode()
			# animBlendNodeAdditiveDL1 node
			mFnDependNode_animBlendNode.create(OpenMaya.MTypeId(1094861132), mPlug_outTransX_decompMat.name() + "_blend")
			mPlug_inputB_blendNode = mFnDependNode_animBlendNode.findPlug("inputB")
			mPlug_output_blendNode = mFnDependNode_animBlendNode.findPlug("output")
			
			try:
				mDGModifier = OpenMaya.MDGModifier()
				mDGModifier.connect(blendLinear_inPlugs[j], mPlug_inputB_blendNode)
				mDGModifier.doIt()
			except:
				print (blendLinear_inPlugs[j].name(), mPlug_inputB_blendNode.name(), "Couldn't be connected")

			try:
				mDGModifier = OpenMaya.MDGModifier()
				mDGModifier.connect(mPlug_output_blendNode, blendLinear_outPlugs[j])
				mDGModifier.doIt()
			except:
				print (mPlug_output_blendNode.name(), blendLinear_outPlugs[j].name(), "Couldn't be connected")

			array_BlendNodes.append(mFnDependNode_animBlendNode)

		# Create animBlend-Angular Node for each plug

		blendAngular_inPlugs = [mPlug_outRotX_decompMat, mPlug_outRotY_decompMat, mPlug_outRotZ_decompMat]
		blendAngular_outPlugs = [mPlug_rotX_faceCtrl, mPlug_rotY_faceCtrl, mPlug_rotZ_faceCtrl]

		for j in range(len(blendAngular_inPlugs)):
			mFnDependNode_animBlendNode = OpenMaya.MFnDependencyNode()
			# animBlendNodeAdditiveDA1 node
			mFnDependNode_animBlendNode.create(OpenMaya.MTypeId(1094861121), mPlug_outTransX_decompMat.name() + "_blend")
			mPlug_inputB_blendNode = mFnDependNode_animBlendNode.findPlug("inputB")
			mPlug_output_blendNode = mFnDependNode_animBlendNode.findPlug("output")
			try:
				mDGModifier = OpenMaya.MDGModifier()
				mDGModifier.connect(blendAngular_inPlugs[j], mPlug_inputB_blendNode)
				mDGModifier.doIt()
			except:
				print (blendAngular_inPlugs[j].name(), mPlug_inputB_blendNode.name(), "Couldn't be connected")
			
			try:
				mDGModifier = OpenMaya.MDGModifier()
				mDGModifier.connect(mPlug_output_blendNode, blendAngular_outPlugs[j])
				mDGModifier.doIt()
			except:
				print (mPlug_output_blendNode.name(), blendAngular_outPlugs[j].name(), "Couldn't be connected")

			array_BlendNodes.append(mFnDependNode_animBlendNode)



def SetupFacialMoCapWithSelectedCtrls():
	# This function creates a complete facial moCap setup on the selected Objects.
	mDagPathArray_faceControls = GetSelected()
	mFnDependNode_faceCtrlNode = CreateFaceCtrls(mDagPathArray_faceControls)
	mFnDependNode_restPose = CreateRestPosFromFaceCtrlNode(mFnDependNode_faceCtrlNode)

	array_mFnDependNode_poses = CreateArKitPoses(mFnDependNode_restPose)
	array_mFnDependNode_poseLerps = CreatePoseLerpForPoses(mFnDependNode_restPose, array_mFnDependNode_poses)
	array_mFnDependNode_decomposeMatrix = CreatePoseCombinerForEachController(array_mFnDependNode_poseLerps, mFnDependNode_restPose, mDagPathArray_faceControls)
	ConnectDecomposeMatrixWithFaceControllers(array_mFnDependNode_decomposeMatrix, mFnDependNode_faceCtrlNode, mDagPathArray_faceControls, mFnDependNode_restPose)

def CollectPoseNodes():
	# This functions finds out the pose nodes in the scene (connected to MoCapDataReader)
	# and returns 
	# dict["poseName"] = [mDependNode_pose, mDependNode_poseLerp, is_poseLerp_enabled]

	dict_poseName_and_poseNodes = {}
	
	# find Pose nodes
	array_mFnDependPoseNodes = findDependNodesWithId(OpenMaya.MTypeId(k_pose_nodeId).id())

	# find PoseLerp nodes connected to Pose Nodes
	for i in range(len(array_mFnDependPoseNodes)):
		mFnDepend_poseNode = array_mFnDependPoseNodes[i]
		mPlug_name_pose =  mFnDepend_poseNode.findPlug("name")
		mPlug_outMatrix_pose =  mFnDepend_poseNode.findPlug("outMatrix")
		mPlugArray_connectedTo = OpenMaya.MPlugArray()
		mPlug_outMatrix_pose.elementByLogicalIndex(0).connectedTo(mPlugArray_connectedTo, False, True)
		
		poseName = mPlug_name_pose.asString()
		mFnDepend_poseLerpNode = None
		is_poseLerp_enabled = True
		print(mFnDepend_poseNode.name())
		
		if mPlugArray_connectedTo.length() > 0 and "inMatrix[" in mPlugArray_connectedTo[0].name():
			# checking "matrix[" because restPose is connected to lerpNodes through restMat[] plug
			# and all other Pose nodes are connected to lerpNodes through matrix[] plug
			# and we only want to exclude restPose node from following calculation as there is no Lerp 
			# node that is specific for restPose
			mFnDepend_poseLerpNode = OpenMaya.MFnDependencyNode(mPlugArray_connectedTo[0].node())
			mPlug_enabled_poseLerp =  mFnDepend_poseLerpNode.findPlug("enabled")
			is_poseLerp_enabled = mPlug_enabled_poseLerp.asBool()
		dict_poseName_and_poseNodes[poseName] = [mFnDepend_poseNode, mFnDepend_poseLerpNode, is_poseLerp_enabled]
	return dict_poseName_and_poseNodes

def FindFacialControlSetNode():
	array_mFnDependPoseNodes = findDependNodesWithId(OpenMaya.MTypeId(k_faceCtrl_nodeId).id())
	if len(array_mFnDependPoseNodes) > 0:
		return array_mFnDependPoseNodes[0]
	else:
		return None

def FindMcCapDataReaderNode():
	array_mFnDependMoCapDataReaderNodes = findDependNodesWithId(OpenMaya.MTypeId(k_mocapFileReader_nodeId).id())
	if len(array_mFnDependMoCapDataReaderNodes) > 0:
		return array_mFnDependMoCapDataReaderNodes[0]
	else:
		return None
def SelectFaceControls(mFnDepend_facialControlSetNode):
	mPlug_matrix_faceCtrlNode = mFnDepend_facialControlSetNode.findPlug("matrix")
	mPlug_outMatrix_PoseNode = mDependNode_pose.findPlug("outMatrix")

	mPlugArray_connectedTo = OpenMaya.MPlugArray()
	for i in range(mPlug_matrix_faceCtrlNode.numElements()):
		mPlug_matrix_faceCtrlNode.elementByLogicalIndex(i).connectedTo(mPlugArray_connectedTo, True, False)
		mFnDepend_rigController = OpenMaya.MFnDependencyNode(mPlugArray_connectedTo[0].node())


def EditPose(mDependNode_pose, mFnDepend_poseLerpNode, mFnDepend_facialControlSetNode, moCapDataReaderNode, dict_poseName_and_poseNodes):
	# Step 1: Make sure that "blend" plug is unlocked before setting the value
	array_mPlug_blend = []
	for key in dict_poseName_and_poseNodes.keys():
		if dict_poseName_and_poseNodes[key][1] != None:
			mPlug_blend = dict_poseName_and_poseNodes[key][1].findPlug("blend")
			if mPlug_blend != None:
				array_mPlug_blend.append(mPlug_blend)
	
	for i in range(len(array_mPlug_blend)):
		if array_mPlug_blend[i].isLocked:
			array_mPlug_blend[i].setLocked(False)
			array_mPlug_blend[i].setFloat(0.0)

	#Step 2:  Set the value of Lerp of pose that is being modified as 1
	print (mFnDepend_poseLerpNode.name())
	mPlug_blend_poseLerp =  mFnDepend_poseLerpNode.findPlug("blend")
	mPlug_blend_poseLerp.setFloat(1.0)
	mPlug_blend_poseLerp.setLocked(True)

	#array_mFnDependPoseLerpNodes = []
	#array_mFnDependPoseLerpNodes = findDependNodesWithId(OpenMaya.MTypeId(k_poseLerp_nodeId).id())
	# for i in range(len(array_mFnDependPoseLerpNodes)):
	# 	mPlug_blend_poseLerp = array_mFnDependPoseLerpNodes[i].findPlug("blend")
	# 	if mPlug_blend_poseLerp.isLocked:
	# 		mPlug_blend_poseLerp.setLocked(False)
	# 		mPlug_blend_poseLerp.setFloat(0.0)

	# #Step 2:  Set the value of Lerp of pose that is being modified as 1
	# print (mFnDepend_poseLerpNode.name())
	# mPlug_blend_poseLerp =  mFnDepend_poseLerpNode.findPlug("blend")
	# mPlug_blend_poseLerp.setFloat(1.0)
	# mPlug_blend_poseLerp.setLocked(True)



def SavePose(mDependNode_pose, mFnDepend_poseLerpNode, mFnDepend_facialControlSetNode, moCapDataReaderNode, dict_poseName_and_poseNodes):
	# Step 1: Disconnect all the hold_matrix nodes from faceControlSet node
	#		 so that we can preverse the matrices of all the face controls
	#		 when dependency graph updates
	array_mFnDepend_holdMatrix = []
	mPlug_matrix_faceCtrlNode = mFnDepend_facialControlSetNode.findPlug("matrix")
	mPlugArray_connectedTo = OpenMaya.MPlugArray()
	for i in range(mPlug_matrix_faceCtrlNode.numElements()):
		mPlug_matrix_faceCtrlNode.elementByLogicalIndex(i).connectedTo(mPlugArray_connectedTo, False, True)
		mFnDepend_holdMatrix = OpenMaya.MFnDependencyNode(mPlugArray_connectedTo[0].node())
		array_mFnDepend_holdMatrix.append(mFnDepend_holdMatrix)
		mDGModifier = OpenMaya.MDGModifier()
		mDGModifier.disconnect(mPlug_matrix_faceCtrlNode.elementByLogicalIndex(i),mPlugArray_connectedTo[0])
		mDGModifier.doIt()


	# Step 2: Then connect hold_matrix nodes to the pose node to transfer 
	#		 the values to the Pose
	mPlug_inMatrix_Pose = mDependNode_pose.findPlug("inMatrix")
	
	for i in range(len(array_mFnDepend_holdMatrix)):
		mPlug_outMat_holdMatrix = array_mFnDepend_holdMatrix[i].findPlug("outMatrix")
		mDGModifier = OpenMaya.MDGModifier()
		mDGModifier.connect(mPlug_outMat_holdMatrix, mPlug_inMatrix_Pose.elementByLogicalIndex(i))
		mDGModifier.doIt()

	# Step 3: Disconnect hold_matrix node from Pose nodes and connected them back to faceControlSet node
	for i in range(len(array_mFnDepend_holdMatrix)):
		mPlug_inMat_holdMatrix = array_mFnDepend_holdMatrix[i].findPlug("inMatrix")
		mPlug_outMat_holdMatrix = array_mFnDepend_holdMatrix[i].findPlug("outMatrix")
		mDGModifier = OpenMaya.MDGModifier()
		mDGModifier.disconnect(mPlug_outMat_holdMatrix, mPlug_inMatrix_Pose.elementByLogicalIndex(i))
		mDGModifier.doIt()
		
		mDGModifier.connect(mPlug_matrix_faceCtrlNode.elementByLogicalIndex(i),mPlug_inMat_holdMatrix)
		mDGModifier.doIt()


	# Step 4: Turn MoCapDataReader.enabled to True/On which was turned-off in EditPose()
	# if moCapDataReaderNode:
	# 	mPlug_enabled_moCapDataReader = moCapDataReaderNode.findPlug("frozen")
	# 	mPlug_enabled_moCapDataReader.setBool(True)

	# Step 5: Make sure that "blend" plug is unlocked for all PoseLerp Nodes 
	#         and set to 0.0
	array_mPlug_blend = []
	for key in dict_poseName_and_poseNodes.keys():
		if dict_poseName_and_poseNodes[key][1] != None:
			mPlug_blend = dict_poseName_and_poseNodes[key][1].findPlug("blend")
			if mPlug_blend != None:
				array_mPlug_blend.append(mPlug_blend)
	
	for i in range(len(array_mPlug_blend)):
		if array_mPlug_blend[i].isLocked():
			array_mPlug_blend[i].setLocked(False)
		array_mPlug_blend[i].setFloat(0.0)

	# Step 6: Set "blend" value of all other Pose to 0 and the one that is saved to 1
	mPlug_blend_poseLerp =  mFnDepend_poseLerpNode.findPlug("blend", True)
	if mPlug_blend_poseLerp.isLocked():
		mPlug_blend_poseLerp.setLocked(False)
	mPlug_blend_poseLerp.setFloat(1.0)


	# array_mFnDependPoseLerpNodes = findDependNodesWithId(OpenMaya.MTypeId(k_poseLerp_nodeId).id())
	# for i in range(len(array_mFnDependPoseLerpNodes)):
	# 	mPlug_blend_poseLerp = array_mFnDependPoseLerpNodes[i].findPlug("blend", True)
	# 	print ("Blend off : " + mPlug_blend_poseLerp.name() )
	# 	mPlug_blend_poseLerp.setLocked(False)
	

	# Step 6: Set "blend" value of all other Pose to 0 and the one that is saved to 1
	# for i in range(len(array_mFnDependPoseLerpNodes)):
	# 	mPlug_blend_poseLerp = array_mFnDependPoseLerpNodes[i].findPlug("blend", True)
	# 	print(mPlug_blend_poseLerp.name())
	# 	mPlug_blend_poseLerp.setFloat(0.0)
	# mPlug_blend_poseLerp =  mFnDepend_poseLerpNode.findPlug("blend", True)
	# mPlug_blend_poseLerp.setFloat(1.0)
	# print(mPlug_blend_poseLerp.asFloat())


def ResetPose(mDependNode_pose, mFnDepend_poseLerpNode, mFnDepend_facialControlSetNode, moCapDataReaderNode):
	array_mFnDependPoseLerpNodes = findDependNodesWithId(OpenMaya.MTypeId(k_poseLerp_nodeId).id())
	for i in range(len(array_mFnDependPoseLerpNodes)):
		mPlug_blend_poseLerp = array_mFnDependPoseLerpNodes[i].findPlug("blend")
		mPlug_blend_poseLerp.setLocked(False)
	
	mPlug_blend_poseLerp =  mFnDepend_poseLerpNode.findPlug("blend")
	mPlug_blend_poseLerp.setFloat(0.0)
	mPlug_blend_poseLerp.setFloat(1.0)		

	# # Step 2:  Set the value of Lerp of pose that is being modified as 1
	# print (mFnDepend_poseLerpNode.name())
	# mPlug_blend_poseLerp =  mFnDepend_poseLerpNode.findPlug("blend")
	# mPlug_blend_poseLerp.setFloat(1.0)
	# mPlug_blend_poseLerp.setLocked(True)

	# # Step 3:  Set the value of all other Lerp poses  as 0
	# for i in range(len(array_mFnDependPoseLerpNodes)):
	# 	mPlug_blend_poseLerp = array_mFnDependPoseLerpNodes[i].findPlug("blend")
	# 	if not mPlug_blend_poseLerp.isLocked:
	# 		mPlug_blend_poseLerp.setFloat(0.0)
	# 		mPlug_blend_poseLerp.setLocked(True)
