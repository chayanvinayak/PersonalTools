import maya.OpenMaya as OpenMaya
import maya.OpenMayaAnim as OpenMayaAnim
import maya.cmds as cmds
import maya.mel as mel
import sys
import math
import copy
import time
import importlib # for reload() a module in Python3

sys.path.append(r'C:\gitRepo\mayaTools\Maya-API utils\Rigging')
import mayaLib as ml
importlib.reload(ml)

ikFKBlendPLuginPath = r'C:\gitRepo\mayaTools\Maya-API utils\IKFK_BlendNode\IKFKBlend.py'

import meshLib as meshl
importlib.reload(meshl)

import mayaUtils as mu
curveRadius = 0.05

def CreateRibbonSetup(mDagPathArray_joints, grpName, curveZOffset = 2.0, mDagPath_ctrlCurveGrp = None, mDagPath_locatorGrp = None): 
	try:
		if mDagPath_ctrlCurveGrp == None:
			mDagPath_ctrlCurveGrp, mDagPath_locatorGrp = CreateCtrlGrp(ctrlGrpName + grpName, loctrGrpName + grpName)
	except:
		pass
	# Step 1 : Create 3 point Curve
	mPointArray_curvePoints = OpenMaya.MPointArray()
	
	if (mDagPathArray_joints.length() > 3):
		# Find position of 1st joint, last joint and for the middle position 
		# take average x and z of 1st and last joint and y of middle joint.
		
		mPoint_firstJ = OpenMaya.MPoint()
		mPoint_middleJ = OpenMaya.MPoint()
		mPoint_lastJ = OpenMaya.MPoint()

		# First value
		mFnTransform_joint = OpenMaya.MFnTransform(mDagPathArray_joints[0])
		mVector_pos = mFnTransform_joint.getTranslation(OpenMaya.MSpace.kWorld)
		mPoint_firstJ = OpenMaya.MPoint(mVector_pos)

		# Last value
		mFnTransform_joint = OpenMaya.MFnTransform(mDagPathArray_joints[mDagPathArray_joints.length() - 1])
		mVector_pos = mFnTransform_joint.getTranslation(OpenMaya.MSpace.kWorld)
		mPoint_lastJ = OpenMaya.MPoint(mVector_pos)

		# Averaged middle value
		mFnTransform_joint = OpenMaya.MFnTransform(mDagPathArray_joints[(mDagPathArray_joints.length()/2) - 1])
		mVector_pos = mFnTransform_joint.getTranslation(OpenMaya.MSpace.kWorld)
		mPoint_middleJ = OpenMaya.MPoint(mVector_pos)
		mPoint_middleJ.x = (mPoint_firstJ.x + mPoint_lastJ.x) / 2.0
		mPoint_middleJ.z = (mPoint_firstJ.z + mPoint_lastJ.z) / 2.0

		mPointArray_curvePoints.append(mPoint_firstJ)
		mPointArray_curvePoints.append(mPoint_middleJ)
		mPointArray_curvePoints.append(mPoint_lastJ)

	else:
		for i in range(mDagPathArray_joints.length()):
			mFnTransform_joint = OpenMaya.MFnTransform(mDagPathArray_joints[i])
			mVector_pos = mFnTransform_joint.getTranslation(OpenMaya.MSpace.kWorld)
			mPointArray_curvePoints.append(OpenMaya.MPoint(mVector_pos))

	# create curve and set parent
	mDagPath_ctrlCurve1, mObj_ctrlCurve1 = ml.CreateCurve(mPointArray_curvePoints, mobj_parent = False, deg = 3, swapPoints = False)
	mFnDependNode_curve = OpenMaya.MFnDependencyNode(mDagPath_ctrlCurve1.node()) 
	mFnNurbsCurve = OpenMaya.MFnNurbsCurve(mDagPath_ctrlCurve1)
	mDagPath_ctrlCurve1.pop()

	mFnDagNode_ctrlCurveGrp = OpenMaya.MFnDagNode(mDagPath_ctrlCurveGrp)
	mFnDagNode_locatorGrp = OpenMaya.MFnDagNode(mDagPath_locatorGrp)
	mFnDagNode_locatorGrp.addChild(mDagPath_ctrlCurve1.node())
	
	for i in range(mPointArray_curvePoints.length()):
		mPointArray_curvePoints[i].y += 0.1
	mDagPath_ctrlCurve2, mObj_ctrlCurve2 = ml.CreateCurve(mPointArray_curvePoints, mobj_parent = False, deg = 3, swapPoints = False)
	mDagPath_ctrlCurve2.pop()
	mFnDagNode_locatorGrp.addChild(mDagPath_ctrlCurve2.node())

	loftNames = cmds.loft(mDagPath_ctrlCurve1.fullPathName(), mDagPath_ctrlCurve2.fullPathName(), ch=1, u=1,c=0,ar=1,d=1,ss=1,rn=0,po=0,rsn=True)
	mFnDagNode_loft, mDagPath_loft = ml.FindInScene(loftNames[0])
	mDagPath_loft.extendToShape()
	mFnDependNode_loft = OpenMaya.MFnDependencyNode(mDagPath_loft.node()) 
	mFnDagNode_locatorGrp.addChild(mDagPath_loft.node())

	location = 0
	for i in range(mDagPathArray_joints.length()):  
		# Step 2 : Create pointOnCurveInfo node 
		mDagPath_scroller, mObj_scroller = None, None
		mDagPath_scroller, mObj_scroller = ml.CreateNode("curve_scroller", type = 1313887049)
		mFnDependNode_scroller = OpenMaya.MFnDependencyNode(mObj_scroller)
		mPlug = mFnDependNode_scroller.findPlug("turnOnPercentage")
		mPlug.setDouble(1)

		mPlug = None

		mPlug = mFnDependNode_scroller.findPlug("parameterV")		
		mPlug.setDouble(0.5)
		mPlug = mFnDependNode_scroller.findPlug("parameterU") 
		mPlug.setDouble(location)
	   
		location += 1.0/ (mDagPathArray_joints.length() - 1)

		# Step 3: Connect attribute curveShape.worldSpace[0] -> onCurveScroller.inputCurve
		mDGModifier = OpenMaya.MDGModifier()
			   
		mPlug_curve_worldSpace  = None
		mPlug_scroller_inputCurve  = None

		mPlug_loft_worldSpace  = mFnDependNode_loft.findPlug("worldSpace")
		mPlug_scroller_inputCurve  = mFnDependNode_scroller.findPlug("inputSurface")
		mDGModifier.connect( mPlug_loft_worldSpace.elementByLogicalIndex(0) ,  mPlug_scroller_inputCurve)
		mDGModifier.doIt()


		# Step 4 : Create a locator to drive skinned-joints
		mDagPath_locator, mObj_locator = ml.CreateNode(name = "jointConst_locator", type = None)
		# mPlug = OpenMaya.MFnDagNode(mDagPath_locator).findPlug("inheritsTransform")
		# mPlug.setDouble(0)
		mFnDagNode_locatorGrp.addChild(mObj_locator)

		# 
		#	 ________	   ________					___________						___________
		#	 |  point |	 |		|				  |		   |					  |		   |
		#	 |   on   |---->|  4x4   |-------->  -------| decompose |--------->  --------- |  Locator  |
		#	 | surface|	 | matrix | output	input  |  matrix   | rotation   rotation  |		   |
		#	 |________|	 |________|		   matrix |___________|					  |___________|

		# 
		# Decompose matrix
		mDagPath_rotFromTBN, mObj_rotFromTBN = ml.CreateNode(name = "rotation_from_tbn", type = 1476395776, mObj_parent = None)
		mFnDependNode_rotFromTBN = OpenMaya.MFnDependencyNode(mObj_rotFromTBN)

		mPlug_scroll_TUx = mFnDependNode_scroller.findPlug("normalizedTangentUX")
		mPlug_scroll_TUy = mFnDependNode_scroller.findPlug("normalizedTangentUY")
		mPlug_scroll_TUz = mFnDependNode_scroller.findPlug("normalizedTangentUZ")

		mPlug_scroll_TVx = mFnDependNode_scroller.findPlug("normalizedTangentVX")
		mPlug_scroll_TVy = mFnDependNode_scroller.findPlug("normalizedTangentVY")
		mPlug_scroll_TVz = mFnDependNode_scroller.findPlug("normalizedTangentVZ")

		mPlug_scroll_Nx = mFnDependNode_scroller.findPlug("normalizedNormalX")
		mPlug_scroll_Ny = mFnDependNode_scroller.findPlug("normalizedNormalY")
		mPlug_scroll_Nz = mFnDependNode_scroller.findPlug("normalizedNormalZ")

		# 4x4 matrix
		mDagPath_tbnMatrix, mObj_tbnMatrix = ml.CreateNode(name = "tbn_matrix", type = 1178748493, mObj_parent = None)
		mFnDependNode_tbnMatrix = OpenMaya.MFnDependencyNode(mObj_tbnMatrix)
		
		mPlug_tbn_in00 = mFnDependNode_tbnMatrix.findPlug("in00")
		mPlug_tbn_in01 = mFnDependNode_tbnMatrix.findPlug("in01")
		mPlug_tbn_in02 = mFnDependNode_tbnMatrix.findPlug("in02")

		mPlug_tbn_in10 = mFnDependNode_tbnMatrix.findPlug("in10")
		mPlug_tbn_in11 = mFnDependNode_tbnMatrix.findPlug("in11")
		mPlug_tbn_in12 = mFnDependNode_tbnMatrix.findPlug("in12")

		mPlug_tbn_in20 = mFnDependNode_tbnMatrix.findPlug("in20")
		mPlug_tbn_in21 = mFnDependNode_tbnMatrix.findPlug("in21")
		mPlug_tbn_in22 = mFnDependNode_tbnMatrix.findPlug("in22")

		mDGModifier.connect( mPlug_scroll_TUx ,  mPlug_tbn_in00)
		mDGModifier.connect( mPlug_scroll_TUy ,  mPlug_tbn_in01)
		mDGModifier.connect( mPlug_scroll_TUz ,  mPlug_tbn_in02)

		mDGModifier.connect( mPlug_scroll_TVx ,  mPlug_tbn_in10)
		mDGModifier.connect( mPlug_scroll_TVy ,  mPlug_tbn_in11)
		mDGModifier.connect( mPlug_scroll_TVz ,  mPlug_tbn_in12)

		mDGModifier.connect( mPlug_scroll_Nx ,  mPlug_tbn_in20)
		mDGModifier.connect( mPlug_scroll_Ny ,  mPlug_tbn_in21)
		mDGModifier.connect( mPlug_scroll_Nz ,  mPlug_tbn_in22)

		mPlug_output = mFnDependNode_tbnMatrix.findPlug("output")
		mPlug_input = mFnDependNode_rotFromTBN.findPlug("inputMatrix")			
		mDGModifier.connect( mPlug_output ,  mPlug_input)

		mPlug_outRot = mFnDependNode_rotFromTBN.findPlug("outputRotate")  
		mPlug_loc_rot = OpenMaya.MFnDagNode(mDagPath_locator).findPlug("rotate")
		mDGModifier.connect( mPlug_outRot ,  mPlug_loc_rot)

		mDGModifier.doIt()

		# Step 5: Connect attribute onCurveScroller.position -> locator.translation
		mPlug_scroller_position = None
		mFnDependNode_scroller = OpenMaya.MFnDependencyNode(mObj_scroller)
		mFnDagNode_locator = OpenMaya.MFnDagNode(mDagPath_locator)

		mPlug_locator_translation1  = mFnDagNode_locator.findPlug("translate")
		mPlug_scroller_position  = mFnDependNode_scroller.findPlug("position")
		mDGModifier.connect( mPlug_scroller_position , mPlug_locator_translation1)
		mDGModifier.doIt()
		
		# Step 6: Add Point and Orient Control curves to drive joints

		# create a group node 
		# 
		# old structure			   new structure
		#   JointParent				  JointParent
		#	|						   |
		#	|--- Joint				  |--- New_GroupNode
		#									 |
		#									 |--- Joint
		# 

		# mFnDagNode = OpenMaya.MFnDagNode(mDagPathArray_joints[i].node())
		# mObj_jointParent = mFnDagNode.parent(0)
		# mDagPath_jointParent, mObj_jointParent = ml.CreateNode(name = mDagPathArray_joints[i].partialPathName() + "_Rbn", type = "kTransform", mObj_parent = mObj_jointParent)
		# mFnDagNode = OpenMaya.MFnDagNode(mObj_jointParent)
		# mFnDagNode.addChild(mDagPathArray_joints[i].node())



		OpenMaya.MGlobal.clearSelectionList ()
		OpenMaya.MGlobal.selectByName(mDagPath_locator.fullPathName())
		cmds.makeIdentity(apply = True,t = False,r = True, s = False, n = False, pn = True)
		OpenMaya.MGlobal.selectByName(mDagPathArray_joints[i].fullPathName())
		cmds.pointConstraint(mo = True)	

		OpenMaya.MGlobal.clearSelectionList ()
		OpenMaya.MGlobal.selectByName(mDagPath_locator.fullPathName())
		OpenMaya.MGlobal.selectByName(mDagPathArray_joints[i].fullPathName())
		cmds.orientConstraint(mo = True)



	# Step 7 : Create control joints and bind them with control points of the loft
	mPointArray_curveCV = OpenMaya.MPointArray()
	mFnNurbsSurface = OpenMaya.MFnNurbsSurface(mDagPath_loft)
	mFnNurbsSurface.getCVs(mPointArray_curveCV, OpenMaya.MSpace.kWorld)

	mDagPathArray_ctrlJoints = OpenMaya.MDagPathArray()

	mDagPath_ribbonJointGrp, mObj_ribbonJointGrp = ml.CreateNode(name = "ctrlJoint_" + grpName, type = 'kTransform', mObj_parent =  mDagPath_ctrlCurveGrp.node())
	mFnDagNode_ribbonJointGrp = OpenMaya.MFnDagNode(mDagPath_ribbonJointGrp)
	mPlug = mFnDagNode_ribbonJointGrp.findPlug("visibility")
	mPlug.setDouble(0)
	for i in range(0, mPointArray_curveCV.length(), 2):

		

		mDagPath_ctrlJoint, mObj_ctrlJoint = ml.CreateNode(name = "ctrlJoint_" + grpName + "_" + str(i), type = 'kJoint', mObj_parent =  mDagPath_ribbonJointGrp.node())
		#mFnDagNode_ctrlCurveGrp.addChild(mDagPath_ctrlJoint.node())

		mDagNode_ctrlCurve, mDagPath_ctrlCurve = meshl.DiamondCurve(0.1)
		OpenMaya.MGlobal.clearSelectionList ()
		OpenMaya.MGlobal.selectByName(mDagPath_ctrlCurve.fullPathName())

		mFnDagNode_ctrlCurve = OpenMaya.MFnDagNode(mDagPath_ctrlCurve)
		mFnDagNode_ctrlCurve.setName("ctrlRibbon_" + grpName + "_" + str(i))
		mFnDagNode_ctrlCurveGrp.addChild(mDagNode_ctrlCurve.object())

		cmds.makeIdentity(apply = True,t = False,r = True, s = False, n = False, pn = True)

		mDagPathArray_ctrlJoints.append(mDagPath_ctrlJoint)
		mFnTransform = OpenMaya.MFnTransform(mDagPath_ctrlJoint)
		mFnTransform.setTranslation(OpenMaya.MVector(mPointArray_curveCV[i]), OpenMaya.MSpace.kWorld)

		curvePos = mPointArray_curveCV[i]
		curvePos.z += 1.0
		mFnTransform = OpenMaya.MFnTransform(mDagPath_ctrlCurve)
		mFnTransform.setTranslation(OpenMaya.MVector(curvePos), OpenMaya.MSpace.kWorld)


		OpenMaya.MGlobal.clearSelectionList ()
		OpenMaya.MGlobal.selectByName(mDagPath_ctrlCurve.fullPathName())
		cmds.makeIdentity(apply = True,t = False,r = True, s = False, n = False, pn = True)
		OpenMaya.MGlobal.selectByName(mDagPath_ctrlJoint.fullPathName())
		cmds.pointConstraint(mo = True)	

		OpenMaya.MGlobal.clearSelectionList ()
		OpenMaya.MGlobal.selectByName(mDagPath_ctrlCurve.fullPathName())
		OpenMaya.MGlobal.selectByName(mDagPath_ctrlJoint.fullPathName())
		cmds.orientConstraint(mo = True)

	jointList = []
	for i in range(mDagPathArray_ctrlJoints.length()):
		jointList.append( str(mDagPathArray_ctrlJoints[i].fullPathName().strip("|")))

	cmds.skinCluster(jointList, mDagPath_loft.fullPathName(), tsb=True, mi = 1)
	
	return

	# optional step - move locator_grp slightly forward
	cmds.xform(mDagPath_locatorGrp.fullPathName(), cp = True)
	if not curveZOffset == None and curveZOffset > 0:
		mFnTransform_lctrGrp = OpenMaya.MFnTransform(mDagPath_locatorGrp)
		mVector_lctrPos = mFnTransform_lctrGrp.getTranslation(OpenMaya.MSpace.kWorld)  
		mVector_lctrPos.z += curveZOffset
		mFnTransform_lctrGrp.setTranslation(mVector_lctrPos, OpenMaya.MSpace.kWorld)

def CreateNodes(vertexInfoArray, jointName, nodeType = 'kJoint', mFnDagNode_parent = None, labelOffset = None, createExtraJoints = False ):
	'''
		vertexInfoArray = array of positions where Joints will be placed after creation
		
		jointName = name of the newly created joints

		joints = If joints is true then "joints" will be created otherwise "locators" will be created
		
		mFnDagNode_parent (optional)  = Can be an list of mFnDagNode or a single mFnDagNode. If it is an arrray then each newly created joint will be a child of one object from the array, sequentially.
	
		labelOffset (optional) = is a number to offset naming and labeling of joints, locators and curves. When symmetrical vertices are selected we ignore the vertex that 
								 fall in the center so the naming of left side and right side does not match. This offset makes sure that naming is accurate for left and right
								side. It is usually len(symmetrical_verts)  - len(center_vertices)
	
	'''
	mPointArray_vertPos = vertexInfoArray["vertWPositions"]
	sideArray = vertexInfoArray["vertSides"]
	mObj_verts =  vertexInfoArray["vertMObjects"]

	parentArray = False
	if "list" in str(type(mFnDagNode_parent)):
		parentArray = True	

	# Step 1 : Create Joints, Locator and Control at selected vertex positions
	mDagPathArray_joints = OpenMaya.MDagPathArray()
	mDagPathArray_grpsExtra = OpenMaya.MDagPathArray()

	for i in range(0, mPointArray_vertPos.length()):
		mDagPath_joint = OpenMaya.MDagPath()
		mObj_joint = OpenMaya.MObject()

		mDagPath_grpExtra = OpenMaya.MDagPath()
		mObj_grpExtra = OpenMaya.MObject()

		mPoint_vertPos = mPointArray_vertPos[i]
		side = sideArray[i]
		fullJointName = side + "_" + jointName + "_" 
		extraFullJointName = fullJointName + "extra_" 
		num = i
		if not labelOffset == None:
			num += labelOffset
		num = str(num)

		if createExtraJoints:
			mFnDag_parent = None
			if(mFnDagNode_parent != None):
					if parentArray:
						mFnDag_parent = mFnDagNode_parent[i].object()
					else:
						mFnDag_parent = mFnDagNode_parent.object()
			else:
				mFnDag_parent = None

			mDagPath_grpExtra, mObj_grpExtra = ml.CreateNode( extraFullJointName + num, "kTransform", mFnDag_parent)			
			#ml.SetJointLabel(side, jointName + "_extra_" + num, mObj_grpExtra)
			ml.SetTranslation(mObj_grpExtra, mPoint_vertPos.x, mPoint_vertPos.y, mPoint_vertPos.z, OpenMaya.MSpace.kWorld)
			mDagPathArray_grpsExtra.append(mDagPath_grpExtra)

		mObj_parent = None
		if createExtraJoints:
			mObj_parent = mObj_grpExtra
		elif(mFnDagNode_parent != None):
			if parentArray:
				mObj_parent = mFnDagNode_parent[i].object()
			else:
				mObj_parent = mFnDagNode_parent.object()
		else:
			mObj_parent = None
		mDagPath_joint, mObj_joint = ml.CreateNode( fullJointName + num, nodeType, mObj_parent)
		
		if nodeType == 'kJoint':
			ml.SetJointLabel(side, jointName + "_" + num, mObj_joint)
		ml.SetTranslation(mDagPath_joint, mPoint_vertPos.x, mPoint_vertPos.y, mPoint_vertPos.z, OpenMaya.MSpace.kWorld)
		mDagPathArray_joints.append(mDagPath_joint)
	return mDagPathArray_joints, mDagPathArray_grpsExtra

def CreateControlsForJoints(mDagPathArray_joints, mDagNode_parentGrp, curveRadius = None, ctrl_zPos = None):
		mFnTrans_joint = OpenMaya.MFnTransform()
		mVector_posJoint = OpenMaya.MVector()
		mVector_posJointNext = OpenMaya.MVector()
		mDagPathArray_ctrls = OpenMaya.MDagPathArray()
		for i in range(0, mDagPathArray_joints.length()):
			nxt = i + 1
			if not i == 0 and i == (mDagPathArray_joints.length() - 1):
				nxt = i - 1
			mFnTrans_joint.setObject(mDagPathArray_joints[i])
			mVector_posJoint = mFnTrans_joint.getTranslation(OpenMaya.MSpace.kWorld)

			mFnTrans_joint.setObject(mDagPathArray_joints[nxt])
			mVector_posJointNext = mFnTrans_joint.getTranslation(OpenMaya.MSpace.kWorld)
			
			radius = 0
			if curveRadius == None:
				radius = min(max(0.02, abs(mVector_posJoint.y - mVector_posJointNext.y)/2), 0.06)
			else:
				radius = curveRadius

			if ctrl_zPos == None:
				ctrl_zPos = [0,0,1]
			mPoint_ctrlCurvePos = OpenMaya.MPoint(mVector_posJoint.x,
												mVector_posJoint.y,
												mVector_posJoint.z)

			# Create Control curve
			jointName = OpenMaya.MFnDagNode(mDagPathArray_joints[i]).name()
			curveName = None

			if ("_" in jointName):
				jointNamePartition = jointName.rsplit("_", 1)
				curveName = jointNamePartition[0] + "_"  + "Crv" + "_" +  jointNamePartition[1]
			else:
				curveName = jointName + "_Crv"
			mFnDagNode_ctrl, mDagPath_ctrl = meshl.CreateCtrlCurve(name = curveName, 
																radius = radius, 
																position = mPoint_ctrlCurvePos,
																zOffset = ctrl_zPos)
			mDagPath_parentGrp = OpenMaya.MDagPath()
			mDagNode_parentGrp.getPath(mDagPath_parentGrp)
			#ml.SetParent(mFnDagNode_ctrl.object(), mDagPath_parentGrp.node())
			cmds.parent(mFnDagNode_ctrl.fullPathName(), mDagPath_parentGrp.fullPathName())
			mDagPathArray_ctrls.append(mDagPath_ctrl)
		return mDagPathArray_ctrls

def AddJointCurveConstraint(mDagPathArray_joints, mDagPathArray_curves, parentName = None, pointC = False, orientC = False, aimC = False, mDagPath_worldUpObj = None):
	for i in range(0, mDagPathArray_joints.length()):
		mDagPath_ctrl  = OpenMaya.MDagPath(mDagPathArray_curves[i])
		mDagPath_joint = OpenMaya.MDagPath(mDagPathArray_joints[i])
		OpenMaya.MGlobal.clearSelectionList ()
		OpenMaya.MGlobal.selectByName(mDagPath_ctrl.fullPathName())
		OpenMaya.MGlobal.selectByName(mDagPath_joint.fullPathName())

		if pointC:
			constraint = cmds.pointConstraint(mo = True)
			if parentName:
				cmds.parent(constraint, parentName)
		if orientC:
			constraint = cmds.orientConstraint(mo = True)
			if parentName:
				cmds.parent(constraint, parentName)
		if aimC:
			# It is important to set "worldUpType" and "worldUpObject" otherwise 
			# aim vector will cause problems when rig is rotated by more 
			# than 180 degrees, specially on z-axis
			constraint = cmds.aimConstraint(mo = True, worldUpType="objectrotation", worldUpObject= mDagPath_worldUpObj.fullPathName() , aimVector=(1,0,0), upVector=(0,1,0))
			if parentName:
				cmds.parent(constraint, parentName)

def AddJointInfluence(mDagPath_mesh, mDagPathArray_joints, multipleBindPose = False):
	isSkinClusterAttached = False
	for i in range(mDagPathArray_joints.length()):
		print (mDagPathArray_joints[i].fullPathName())
	meshName = mDagPath_mesh.fullPathName()
	OpenMaya.MGlobal.clearSelectionList()
	OpenMaya.MGlobal.selectByName(meshName)

	try:
		influence = cmds.skinCluster(q = True, influence = True)
		isSkinClusterAttached = True
	except:
		pass

	# OpenMaya.MGlobal.clearSelectionList()
	# OpenMaya.MGlobal.selectByName(meshName)
	if isSkinClusterAttached:
		for i in range(mDagPathArray_joints.length()):
			OpenMaya.MGlobal.clearSelectionList()
			OpenMaya.MGlobal.selectByName(meshName)
			jointName = mDagPathArray_joints[i].fullPathName()
			print ("Bind Joint :" + jointName)
			try:
				cmds.skinCluster(edit=True, lw= True, wt = 0, ai = jointName)
			except:
				print (sys.exc_info())
	else:
		for i in range(mDagPathArray_joints.length()):
			jointName = mDagPathArray_joints[i].fullPathName()
			OpenMaya.MGlobal.selectByName(jointName)
		
		if multipleBindPose:
			# using mel as cmds does not provide any option to enable multiplebindPose
			mel.eval("newSkinCluster \"-toSelectedBones -bindMethod 1 -normalizeWeights 1 -weightDistribution 0 -mi 3 -omi true -dr 4 -rui true,multipleBindPose,1\";")
		else:
			cmds.skinCluster(bindMethod=1,normalizeWeights=1,weightDistribution=0,mi=3,omi=True,dr=4,rui=True, toSelectedBones=True)

def CreateJointsCurvesAndConstraints(vertexInfoArray, jointName, mDagPath_ctrlCurveGrp, mDagPath_locatorGrp, mFnDagNode_constraintObj = None, mFnDagNode_parent = None, 
									 ribbonSetup = False, curveRadius = None, labelOffset = None, ctrl_zPos = None):
	'''
		mPointArray_vertPos = array information of the vertices coming from GetSelectedVertexInfo() for which user wants to create controls 
							mDagPath = dagPath of the mesh whose vertices are selected
							vertIndex = array of indices of vertices selected
							mPointArray_vertWPos = array of mPoints for worldspace positions of the vertices.
							mObjectArray_vert = array of MObject() of vertices
							side = array of string of the side where vertex belongs in the mesh (Right, Left, Center)
		
		jointName = name of the newly created joints
		
		mFnDagNode_contraintObj (optional) = if user wants to constraint the movement of the joints around a geometry eg in the case of eyeball

		mFnDagNode_parent (optional)  = if newly created jointed should be the children of another joint

		curveRadius (optional) = if radius of ciircular curve controls should be constant otherwise it will be calculated bases on the distance of the joints
	
		labelOffset (optional) = is a number to offset naming and labeling of joints, locators and curves. When symmetrical vertices are selected we ignore the vertex that 
								 fall in the center so the naming of left side and right side does not match. This offset makes sure that naming is accurate for left and right
								side. It is usually len(symmetrical_verts)  - len(center_vertices)
	
	'''
	mDagPath_mesh = vertexInfoArray["dagPath"]
	mPointArray_vertPos = vertexInfoArray["vertWPositions"]
	sideArray = vertexInfoArray["vertSides"]
	mVectorArray_vertNormals = vertexInfoArray["vertNormals"]
	mObj_verts =  vertexInfoArray["vertMObjects"]
	mVector_vertNormals = vertexInfoArray["vertNormals"]

	# Step 1 : Create Joints, Locator and Control at selected vertex positions
	mDagPathArray_joints = OpenMaya.MDagPathArray()
	mDagPathArray_jointParents = OpenMaya.MDagPathArray()
	mDagPathArray_locators = OpenMaya.MDagPathArray()
	mDagPathArray_ctrls = OpenMaya.MDagPathArray()

	for i in range(0, mPointArray_vertPos.length()):
		mDagPath_joint = OpenMaya.MDagPath()
		mObj_joint = OpenMaya.MObject()

		mDagPath_jointParent = OpenMaya.MDagPath()
		mObj_jointParent = OpenMaya.MObject()

		mDagPath_locator = None
		mObj_locator = OpenMaya.MObject()
		mDagPath_ctrl = OpenMaya.MDagPath()
		mPoint_vertPos = mPointArray_vertPos[i]
		side = sideArray[i]
		fullJointName = side + "_" + jointName + "_" 
		locatorName = fullJointName + "loc_" 
		curveName = fullJointName + "ctrl_"
		num = i
		if not labelOffset == None:
			num += labelOffset
		num = str(num)
		# Step 1 a: Create joints and locators.
		if(mFnDagNode_parent != None):
			mDagPath_jointParent, mObj_jointParent = ml.CreateNode( fullJointName + "_grp_" + num, 'kTransform', mFnDagNode_parent.object())
			mDagPath_joint, mObj_joint = ml.CreateNode( fullJointName + num, 'kJoint', mDagPath_jointParent.node())
		else:
			mDagPath_jointParent, mObj_jointParent = ml.CreateNode( fullJointName + "_grp_" + num, 'kTransform')
			mDagPath_joint, mObj_joint = ml.CreateNode( fullJointName + num, 'kJoint', mDagPath_jointParent.node())

		ml.SetJointLabel(side, jointName + "_" + num, mObj_joint)
		ml.SetTranslation(mObj_jointParent, mPoint_vertPos.x, mPoint_vertPos.y, mPoint_vertPos.z, OpenMaya.MSpace.kWorld)
	
		mDagPathArray_jointParents.append(mDagPath_jointParent)
		mDagPathArray_joints.append(mDagPath_joint)

		if not mFnDagNode_constraintObj == None:
			mDagPath_locator = OpenMaya.MDagPath()
			mDagPath_locator, mObj_locator = ml.CreateNode( locatorName + num, 'kTransform',mDagPath_locatorGrp.node())
			mDagPathArray_locators.append(mDagPath_locator)	 
			ml.SetTranslation(mObj_locator, mPoint_vertPos.x, mPoint_vertPos.y, mPoint_vertPos.z, OpenMaya.MSpace.kWorld)


		# Step 1 b: Create Control Curve
		nxt = i + 1
		if not i == 0 and i == (mPointArray_vertPos.length() - 1):
			nxt = i - 1

		radius = 0
		if curveRadius == None:
			radius = min(max(0.02, abs(mPoint_vertPos.y - mPointArray_vertPos[nxt].y)/2), 0.06)
		else:
			radius = curveRadius

		if ctrl_zPos == None:
			ctrl_zPos = [0,0,1]
		mPoint_ctrlCurvePos = OpenMaya.MPoint(mPoint_vertPos.x,
											  mPoint_vertPos.y,
											  mPoint_vertPos.z)

		# Create Control curve
		mFnDagNode_ctrl, mDagPath_ctrl = meshl.CreateCtrlCurve(name = curveName + num, 
															radius = radius, 
															position = mPoint_ctrlCurvePos,
															zOffset = ctrl_zPos,
															meshDagPath = mDagPath_mesh, 
															vertMObj = mObj_verts[i],
															vertNormal = mVector_vertNormals[i])

		ml.SetParent(mFnDagNode_ctrl.object(), mDagPath_ctrlCurveGrp.node())
		mDagPathArray_ctrls.append(mDagPath_ctrl)

		# Step 1 c: Add influence of joints to the mesh
		OpenMaya.MGlobal.clearSelectionList()
		OpenMaya.MGlobal.selectByName(mDagPath_mesh.fullPathName())
		print(mDagPath_mesh.fullPathName())
		print(fullJointName + num)
		try:
		   cmds.skinCluster(edit=True, lw= True, wt = 0, ai = fullJointName + num)
		except:
		   cmds.skinCluster( fullJointName + num, mDagPath_mesh.fullPathName())

		if not mFnDagNode_constraintObj == None:
			# Step 2: Add Geometry Constraint on all the locators to attach to Mesh obj
			OpenMaya.MGlobal.clearSelectionList ()
			OpenMaya.MGlobal.selectByName(mFnDagNode_constraintObj.fullPathName())
			OpenMaya.MGlobal.selectByName(mDagPath_locator.fullPathName())
			cmds.geometryConstraint()

			# Step 3: Add Parent Constraint on all Joint and Locators
			OpenMaya.MGlobal.clearSelectionList ()
			OpenMaya.MGlobal.selectByName(mDagPath_locator.fullPathName())
			OpenMaya.MGlobal.selectByName(mDagPath_joint.fullPathName())
			cmds.parentConstraint(mo = True)

		# Step 4: Add Point and Orient Control curves to drive joints
		OpenMaya.MGlobal.clearSelectionList ()
		OpenMaya.MGlobal.selectByName(mDagPath_ctrl.fullPathName())
		try:
			OpenMaya.MGlobal.selectByName(mDagPath_locator.fullPathName())
		except:
			OpenMaya.MGlobal.selectByName(mDagPath_jointParent.fullPathName())
		cmds.pointConstraint(mo = True)
		if not ribbonSetup:
			cmds.orientConstraint(mo = True)
		# - parent constraint does not work for rotation
		# that is why we use point and orient constraints cmds.parentConstraint(mo = False)
	
	return  mDagPathArray_joints, mDagPathArray_jointParents, mDagPathArray_locators, mDagPathArray_ctrls

def CreateEyeLidRig(prefix = None, createSym = True):
	mDagNode_eyeMesh = None
	mDagPath_eyeMesh = None
	mDagNode_eyeMesh, mDagPath_eyeMesh = ml.FindInScene(rightEyeMesh)
	if not mDagNode_eyeMesh:
		print("Please select Right Eye mesh first")
		return
	mFnTrans_eyeMesh = OpenMaya.MFnTransform(mDagPath_eyeMesh)
	mVector_eyePos = mFnTrans_eyeMesh.getTranslation(OpenMaya.MSpace.kWorld)

	# if createSym is False
	mDagNode_eyeJoint = None
	mDagPath_eyeJoint = None

	mObj_eyeJoint = None

	mDagNode_rightEyeJoint, mDagPath_rightEyeJoint = ml.FindInScene(rightEyeJoint)
	mDagPathArray_joints = OpenMaya.MDagPathArray()
	if not mDagNode_rightEyeJoint:
		#mDagNode_eyeMesh, mDagPath_eyeMesh = ml.FindInScene(rightEyeMesh)
		mDagPath_eyeJoint, mObj_eyeJoint = ml.CreateNode(name = rightEyeJoint, type = 'kJoint', mObj_parent =  None)
		mDagNode_eyeJoint = OpenMaya.MFnDagNode(mDagPath_eyeJoint)
		mFnTrans_eyeJoint = OpenMaya.MFnTransform(mDagPath_eyeJoint)
		mFnTrans_eyeJoint.setTranslation(mVector_eyePos, OpenMaya.MSpace.kWorld)
		try:
			cmds.makeIdentity(apply = True,t = False,r = True, s = False, n = False, pn = True)
		except:
			pass
		mDagPathArray_joints.append(mDagPath_eyeJoint)
		
	# if eyeMeshMDagNode == None:
	#	 mDagPath_eyeJoint, mObj_eyeJoint = ml.CreateNode(name = rightEyeMesh, type = 'kJoint', mObj_parent =  None)
	#	 mFnTrans_eyeMesh = OpenMaya.MFnTransform(eyeMeshMDagPath)
	#	 mFnTrans_eyeMesh.setTranslation(mVector_eyePos, OpenMaya.MSpace.kWorld)

	print ("Generate Eye Controls")
	jointName = "eye"
	if not prefix == None:
		jointName = prefix + jointName
	mDagPath_ctrlCurveGrp, mDagPath_locatorGrp = CreateCtrlGrp(ctrlGrpName + jointName, loctrGrpName + jointName)
	mDagNode_ctrlGrp = OpenMaya.MFnDagNode(mDagPath_ctrlCurveGrp)
	mDagNode_locatorGrp = OpenMaya.MFnDagNode(mDagPath_locatorGrp)
	cmds.setAttr(mDagPath_locatorGrp.fullPathName() + ".inheritsTransform", 0)

	# RightEye Setup
	meshVertIndexAndPos =  meshl.GetSelectedVertexInfo()
	meshVertIndexAndPos[0] = meshl.SortInfoBasedOnPosition(meshVertIndexAndPos[0], axis = 'x')
	CreateOneSideEyeRig(meshVertIndexAndPos[0], mDagNode_ctrlGrp, mDagNode_locatorGrp, jointName, mDagNode_eyeJoint, mDagPath_eyeJoint , rightEyeMesh)
	AddJointInfluence(meshVertIndexAndPos[0]['dagPath'], mDagPathArray_joints)

	if (createSym):
		mDagNode_eyeMesh = None
		mDagPath_eyeMesh = None
		mDagNode_eyeMesh, mDagPath_eyeMesh = ml.FindInScene(leftEyeMesh)
		if not mDagNode_eyeMesh:
			print("Please select Right Eye mesh first")
			return
		mFnTrans_eyeMesh = OpenMaya.MFnTransform(mDagPath_eyeMesh)
		mVector_eyePos = mFnTrans_eyeMesh.getTranslation(OpenMaya.MSpace.kWorld)


		# Find Symmetrical vertices and Select them
		mDagPath_mesh = meshVertIndexAndPos[0]["dagPath"]
		vertIndices = meshVertIndexAndPos[0]["vertIndices"]
		symVertIndices = meshl.FindSymmetricVertices(mDagPath_mesh, vertIndices, axis = 'x')[0]
		

		# Left Eye Setup
		mDagNode_leftEyeJoint, mDagPath_leftEyeJoint = ml.FindInScene(leftEyeJoint)
		if not mDagNode_leftEyeJoint:
			mDagNode_eyeMesh, mDagPath_eyeMesh = ml.FindInScene(leftEyeMesh)
			mDagPath_eyeJoint, mObj_eyeJoint = ml.CreateNode(name = leftEyeJoint, type = 'kJoint', mObj_parent =  None)
			mDagNode_eyeJoint = OpenMaya.MFnDagNode(mDagPath_eyeJoint) 
			mFnTrans_eyeJoint = OpenMaya.MFnTransform(mDagPath_eyeJoint)
			mFnTrans_eyeJoint.setTranslation(mVector_eyePos, OpenMaya.MSpace.kWorld)
			try:
				cmds.makeIdentity(apply = True,t = False,r = True, s = False, n = False, pn = True)
			except:
				pass
			mDagPathArray_joints = OpenMaya.MDagPathArray()
			mDagPathArray_joints.append(mDagPath_eyeJoint)
			AddJointInfluence(mDagPath_eyeMesh, mDagPathArray_joints)
		
		meshl.SelectVerts(mDagPath_mesh, symVertIndices, select = True)
		meshVertIndexAndPos =  meshl.GetSelectedVertexInfo()
		meshVertIndexAndPos[0] = meshl.SortInfoBasedOnPosition(meshVertIndexAndPos[0], axis = 'x')
		CreateOneSideEyeRig(meshVertIndexAndPos[0], mDagNode_ctrlGrp, mDagNode_locatorGrp, jointName, mDagNode_eyeJoint, mDagPath_eyeJoint, leftEyeMesh, len(vertIndices) - len(symVertIndices))
		AddJointInfluence(meshVertIndexAndPos[0]['dagPath'], mDagPathArray_joints)

def CreateOneSideEyeRig(meshVertIndexAndPos, mDagNode_ctrlGrp, mDagNode_locatorGrp, jointName, mDagNode_parentJoint, mDagPath_parentJoint, eyeMesh, labelOffset = None):
	eyeMeshMDagNode, eyeMeshMDagPath = ml.FindInScene(eyeMesh)
	#mDagNode_parentJoint, mDagPath_parentJoint = ml.FindInScene(eyeJoint, "kJoint")
	if not mDagNode_parentJoint:
		mDagPath_parentJoint, mObj_parentJoint = ml.CreateNode(name = eyeMeshMDagNode.name() + "_jnt", type = 'kJoint', mObj_parent = eyeMeshMDagNode.parent(0))
		mDagNode_parentJoint = OpenMaya.MFnDagNode(mDagPath_parentJoint)

	# z position of last vertex of seletected vertices
	#ctrl_zPos = [0,0,meshVertIndexAndPos["vertWPositions"][0].z]
	ctrl_zPos = [0,0,0.5]
	
	# Step 1: Create one joint for each selected vertex, right on top of the eye joint so that it can rotate on to a surface of a eye-mesh/sphere
	mDagNodeList_eyeRotJoints = []
	mDagPathArray_eyeRotJoints = OpenMaya.MDagPathArray()
	mFnTrans_eyeMesh = OpenMaya.MFnTransform(mDagPath_parentJoint)		
	mVector_eyePos = mFnTrans_eyeMesh.getTranslation(OpenMaya.MSpace.kWorld)

	for i in range(meshVertIndexAndPos["vertWPositions"].length()):
		mDagPath_grpRot = None
		mObj_grpRot = None
		mDagPath_grpRot, mObj_grpRot = ml.CreateNode(name = mDagNode_parentJoint.name() + str(i), type = 'kTransform', mObj_parent = mDagNode_parentJoint.object())

		ml.SetTranslation(mObj_grpRot, mVector_eyePos.x, mVector_eyePos.y, mVector_eyePos.z, OpenMaya.MSpace.kWorld)
		mDagPathArray_eyeRotJoints.append(mDagPath_grpRot)

		mFnDagNode_jointRot = OpenMaya.MFnDagNode(mObj_grpRot)
		mDagNodeList_eyeRotJoints.append(mFnDagNode_jointRot)

	# Step 2: Create joints at selected vertices 
	mDagPathArray_joints, mDagPathArray_grpsExtra = CreateNodes(meshVertIndexAndPos, jointName, nodeType = 'kJoint', mFnDagNode_parent = mDagNodeList_eyeRotJoints, labelOffset = labelOffset, createExtraJoints = True)
	
	# Step 3: Create locators at selected vertices
	mDagPathArray_locs, mDagPathArray_locsExtra = CreateNodes(meshVertIndexAndPos, jointName, nodeType = 'kTransform', mFnDagNode_parent = mDagNode_locatorGrp, labelOffset = labelOffset, createExtraJoints = False)

	# Step 4: Add aim contraint so that joints are driven by locators
	AddJointCurveConstraint(mDagPathArray_eyeRotJoints, mDagPathArray_locs, aimC = True, mDagPath_worldUpObj = mDagPath_parentJoint)

	# Step 5: Add influence of joints on face mesh
	mDagPath_skinnedMesh = meshVertIndexAndPos["dagPath"]
	AddJointInfluence(mDagPath_skinnedMesh, mDagPathArray_joints)

	# step 6: Create curve and drive locators by the curve
	mDagPathCurve, mObjCurve = ml.CreateCurve(meshVertIndexAndPos["vertWPositions"], mobj_parent = mDagNode_ctrlGrp.dagPath().node(), deg = 1, swapPoints = False)
	ml.ConnectWithCurve(mDagPathArray_locs, mDagPathCurve)

	# step 7: Create control joints and its curves
	mDagPathArray_curves = CreateControlsForJoints(mDagPathArray_grpsExtra, mDagNode_ctrlGrp, curveRadius = None, ctrl_zPos = ctrl_zPos)
	mDagPathArray_Ctrljoints, null_value = CreateNodes(meshVertIndexAndPos, "_ctrl"+ jointName, nodeType = 'kJoint', mFnDagNode_parent = mDagNode_ctrlGrp, labelOffset = labelOffset, createExtraJoints = False)

	# step 8: Add influence of control joints on the curve so that curve can be modified using control joints
	AddJointInfluence(mDagPathCurve, mDagPathArray_Ctrljoints, multipleBindPose = True) 
	AddJointCurveConstraint(mDagPathArray_Ctrljoints, mDagPathArray_curves, parentName = mDagNode_ctrlGrp.fullPathName(), pointC= True)
	mDagPathCurve.pop()
	cmds.setAttr(mDagPathCurve.fullPathName() + ".inheritsTransform", 0)
	return 

def CreateSymmetricalRig(newJointName, parentJointName, isRibbon = False, findSymmtericalVerts = True, ctrl_zPos = None):
	mDagPath_ctrlCurveGrp, mDagPath_locatorGrp = CreateCtrlGrp(ctrlGrpName + newJointName, loctrGrpName + newJointName)
	parentJointMDagNode, parentJointMDagPath = ml.FindInScene(parentJointName, "kJoint")
	meshVertIndexAndPos =  meshl.GetSelectedVertexInfo()
	meshVertIndexAndPos[0] = meshl.SortInfoBasedOnPosition(meshVertIndexAndPos[0], axis = 'x')
	mDagPathArray_joints = OpenMaya.MDagPathArray()
	mDagPathArray_jointParents = OpenMaya.MDagPathArray()

	# z position of last vertex of seletected vertices
	if ctrl_zPos == None:
		ctrl_zPos = [0,0,meshVertIndexAndPos[0]["vertWPositions"][0].z]
	mDagPathArray_jointsR, mDagPathArray_jointParentsR, mDagPathArray_locatorsR, mDagPathArray_ctrlsR = CreateJointsCurvesAndConstraints(meshVertIndexAndPos[0], newJointName, mDagPath_ctrlCurveGrp, mDagPath_locatorGrp, None, parentJointMDagNode, isRibbon, curveRadius, None, ctrl_zPos)
	
	for i in range(mDagPathArray_jointsR.length()):
		mDagPathArray_joints.append(mDagPathArray_jointsR[i])
		mDagPathArray_jointParents.append(mDagPathArray_jointParentsR[i])


	# Find Symmetrical vertices and Select them
	mDagPath_mesh = meshVertIndexAndPos[0]["dagPath"]
	vertIndices = meshVertIndexAndPos[0]["vertIndices"]
	symVertIndicesIncludingCenter = meshl.FindSymmetricVertices(mDagPath_mesh, vertIndices, axis = 'x')[0]

	if findSymmtericalVerts:
		# removing center vertices from the list 
		symVertIndices = []
		for i in range(len(symVertIndicesIncludingCenter)):
			if not symVertIndicesIncludingCenter[i] in vertIndices:
				symVertIndices.append(symVertIndicesIncludingCenter[i])

		meshl.SelectVerts(mDagPath_mesh, symVertIndices, select = True)
		meshVertIndexAndPos =  meshl.GetSelectedVertexInfo()
		meshVertIndexAndPos[0] = meshl.SortInfoBasedOnPosition(meshVertIndexAndPos[0], axis = 'x')
		mDagPathArray_jointsL, mDagPathArray_jointParentsL, mDagPathArray_locatorsL, mDagPathArray_ctrlsL = CreateJointsCurvesAndConstraints(meshVertIndexAndPos[0], newJointName, mDagPath_ctrlCurveGrp, mDagPath_locatorGrp, None, parentJointMDagNode, isRibbon, curveRadius, len(vertIndices) - len(symVertIndices), ctrl_zPos)

		for i in range(mDagPathArray_jointsL.length()):
			mDagPathArray_joints.append(mDagPathArray_jointsL[i])
			mDagPathArray_jointParents.append(mDagPathArray_jointParentsL[i])

	mFnDagNode_locatorGrp = OpenMaya.MFnDagNode(mDagPath_locatorGrp)
	mPlug = mFnDagNode_locatorGrp.findPlug("visibility")
	mPlug.setDouble(0)

	mPlug = mFnDagNode_locatorGrp.findPlug("inheritsTransform")
	mPlug.setDouble(0)

	if isRibbon:
		CreateRibbonSetup(mDagPathArray_jointParents, newJointName, curveZOffset = 2.0, mDagPath_ctrlCurveGrp = mDagPath_ctrlCurveGrp, mDagPath_locatorGrp = mDagPath_locatorGrp)

def CreateRibbonFromSelected():
	activeSelectionList = OpenMaya.MSelectionList()
	OpenMaya.MGlobal.getActiveSelectionList(activeSelectionList)
	mDagPathArray_sel = OpenMaya.MDagPathArray()
	for i in range(activeSelectionList.length()):
		mDagPath = OpenMaya.MDagPath()
		mObj = OpenMaya.MObject()
		activeSelectionList.getDagPath(i, mDagPath, mObj)
		print (mDagPath.fullPathName())
		mDagPathArray_sel.append(mDagPath)
	
	grpName = mDagPathArray_sel[0].fullPathName()
	if '|' in mDagPathArray_sel[0].fullPathName():		
		grpName = mDagPathArray_sel[0].fullPathName().rsplit('|', 1)[1] 

	CreateRibbonSetup(mDagPathArray_sel, grpName, curveZOffset = 2.0)

def ConnectIKFKBlendWithSelectedJoint():
	activeSelectionList = OpenMaya.MSelectionList()
	OpenMaya.MGlobal.getActiveSelectionList(activeSelectionList)
	if (activeSelectionList.length < 9):
		print ("Please, select 3 IK, 3 FK and 3 Main-rig joints in respective order")

	mPlugArray_ikJnts_rot = OpenMaya.MPlugArray()
	mPlugArray_fkJnts_rot = OpenMaya.MPlugArray()
	mPlugArray_mainJnts_rot = OpenMaya.MPlugArray()

	mPlugArray_ikJnts_trans = OpenMaya.MPlugArray()
	mPlugArray_fkJnts_trans = OpenMaya.MPlugArray()
	mPlugArray_mainJnts_trans = OpenMaya.MPlugArray()


	# Step 1: Collect plugs of joints that we need to connect 
	# rotate of IK, FK and main joints
	# translate of IK, FK and main joints 
	# We will have to collect IKFKBlend nodes plugs while we 
	# connect them as they are dynamic (next one exists when previous one in connected)

	for i in range(activeSelectionList.length()):
		mDagPath = OpenMaya.MDagPath()
		mObj = OpenMaya.MObject()
		activeSelectionList.getDagPath(i, mDagPath, mObj)
		
		mFnDagNode_jnt = OpenMaya.MFnDagNode(mDagPath.node())
		mPlug_rot = mFnDagNode_jnt.findPlug("rotate")
		mPlug_trans = mFnDagNode_jnt.findPlug("translate")

		if mPlugArray_ikJnts_rot.length() < 3:
			# first find and fill Ik- joint chain rotate-plugs
			mPlugArray_ikJnts_rot.append(mPlug_rot)
			mPlugArray_ikJnts_trans.append(mPlug_trans)

		elif mPlugArray_fkJnts_rot.length() < 3:
			mPlugArray_fkJnts_rot.append(mPlug_rot)
			mPlugArray_fkJnts_trans.append(mPlug_trans)

		else:
			mPlugArray_mainJnts_rot.append(mPlug_rot)
			mPlugArray_mainJnts_trans.append(mPlug_trans)
	
	if not cmds.pluginInfo(ikFKBlendPLuginPath, query= True, loaded=True):
		cmds.loadPlugin(ikFKBlendPLuginPath)

	
	# Step 2: Create IKFKBlend node and collect its plugs
	
	mDagPath, mObj = ml.CreateNode("ikFKBlend",type=0x00136582)
	mFnDependNode_ikfkBlendNode = OpenMaya.MFnDependencyNode(mObj)
	mDGModifier = OpenMaya.MDGModifier()

	mPlug_ikFKBlend_outRot = mFnDependNode_ikfkBlendNode.findPlug("out_rot")
	mPlug_ikFKBlend_outTrans = mFnDependNode_ikfkBlendNode.findPlug("out_trans")
	mPlug_ikFKBlend_in_ik_rot = mFnDependNode_ikfkBlendNode.findPlug("in_ik_rot")
	mPlug_ikFKBlend_in_ik_trans = mFnDependNode_ikfkBlendNode.findPlug("in_ik_trans")
	mPlug_ikFKBlend_in_fk_rot = mFnDependNode_ikfkBlendNode.findPlug("in_fk_rot")
	mPlug_ikFKBlend_in_fk_trans = mFnDependNode_ikfkBlendNode.findPlug("in_fk_trans")


	# Step 3: Disconnect any existing connection to Rotate and Translate of main joints
	for i in range(mPlugArray_mainJnts_rot.length()):
		
		existingConnection = OpenMaya.MPlugArray()
		mPlugArray_mainJnts_rot[i].connectedTo(existingConnection,True, False)
		for j in range(existingConnection.length()):
			try:
				print ("Disconnect:", existingConnection[j].name(), mPlugArray_mainJnts_rot[i].name())
				mDGModifier.disconnect(existingConnection[j], mPlugArray_mainJnts_rot[i])
				mDGModifier.doIt()
			except:
				print ("Error: - Disconnect:", existingConnection[j].name(), mPlugArray_mainJnts_rot[i].name()) 

		mPlugArray_mainJnts_trans[i].connectedTo(existingConnection,True, False)
		for j in range(existingConnection.length()):
			try:
				print ("Disconnect:", existingConnection[j].name(), mPlugArray_mainJnts_trans[i].name())
				mDGModifier.disconnect(existingConnection[j], mPlugArray_mainJnts_trans[i])
				mDGModifier.doIt()
			except:
				print ("Error: - Disconnect:", existingConnection[j].name(), mPlugArray_mainJnts_trans[i].name()) 

	# Step 4: Connect IKFKBlend node and all joints
	for i in range(mPlugArray_mainJnts_rot.length()):
		print ("Count : " + str(i))
		# IKFKBlend.out_rot --> mainJnt.rotate
		mDGModifier.connect(mPlug_ikFKBlend_outRot.elementByLogicalIndex(i), mPlugArray_mainJnts_rot[i])
		mDGModifier.doIt()

		# IKFKBlend.out_trans --> mainJnt.translate
		mDGModifier.connect(mPlug_ikFKBlend_outTrans.elementByLogicalIndex(i), mPlugArray_mainJnts_trans[i])
		mDGModifier.doIt()

		# IKJnt.rotate --> IKFKBlend.in_ik_rot	
		mDGModifier.connect(mPlugArray_ikJnts_rot[i] , mPlug_ikFKBlend_in_ik_rot.elementByLogicalIndex(i))
		mDGModifier.doIt()
		
		# IKJnt.translate --> IKFKBlend.in_ik_trans	 
		mDGModifier.connect(mPlugArray_ikJnts_trans[i] , mPlug_ikFKBlend_in_ik_trans.elementByLogicalIndex(i))
		mDGModifier.doIt()

		# FKJnt.rotate --> IKFKBlend.in_fk_rot	 
		mDGModifier.connect(mPlugArray_fkJnts_rot[i] , mPlug_ikFKBlend_in_fk_rot.elementByLogicalIndex(i))
		mDGModifier.doIt()
		
		# FKJnt.translate --> IKFKBlend.in_fk_trans	 
		mDGModifier.connect(mPlugArray_fkJnts_trans[i] , mPlug_ikFKBlend_in_fk_trans.elementByLogicalIndex(i))
		mDGModifier.doIt()


		# # connect "ik" plugs to IkFkBlendNode 
		# mPlug = mFnDependNode_ikfkBlendNode.findPlug("ik_p" + str(i))
		# print mPlug.name()
		# mDGModifier.connect( mPlugArray_ikJoints[i] ,  mPlug)
		# mDGModifier.doIt()
		# # connect "fk" plugs to IkFkBlendNode 
		# mPlug = mFnDependNode_ikfkBlendNode.findPlug("fk_p" + str(i))
		# print mPlug.name()
		# mDGModifier.connect( mPlugArray_fkJoints[i] ,  mPlug)
		# mDGModifier.doIt()
		# # connect "main" plugs to IkFkBlendNode 
		# mPlug = mFnDependNode_ikfkBlendNode.findPlug("result_p" + str(i))
		# print mPlug.name()

		# # disconnect any existing connection to Rotate of main joints
		# existingConnection = OpenMaya.MPlugArray()
		# mPlugArray_mainJoints[i].connectedTo(existingConnection,True, False)
		# for j in range(existingConnection.length()):
		#	 try:
		#		 print "Disconnect:", existingConnection[j].name(), mPlugArray_mainJoints[i].name()
		#		 mDGModifier.disconnect(existingConnection[j], mPlugArray_mainJoints[i])
		#		 mDGModifier.doIt()
		#	 except:
		#		 print "Error: - Disconnect:", existingConnection[j].name(), mPlugArray_mainJoints[i].name() 

		# print "Connect", mPlug.name(), mPlugArray_mainJoints[i].name()
		# mDGModifier.connect(mPlug, mPlugArray_mainJoints[i])
		# mDGModifier.doIt()


def ConnectWithIKFKBlendNode(mDagPathArray_ikrot, mDagPathArray_iktrans, 
							 mDagPathArray_fkrot, mDagPathArray_fktrans,
							 mDagPathArray_outrot, mDagPathArray_outtrans):

	if mDagPathArray_outtrans == None:
		mDagPathArray_outtrans = mDagPathArray_outrot
	mPlugArray_ikJnts_rot = OpenMaya.MPlugArray()
	mPlugArray_fkJnts_rot = OpenMaya.MPlugArray()
	mPlugArray_mainJnts_rot = OpenMaya.MPlugArray()

	mPlugArray_ikJnts_trans = OpenMaya.MPlugArray()
	mPlugArray_fkJnts_trans = OpenMaya.MPlugArray()
	mPlugArray_mainJnts_trans = OpenMaya.MPlugArray()

	# Step 1: Collect plugs of joints that we need to connect 
	# rotate of IK, FK and main joints
	# translate of IK, FK and main joints 
	# We will have to collect IKFKBlend nodes plugs while we 
	# connect them as they are dynamic (next one exists when previous one in connected)

	for i in range(mDagPathArray_ikrot.length()):
		mFnDagNode_jnt = OpenMaya.MFnDagNode(mDagPathArray_ikrot[i].node())
		mPlug_rot = mFnDagNode_jnt.findPlug("rotate")
		mPlugArray_ikJnts_rot.append(mPlug_rot)
	
	for i in range(mDagPathArray_iktrans.length()):
		mFnDagNode_jnt = OpenMaya.MFnDagNode(mDagPathArray_iktrans[i].node())
		mPlug_trans = mFnDagNode_jnt.findPlug("translate")
		mPlugArray_ikJnts_trans.append(mPlug_trans)

	for i in range(mDagPathArray_fkrot.length()):
		mFnDagNode_jnt = OpenMaya.MFnDagNode(mDagPathArray_fkrot[i].node())
		mPlug_rot = mFnDagNode_jnt.findPlug("rotate")
		mPlugArray_fkJnts_rot.append(mPlug_rot)
	
	for i in range(mDagPathArray_fktrans.length()):
		mFnDagNode_jnt = OpenMaya.MFnDagNode(mDagPathArray_fktrans[i].node())
		mPlug_trans = mFnDagNode_jnt.findPlug("translate")
		mPlugArray_fkJnts_trans.append(mPlug_trans)


	for i in range(mDagPathArray_outrot.length()):
		mFnDagNode_jnt = OpenMaya.MFnDagNode(mDagPathArray_outrot[i].node())
		mPlug_rot = mFnDagNode_jnt.findPlug("rotate")
		mPlugArray_mainJnts_rot.append(mPlug_rot)

	for i in range(mDagPathArray_outtrans.length()):
		mFnDagNode_jnt = OpenMaya.MFnDagNode(mDagPathArray_outtrans[i].node())
		mPlug_trans = mFnDagNode_jnt.findPlug("translate")
		mPlugArray_mainJnts_trans.append(mPlug_trans)
	


	# Step 2: Create IKFKBlend node and collect its plugs	
	if not cmds.pluginInfo(ikFKBlendPLuginPath, query= True, loaded=True):
		cmds.loadPlugin(ikFKBlendPLuginPath)
	mDagPath_ikFKBlend, mObj_ikFKBlend = ml.CreateNode("ikFKBlend",type=0x00136582)
	mFnDependNode_ikfkBlendNode = OpenMaya.MFnDependencyNode(mObj_ikFKBlend)

	mPlug_ikFKBlend_outRot = mFnDependNode_ikfkBlendNode.findPlug("out_rot")
	mPlug_ikFKBlend_outTrans = mFnDependNode_ikfkBlendNode.findPlug("out_trans")
	mPlug_ikFKBlend_in_ik_rot = mFnDependNode_ikfkBlendNode.findPlug("in_ik_rot")
	mPlug_ikFKBlend_in_ik_trans = mFnDependNode_ikfkBlendNode.findPlug("in_ik_trans")
	mPlug_ikFKBlend_in_fk_rot = mFnDependNode_ikfkBlendNode.findPlug("in_fk_rot")
	mPlug_ikFKBlend_in_fk_trans = mFnDependNode_ikfkBlendNode.findPlug("in_fk_trans")


	# Step 3: Disconnect any existing connection to Rotate and Translate of main joints
	
	# for i in range(mPlugArray_mainJnts_rot.length()):
	#	 existingConnection = OpenMaya.MPlugArray()
	#	 mPlugArray_mainJnts_rot[i].connectedTo(existingConnection,True, False)
	#	 for j in range(existingConnection.length()):
	#		 try:
	#			 print "Disconnect:", existingConnection[j].name(), mPlugArray_mainJnts_rot[i].name()
	#			 mDGModifier.disconnect(existingConnection[j], mPlugArray_mainJnts_rot[i])
	#			 #mDGModifier.doIt()
	#		 except:
	#			 print "Error: - Disconnect:", existingConnection[j].name(), mPlugArray_mainJnts_rot[i].name() 

	# for i in range(mPlugArray_mainJnts_trans.length()):
	#	 existingConnection = OpenMaya.MPlugArray()
	#	 mPlugArray_mainJnts_trans[i].connectedTo(existingConnection,True, False)
	#	 for j in range(existingConnection.length()):
	#		 try:
	#			 print "Disconnect:", existingConnection[j].name(), mPlugArray_mainJnts_trans[i].name()
	#			 mDGModifier.disconnect(existingConnection[j], mPlugArray_mainJnts_trans[i])
	#			 #mDGModifier.doIt()
	#		 except:
	#			 print "Error: - Disconnect:", existingConnection[j].name(), mPlugArray_mainJnts_trans[i].name() 
	# mDGModifier.doIt()

	mDGModifier = OpenMaya.MDGModifier()
	# Step 4: Connect IKFKBlend node and all joints

	# Connect Rotation plugs
	for i in range(mPlugArray_mainJnts_rot.length()):
		print ("Count : " + str(i))
		# IKJnt.rotate --> IKFKBlend.in_ik_rot	
		mDGModifier.connect(mPlugArray_ikJnts_rot[i] , mPlug_ikFKBlend_in_ik_rot.elementByLogicalIndex(i))
		#mDGModifier.doIt()
		# FKJnt.rotate --> IKFKBlend.in_fk_rot	 
		mDGModifier.connect(mPlugArray_fkJnts_rot[i] , mPlug_ikFKBlend_in_fk_rot.elementByLogicalIndex(i))
		mDGModifier.doIt()
		# IKFKBlend.out_rot --> mainJnt.rotate
		try:
			mDGModifier.connect(mPlug_ikFKBlend_outRot.elementByLogicalIndex(i), mPlugArray_mainJnts_rot[i])
			mDGModifier.doIt()
		except:
			# plug might be aready connected, in that case disconnect it first
			existingConnection = OpenMaya.MPlugArray()
			mPlugArray_mainJnts_rot[i].connectedTo(existingConnection,True, False)
			for j in range(existingConnection.length()):
				try:
					print ("Disconnect:", existingConnection[j].name(), mPlugArray_mainJnts_rot[i].name())
					mDGModifier.disconnect(existingConnection[j], mPlugArray_mainJnts_rot[i])
					#mDGModifier.doIt()
				except:
					print ("Error: - Disconnect:", existingConnection[j].name(), mPlugArray_mainJnts_rot[i].name()) 
			mDGModifier.connect(mPlug_ikFKBlend_outRot.elementByLogicalIndex(i), mPlugArray_mainJnts_rot[i])
			mDGModifier.doIt()

	# Connect tranlate plugs
	for i in range(mPlugArray_mainJnts_trans.length()):
		# IKJnt.translate --> IKFKBlend.in_ik_trans	 
		mDGModifier.connect(mPlugArray_ikJnts_trans[i] , mPlug_ikFKBlend_in_ik_trans.elementByLogicalIndex(i))
		#mDGModifier.doIt()
		# FKJnt.translate --> IKFKBlend.in_fk_trans	 
		mDGModifier.connect(mPlugArray_fkJnts_trans[i] , mPlug_ikFKBlend_in_fk_trans.elementByLogicalIndex(i))
		mDGModifier.doIt()
		# # IKFKBlend.out_trans --> mainJnt.translate
		try:
			mDGModifier.connect(mPlug_ikFKBlend_outTrans.elementByLogicalIndex(i), mPlugArray_mainJnts_trans[i])
			mDGModifier.doIt()
		except:
			# plug might be aready connected, in that case disconnect it first
			existingConnection = OpenMaya.MPlugArray()
			mPlugArray_mainJnts_trans[i].connectedTo(existingConnection,True, False)
			for j in range(existingConnection.length()):
				try:
					print ("Disconnect:", existingConnection[j].name(), mPlugArray_mainJnts_trans[i].name())
					mDGModifier.disconnect(existingConnection[j], mPlugArray_mainJnts_trans[i])
					#mDGModifier.doIt()
				except:
					print ("Error: - Disconnect:", existingConnection[j].name(), mPlugArray_mainJnts_trans[i].name() )
			try:
				mDGModifier.connect(mPlug_ikFKBlend_outTrans.elementByLogicalIndex(i), mPlugArray_mainJnts_trans[i])
				mDGModifier.doIt()
			except:
				pass

	return mDagPath_ikFKBlend


# ---- Primary setup
rightEyeMesh = "pSphere1"# "model:BoyEye_r"
rightEyeJoint = "Eye_R"
leftEyeMesh = "model:BoyEye_l"
leftEyeJoint = "Eye_L"

ctrlGrpName = "CtrlCurve_"
loctrGrpName = "Locator_"

def CreateCtrlGrp(ctrlGrpName, loctrGrpName):
	mDagNode_ctrlCurveGrp, mDagPath_ctrlCurveGrp = ml.FindInScene(ctrlGrpName)
	# if mDagPath_ctrlCurveGrp == None: (Does not work)
	if not str(type(mDagPath_ctrlCurveGrp)) == "<class 'maya.OpenMaya.MDagPath'>":
		mDagPath_ctrlCurveGrp, mObj_ctrlCurveGrp = ml.CreateNode(ctrlGrpName, 'kTransform')
	cmds.xform(mDagPath_ctrlCurveGrp.fullPathName(), cp = True)

	mDagNode_locatorGrp, mDagPath_locatorGrp = ml.FindInScene(loctrGrpName)
	if not str(type(mDagPath_locatorGrp)) == "<class 'maya.OpenMaya.MDagPath'>":
		mDagPath_locatorGrp, mObj_locatorGrp = ml.CreateNode(loctrGrpName, 'kTransform')
	cmds.xform(mDagPath_locatorGrp.fullPathName(), cp = True)

	return mDagPath_ctrlCurveGrp, mDagPath_locatorGrp

def CreateJointAtCenterOfSelectedEdges():
	mPoint_centerWPos = meshl.CenterOfEdgeLoop()
	mDagPath, mObj = ml.CreateNode("fingerJnt", type='kJoint', mObj_parent=None)
	ml.SetTranslation(mObj,mPoint_centerWPos.x, mPoint_centerWPos.y, mPoint_centerWPos.z)

def OrientJointChain():
	ml.OrientSelectedJointChain()


def CreateCtrlForJointChain(name = None, mDagPathArray = None, skipRoot = False):
	# Step 1: Create a group for all the controls
	mObj_current = mDagPathArray[0]
	mFnDagNode_joint = OpenMaya.MFnDagNode(mObj_current)
	mFnDagNode_jointParent = OpenMaya.MFnDagNode(mFnDagNode_joint.parent(0))
	mDagPath_ctrlGrp, mObj_ctrl_grp = ml.CreateNode(name = mFnDagNode_joint.name()+ "CtrlGrp", type = "kTransform", mObj_parent = mFnDagNode_jointParent.object())
	mFnDagNode_ctrlGrp =  OpenMaya.MFnDagNode(mObj_ctrl_grp)
	
	# Step 2: Create control curves
	
	mDagPathArray_ctrls = CreateControlsForJoints(mDagPathArray_joints = mDagPathArray, mDagNode_parentGrp = mFnDagNode_ctrlGrp, curveRadius = None, ctrl_zPos = None)





def CreateCtrlWithInJointChain(name = None, mDagPath = None, mDagPathArray = None, skipRoot = False):
	# Tricky name == None and mDagPath == None and mDagPathArray == None
	#	   gives an error
	# skipRoot - if you do not want the control curve on the root node selected. This is usefull when
	# control curve is needed on all the child joints but not the root


	if name is None and mDagPath is None and mDagPathArray is None:
		mDagPathArray = OpenMaya.MDagPathArray()
		selectedJoints = cmds.ls(sl=True)
		if not len(selectedJoints) > 0:
			print ("select atleast one joint")
			return
		for joint in selectedJoints:
			dagNode_hand, dagPath_hand = ml.FindInScene(joint)
			mDagPathArray.append(dagPath_hand)
		
	if not mDagPath is None:
		mDagPathArray = OpenMaya.MDagPathArray()
		mDagPathArray.append(mDagPath)

	mDagPathArray_ctrls = OpenMaya.MDagPathArray()
	mDagPathArray_grp = OpenMaya.MDagPathArray()
	for i in range(mDagPathArray.length()):
		#mDagPathArray_joints = OpenMaya.MDagPathArray()
		mObjArray_joints = OpenMaya.MObjectArray()
		mIt  = OpenMaya.MItDag(OpenMaya.MItDag.kBreadthFirst, OpenMaya.MFn.kJoint)
		mIt.reset(mDagPathArray[i].node(),OpenMaya.MItDag.kBreadthFirst)
		if skipRoot:
			mIt.next()
		while(not mIt.isDone()):
			mObj_current = mIt.currentItem()
			mFnDagNode = OpenMaya.MFnDagNode(mObj_current)
			if mFnDagNode.typeName() == "joint":
				mObjArray_joints.append(mObj_current)
			mIt.next()
				

		for j in range(mObjArray_joints.length()):
			mObj_current = mObjArray_joints[j]
			mFnDagNode = OpenMaya.MFnDagNode(mObj_current)
			name = mFnDagNode.name()+ "Ctrl"
			# Step 1: Create a circle
			cmds.circle( n= name, nr=(1, 0, 0), c=(0, 0, 0), r=0.25 )
			
			# Step 2: Set the circle as parent of joint 
			# (by making it a child of its parent and then make the joint as its own child)
			dagNode_ctrl, dagPath_ctrl = ml.FindInScene(name)
			mDagPathArray_ctrls.append(dagPath_ctrl)
			mFnDagNode_joint = OpenMaya.MFnDagNode(mObj_current)
			dagPath_joint = OpenMaya.MDagPath()
			mFnDagNode_joint.getPath(dagPath_joint)
			
			mFnDagNode_jointParent = OpenMaya.MFnDagNode(mFnDagNode_joint.parent(0))
			mDagPath_ctrlGrp, mObj_ctrl_grp = ml.CreateNode(name = mFnDagNode.name()+ "CtrlGrp", type = "kTransform", mObj_parent = mFnDagNode_jointParent.object())
			mDagPathArray_grp.append(mDagPath_ctrlGrp)
			if not mFnDagNode_jointParent.name() == "world":
				mFnDagNode_jointParent.addChild(dagPath_ctrl.node())

			ml.CopyTransforms(dagPath_joint, mDagPath_ctrlGrp)
			mFnDagNode_ctrlGrp = OpenMaya.MFnDagNode(mObj_ctrl_grp)					  
			mFnDagNode_ctrlGrp.addChild(dagPath_ctrl.node())
			ml.SetTranslation(dagPath_ctrl.node(),x= 0,y=0,z=0,space=OpenMaya.MSpace.kTransform)
			ml.SetRotation(dagPath_ctrl.node(), OpenMaya.MEulerRotation(0,0,0))

			dagNode_ctrl.addChild(mObj_current)
			ml.SetTranslation(mObj_current,x= 0,y=0,z=0,space=OpenMaya.MSpace.kTransform)
			mFnIKJoint_source = OpenMayaAnim.MFnIkJoint(mObj_current)
			orientation = OpenMaya.MQuaternion()
			mFnIKJoint_source.setOrientation(orientation)
			#ml.SetRotation(mObj_current, OpenMaya.MEulerRotation(0,0,0))
		return mDagPathArray_ctrls, mDagPathArray_grp

		
def CreateBendyArmRig(side = None):
	if side == None:
		side = "L"
	handJntName = side + "Hand"
	shoulderJntName = side + "Shoulder"
	dagNodehand, dagPathhand = ml.FindInScene(handJntName)
	dagNodeShoulder, dagPathShoulder = ml.FindInScene(shoulderJntName)
	
	
	# 1. Create 2 bezier curves
	nameCurve1 = side +"ArmCurve1"
	cmds.curve(n= nameCurve1, bezier=True,d=3,p=[(0,0,0),(1,0,1),(2,0,2),(3,0,3)])
	dagNodeCurve1, dagPathCurve1 = ml.FindInScene(nameCurve1)
	
	nameCurve2 = side + "ArmCurve2"
	cmds.curve(n= nameCurve2, bezier=True,d=3,p=[(0,0,0),(1,0,1),(2,0,2),(3,0,3)])
	dagNodeCurve2, dagPathCurve2 = ml.FindInScene(nameCurve2)
	
	# 3. Make Curves child of Shoulder joint
	dagNodeShoulder.addChild(dagPathCurve1.node())
	dagNodeShoulder.addChild(dagPathCurve2.node())
	
	mDependNode_curve1 = OpenMaya.MFnDependencyNode(dagPathCurve1.node())
	mDependNode_curve2 = OpenMaya.MFnDependencyNode(dagPathCurve2.node())
	
	mDependNode_curve1.findPlug("inheritsTransform").setDouble(0)
	mDependNode_curve2.findPlug("inheritsTransform").setDouble(0)
	
	ml.SetTranslation(dagPathCurve1.node(), OpenMaya.MVector(0,-0.25,0),OpenMaya.MSpace.kWorld)
	ml.SetTranslation(dagPathCurve2.node(), OpenMaya.MVector(0, 0.25,0),OpenMaya.MSpace.kWorld)
	
	# 4. Create Decompose Matrix Nodes for hand and should joints
	mDagPath_handJntDecompMat, mObj_handJntDecompMat  = ml.CreateNode(handJntName + "_decompMat", type=1476395776)
	mDagPath_shoulderJntDecompMat, mObj_shoulderJntDecompMat  = ml.CreateNode(shoulderJntName + "_decompMat", type=1476395776)
	
	# 5. Connect Decompose Matrix nodes with hand and shoulder joints
	mDGModifier = OpenMaya.MDGModifier()
	mDependNode_handJntDecompMat = OpenMaya.MFnDependencyNode(mObj_handJntDecompMat)
	mDependNode_shoulderJntDecompMat = OpenMaya.MFnDependencyNode(mObj_shoulderJntDecompMat)
	
	mPlugS = OpenMaya.MFnDependencyNode(dagPathhand.node()).findPlug("worldMatrix")
	mPlugT = mDependNode_handJntDecompMat.findPlug("inputMatrix")
	mDGModifier.connect(mPlugS.elementByLogicalIndex(0) , mPlugT)
	mDGModifier.doIt()
	
	mPlugS = OpenMaya.MFnDependencyNode(dagPathShoulder.node()).findPlug("worldMatrix")
	mPlugT = mDependNode_shoulderJntDecompMat.findPlug("inputMatrix")
	mDGModifier.connect(mPlugS.elementByLogicalIndex(0) , mPlugT)
	mDGModifier.doIt()
	
	# 5. Connect Joint's world position with control points of Bezier curve
	dagPathCurve1.extendToShape()
	dagPathCurve2.extendToShape()
	mDependNode_curve1 = OpenMaya.MFnDependencyNode(dagPathCurve1.node())
	mDependNode_curve2 = OpenMaya.MFnDependencyNode(dagPathCurve2.node())
	
	mPlug_shoulderJntWPos = mDependNode_shoulderJntDecompMat.findPlug("outputTranslate")
	mPlugCurve1CtrlPoints = mDependNode_curve1.findPlug("controlPoints")
	
	mDGModifier.connect(mPlug_shoulderJntWPos , mPlugCurve1CtrlPoints.elementByLogicalIndex(0))
	mDGModifier.doIt()
	
	mPlug_handJntWPos = mDependNode_handJntDecompMat.findPlug("outputTranslate")
	mDGModifier.connect(mPlug_handJntWPos , mPlugCurve1CtrlPoints.elementByLogicalIndex(3))
	mDGModifier.doIt()
	
	
	# 6. Control points of Curve2 will be driven by control points of Curve1
	
	mPlugCurve2CtrlPoints = mDependNode_curve2.findPlug("controlPoints")
	
	for i in range(0,4):
		mDGModifier.connect(mPlugCurve1CtrlPoints.elementByLogicalIndex(i) , mPlugCurve2CtrlPoints.elementByLogicalIndex(i))
	mDGModifier.doIt()
	
	
	# 7. Add locators that will control the curvature of Bezier curve
	# --- create locators
	mDagPath_loc1, mObj_loc1 = ml.CreateNode(side + "Arm_handle_01")
	mDagPath_loc2, mObj_loc2 = ml.CreateNode(side + "Arm_handle_02")
	
	# --- create empty groups (for locator)
	mDagPath_locGrp1, mObj_locGrp1 = ml.CreateNode(side + "Arm_handle_01", "kTransform")
	mDagPath_locGrp2, mObj_locGrp2 = ml.CreateNode(side + "Arm_handle_02", "kTransform")
	
	# make locators child of group and group child of joints.
	OpenMaya.MFnDagNode(mObj_locGrp1).addChild(mObj_loc1)
	OpenMaya.MFnDagNode(mObj_locGrp2).addChild(mObj_loc2)
	
	dagNodeShoulder.addChild(mObj_locGrp1)
	dagNodehand.addChild(mObj_locGrp2)
	
	
	# 8. 
	mDagPath_vecMath1, mObj_vecMath1 = ml.CreateNode(shoulderJntName + "vecMath", type = 982534)
	mDagPath_vecMath2, mObj_vecMath2 = ml.CreateNode(side + handJntName + "vecMath", type = 982534)
	
	mFnDependNode_vecMath1 = OpenMaya.MFnDependencyNode(mObj_vecMath1)
	mPlugS = mFnDependNode_vecMath1.findPlug("result")
	mDGModifier.connect(mPlugS, mPlugCurve1CtrlPoints.elementByLogicalIndex(1))
	mDGModifier.doIt()
	
	mFnDependNode_vecMath2 = OpenMaya.MFnDependencyNode(mObj_vecMath2)
	mPlugS = mFnDependNode_vecMath2.findPlug("result")
	mDGModifier.connect(mPlugS, mPlugCurve1CtrlPoints.elementByLogicalIndex(2))
	mDGModifier.doIt()
	
	
	mDGModifier.connect(mPlug_shoulderJntWPos, mFnDependNode_vecMath1.findPlug("Point0"))
	mDGModifier.doIt()
	
	mDGModifier.connect(mPlug_handJntWPos, mFnDependNode_vecMath2.findPlug("Point0"))
	mDGModifier.doIt()
	
	mPlug_loc1LPos = OpenMaya.MFnDependencyNode(mObj_loc1).findPlug("translate")
	mDGModifier.connect(mPlug_loc1LPos, mFnDependNode_vecMath1.findPlug("Point1"))
	mDGModifier.doIt()
	
	mPlug_loc2LPos = OpenMaya.MFnDependencyNode(mObj_loc2).findPlug("translate")
	mDGModifier.connect(mPlug_loc2LPos, mFnDependNode_vecMath2.findPlug("Point1"))
	mDGModifier.doIt()
	
	# 9. Create loft surface using curves
	nameLoftSurface = cmds.loft(side +"ArmCurve1",side +"ArmCurve2",ch=True)
	cmds.setAttr(nameLoftSurface[0]+".curvePrecisionShaded",15)
	
	
	# 10. Attach joints on Curve using pointOnSurface node
	dagNode_loft, dagPath_loft = ml.FindInScene(nameLoftSurface[0])
	OpenMaya.MFnDependencyNode(dagPath_loft.node()).findPlug("inheritsTransform").setDouble(0)
	dagPath_loft.extendToShape()
	mPlug_loftWS = OpenMaya.MFnDependencyNode(dagPath_loft.node()).findPlug("worldSpace")
	
	numBendJnts = 8
	for i in range(0,numBendJnts):
		mDagPath_pOS, mObj_pOS = ml.CreateNode(side + "pointOnSurf_"+str(i),type=1313887049)
		mDagPath_jnt, mObj_jnt = ml.CreateNode(side + shoulderJntName + "_bend_" + str(i),type='kJoint')
		mDagPath_matMul, mObj_matMul = ml.CreateNode(side + shoulderJntName + "_bend_" + "matMul_" + str(i),type=1146113357)
		
		mFnDependNode_pOS = OpenMaya.MFnDependencyNode(mObj_pOS)
		mFnDependNode_matMul = OpenMaya.MFnDependencyNode(mObj_matMul)
		mFnDependNode_jnt = OpenMaya.MFnDependencyNode(mObj_jnt)
		dagNodeShoulder.addChild(mObj_jnt)
		
		mPlug_inputSurf = mFnDependNode_pOS.findPlug("inputSurface")
		mDGModifier.connect(mPlug_loftWS.elementByLogicalIndex(0), mPlug_inputSurf)
		mDGModifier.doIt()
		
		
		mPlug_position = mFnDependNode_pOS.findPlug("position")
		mPlug_inPoint = mFnDependNode_matMul.findPlug("inPoint")
		mDGModifier.connect(mPlug_position, mPlug_inPoint)
		mDGModifier.doIt()
		
		mPlug_parentInverseMatrix = mFnDependNode_jnt.findPlug("parentInverseMatrix")
		mPlug_inMatrix = mFnDependNode_matMul.findPlug("inMatrix")
		mDGModifier.connect(mPlug_parentInverseMatrix.elementByLogicalIndex(0), mPlug_inMatrix)
		mDGModifier.doIt()
		   
		mPlug_output = mFnDependNode_matMul.findPlug("output")
		mPlug_translate = mFnDependNode_jnt.findPlug("translate")
		mDGModifier.connect(mPlug_output, mPlug_translate)
		mDGModifier.doIt()	
			
		mPlug_parmU = mFnDependNode_pOS.findPlug("parameterU")
		mPlug_parmV = mFnDependNode_pOS.findPlug("parameterV")
		
		mPlug_parmU.setDouble(0.5)
		mPlug_parmV.setDouble((1.0/numBendJnts)*i)

def SetLabelBasedOnName():
	# 
	# Sets the label of the joint based on the suffix of the name
	# jointName_L or jointName_R
	# 
	joints = cmds.ls(sl=True)
	print(joints)
	side = None
	for joint in joints:
		if "_R" in joint:
			side = "R"
		elif "_L" in joint:
			side = "L"

		if side == None:
			pass
		else:
			SetJointNameAndLabel(joint, joint, side)
			print (joint)

def SetJointNameAndLabel(jnt, name, side):
	'''
	jnt = joint name return from cmds.ls()
	name = new name of the joint
	side = 'L'/'R' side of the joint
	'''
	if name == None:
		name = jnt.split("|")[-1].replace("|","")
	
	if not "_" + side in name:
		jnt = cmds.rename(jnt ,name + "_" + side)
	else:
		jnt = cmds.rename(jnt ,name)

	if side == "L":
		cmds.setAttr(jnt+".side", 1);
	else:
		cmds.setAttr(jnt+".side", 2);
	cmds.setAttr(jnt+".type", 18);
	cmds.setAttr(jnt+".otherType", name, type="string")
	return jnt


def CreateArmRig(isBendy=False, side= None):
	fk_suffix = "_FK"
	ik_suffix = "_IK"
	
	cmds.select(hierarchy=True)
	legJnts = cmds.ls(sl=True)
	mDagpathArrayJnts = mu.GetSelected()

	if mDagpathArrayJnts.length() < 3:
		print("Select atleast 3 joint hand joint chain")
		return

	shoulderJnt   = mDagpathArrayJnts[0]
	forArmJnt  = mDagpathArrayJnts[1]
	handJnt = mDagpathArrayJnts[2]

	if side == None:
		if "_L" in shoulderJnt.partialPathName().replace("|",""):
			side = "L"
		elif "_R" in shoulderJnt.partialPathName().replace("|",""):
			side = "R"
		else:
			shoulderJntPos = ml.GetTranslation(shoulderJnt.node())
			if shoulderJntPos.x < 0.0:
				side = "R"
			else:
				side = "L"

	shoulderJntName = shoulderJnt.partialPathName().replace("|","").replace("_"+side,"")
	forArmJntName = forArmJnt.partialPathName().replace("|","").replace("_"+side,"")
	handJntName = handJnt.partialPathName().replace("|","").replace("_"+side,"")

	for i in range(mDagpathArrayJnts.length()):
		SetJointNameAndLabel(mDagpathArrayJnts[i].fullPathName(), None, side)
   
	# ------------ Step1:  - Duplicate 3 joint chain twice one for IK and one for FK
	#						Unparent finger joints first so that they dont get duplicated

	mIt = OpenMaya.MItDag(OpenMaya.MItDag.kBreadthFirst, OpenMaya.MFn.kJoint)
	mIt.reset(handJnt.node(), OpenMaya.MItDag.kBreadthFirst)

	# ------------ Step 1a: Unparent finger joints
	unparentHandJoints = False
	if unparentHandJoints: 
		mDagPathArray_handChildren = OpenMaya.MDagPathArray()
		mDagModifier = OpenMaya.MDagModifier()
		# Collect child of hand joint
		while(not mIt.isDone()):
			mObj_current = mIt.currentItem()
			mFnDagNode = OpenMaya.MFnDagNode(mObj_current)
			mDagPath = OpenMaya.MDagPath()
			mFnDagNode.getPath(mDagPath)
			if mIt.depth() == 1:
				print(mDagPath.fullPathName())
				print(mIt.depth())
				mDagPathArray_handChildren.append(mDagPath)
				mDagModifier.reparentNode(mObj_current)
				mDagModifier.doIt()
			elif mIt.depth() > 1:
				break
			mIt.next()

	# ------------ Step 1b: create FK chain
	JointChainNames = [shoulderJntName, forArmJntName, handJntName]
	cmds.select(shoulderJnt.fullPathName())
	handFKJnts = cmds.duplicate()
	cmds.select(hierarchy=True)
	mDagpathArrayFKJnts = mu.GetSelected()
	for i in range(mDagpathArrayFKJnts.length()):
		try:
			SetJointNameAndLabel(mDagpathArrayFKJnts[i].fullPathName(), JointChainNames[i] + fk_suffix, side)
		except:
			name = mDagpathArrayFKJnts[i].fullPathName().split("|")[-1]
			SetJointNameAndLabel(mDagpathArrayFKJnts[i].fullPathName(), name + fk_suffix, side)
	shoulderFKJnt   = mDagpathArrayFKJnts[0]
	forArmFKJnt  = mDagpathArrayFKJnts[1]
	handFKJnt = mDagpathArrayFKJnts[2]
	CreateCtrlForJointChain(mDagPathArray = mDagpathArrayFKJnts)
	return
	mDagPathArray_ctrls, mDagPathArray_grp = CreateCtrlForJoints(mDagPath=shoulderFKJnt)


	# ------------ Step 1c: Create IK chain
	cmds.select(shoulderJnt.fullPathName())
	handIKJnts = cmds.duplicate()
	cmds.select(hierarchy=True)
	mDagpathArrayIKJnts = mu.GetSelected()
	for i in range(mDagpathArrayIKJnts.length()):
		try:
			SetJointNameAndLabel(mDagpathArrayIKJnts[i].fullPathName(), JointChainNames[i] + ik_suffix, side)
		except:
			name = mDagpathArrayFKJnts[i].fullPathName().split("|")[-1]
			SetJointNameAndLabel(mDagpathArrayIKJnts[i].fullPathName(), name + ik_suffix, side)
	shoulderIKJnt   = mDagpathArrayIKJnts[0]
	foreArmIKJnt  = mDagpathArrayIKJnts[1]
	handIKJnt = mDagpathArrayIKJnts[2]

	
	# ---------- Step 2: Create IK 
	cmds.select(shoulderIKJnt.fullPathName(),r=True)
	cmds.select(handIKJnt.fullPathName(),add = True)
	ikLeg_handle_name = shoulderIKJnt.partialPathName() + "_IKhandle"
	ikLeg_handle_name = ikLeg_handle_name.replace("|","")
	cmds.ikHandle(n= ikLeg_handle_name, sol="ikRPsolver")



	# ---- a. Create and Position Pole vector control
	poleVectorName = foreArmIKJnt.partialPathName().replace("|","")
	mDagPath_poleVector, mObj_poleVector = ml.CreateNode(name = poleVectorName + "_poleV", type = 'kLocator')
	ml.CopyTransforms(foreArmIKJnt, mDagPath_poleVector, OpenMaya.MSpace.kWorld, False)

	ml.SetTranslation(mDagPath_poleVector, ml.GetTranslation(mObj = foreArmIKJnt.node()))
	ml.SetRotation(mDagPath_poleVector, OpenMaya.MQuaternion())

	# ---- b. Place Pole vector control under Root joint

	# find root joint
	mDagPath_rootJnt = OpenMaya.MDagPath(foreArmIKJnt)
	while (1):	
		try:
			mDagPath_temp = OpenMaya.MDagPath(mDagPath_rootJnt)
			mDagPath_temp.pop()
			if mDagPath_temp.fullPathName() == "":
				break
			mDagPath_rootJnt = mDagPath_temp
		except:
			break
	
	# Organize IK joints and controls in a group
	mDagPath_ctrlGrp, mObj_ctrlGrp = ml.CreateNode(name = shoulderIKJnt.partialPathName() + "CtrlGrp", type = 'kTransform')
	cmds.parent(mDagPath_poleVector.fullPathName(), mDagPath_ctrlGrp.fullPathName())
	cmds.parent(shoulderIKJnt.fullPathName(), mDagPath_ctrlGrp.fullPathName())
	cmds.parent(ikLeg_handle_name, mDagPath_ctrlGrp.fullPathName())

	# ---- c. Create Pole Vector constraint
	cmds.select(cl=True)
	cmds.select(mDagPath_poleVector.fullPathName())
	cmds.select(ikLeg_handle_name, tgl = True)
	cmds.poleVectorConstraint(weight=1)

	# ---------- Step 4: Reparent finger joints
	if unparentHandJoints: 
		for i in range(mDagPathArray_handChildren.length()):
			mDagModifier.reparentNode(mDagPathArray_handChildren[i].node(), handJnt.node())
			mDagModifier.doIt()

	
	# ----------- Step 5: Add controls for finger and hand joint
	CreateCtrlForJoints(mDagPath=handJnt, skipRoot = True)
	return
	mDagPathArray_Handctrls, mDagPathArray_Handgrp = CreateControlsForJoints(mDagPath=handJnt, skipRoot = True)


	# ----------- Step 6: Create IKFKBlend node and attach joints
	mDagpathArrayNewJnts = OpenMaya.MDagPathArray()
	mDagpathArrayNewJnts.append(shoulderJnt)
	mDagpathArrayNewJnts.append(forArmJnt)
	mDagpathArrayNewJnts.append(handJnt)
	mDagPath_ikFKBlend = ConnectWithIKFKBlendNode(mDagPathArray_ikrot = mDagpathArrayIKJnts, mDagPathArray_iktrans = mDagpathArrayIKJnts,
												  mDagPathArray_fkrot = mDagPathArray_ctrls, mDagPathArray_fktrans = mDagPathArray_grp,
												  mDagPathArray_outrot = mDagpathArrayNewJnts, mDagPathArray_outtrans = None)


def CreateLegRig(isBendy=False, side=None):
	''' Input: Select a chain of 7 joints placed correctly in the leg
			   and execute this function
		side = "None/L"/"R" side on which you have created the joint chain
				If side is None then it will be calculated based on its worldspace position

		Structure of chain should look like this 
		hip
		|__ knee
			 |__ ankle
				  |____ shoe_scaler
						   |____ heel
						   |____ footBall
								   |______ toe
						   
		https://github.com/chayanvinayak/images/blob/master/joint_chain_for_bendy_rig.PNG


		If bendy = True
		then 8 joints will be inserted in IK chain to make the leg bendy.
		Bendy rig does not have knee, it makes curvy shape.

	
	'''
	fk_suffix = "_FK"
	ik_suffix = "_IK"
	
	cmds.select(hierarchy=True)
	legJnts = cmds.ls(sl=True)
	mDagpathArrayJnts = mu.GetSelected()

	if not mDagpathArrayJnts.length() == 7:
		print("Select root of 7 joint chain\n Example: https://github.com/chayanvinayak/images/blob/master/joint_chain_for_bendy_rig.PNG")
		return

	hipJnt   = mDagpathArrayJnts[0]
	kneeJnt  = mDagpathArrayJnts[1]
	ankleJnt = mDagpathArrayJnts[2]
	shoeScaleJnt =  mDagpathArrayJnts[3]
	heelJnt  = mDagpathArrayJnts[4]
	footBallJnt  = mDagpathArrayJnts[5]
	toeJnt   = mDagpathArrayJnts[6]
	heelIndex = 4

	hipJnt_name = hipJnt.partialPathName().replace("|","") 
	kneeJnt_name = kneeJnt.partialPathName().replace("|","") 
	ankleJnt_name = ankleJnt.partialPathName().replace("|","") 
	shoeScaler_name = shoeScaleJnt.partialPathName().replace("|","") 
	heelJnt_name = heelJnt.partialPathName().replace("|","") 
	footBallJnt_name = footBallJnt.partialPathName().replace("|","") 
	toeJnt_name = toeJnt.partialPathName().replace("|","") 
	JointChainNames = [hipJnt_name, kneeJnt_name, ankleJnt_name, shoeScaler_name, heelJnt_name, footBallJnt_name, toeJnt_name] 

	if side == None:
		hip_pos = ml.GetTranslation(hipJnt.node())
		if hip_pos.x < 0.0:
			side = "R"
		else:
			side = "L"

	# Set join labelling 
	for i in range(mDagpathArrayJnts.length()):
		SetJointNameAndLabel(mDagpathArrayJnts[i].fullPathName(), JointChainNames[i], side)



	# move heel joint as sibbling of hip joint
	# heel joint is only used to place a reverse foot ctrl
	mFnDagNode_hip = OpenMaya.MFnDagNode(hipJnt.node())
	mFnDagNode_hipParent = OpenMaya.MFnDagNode(mFnDagNode_hip.parent(0))
	mDagPath_hipParent = OpenMaya.MDagPath()
	mFnDagNode_hipParent.getPath(mDagPath_hipParent)
	#ml.SetParent(heelJnt, mDagPath_hipParent)
	cmds.parent(heelJnt.fullPathName(), mDagPath_hipParent.fullPathName())
	JointChainNames.pop(heelIndex)

	#
	# Tricky problem: 
	# mDagpathArrayJnts.remove(heelIndex) 
	# can not use: remove() 
	# if we remove() an element from an array 
	# we will loose reference of that element even if
	# it is assigned to a variable before remove()
	# in our case heelJnt is assigned to this element
	
	# therefore we will copy array to a new array 
	# except the element that we want to remove
	# and start using new array, this will allow 
	# heelJnt reference not to be garbage collected
	
	# mDagPathArrayNewJnts = OpenMaya.MDagPathArray()
	# for i in range(mDagpathArrayJnts.length()):
	#	 if i == heelIndex:
	#		 pass
	#	 else:
	#		 mDagPathArrayNewJnts.append(mDagpathArrayJnts[i])
	# mDagpathArrayJnts = mDagPathArrayNewJnts
	
	# reference variables as older references are possibly
	# getting garbage collected
	# hipJnt   = mDagpathArrayJnts[0]
	# kneeJnt  = mDagpathArrayJnts[1]
	# ankleJnt = mDagpathArrayJnts[2]
	# shoeScaleJnt =  mDagpathArrayJnts[3]
	# footBallJnt  = mDagpathArrayJnts[4]
	# toeJnt   = mDagpathArrayJnts[5]
	#
	
	# --------------------  Step 1 : Create FK Joints /joint chain
	cmds.select(hipJnt.fullPathName())
	legFKJnts = cmds.duplicate()
	cmds.select(hierarchy=True)
	mDagpathArrayFKJnts = mu.GetSelected()

	hipFKJnt   = mDagpathArrayFKJnts[0]
	kneeFKJnt  = mDagpathArrayFKJnts[1]
	ankleFKJnt = mDagpathArrayFKJnts[2]
	shoeScaleFKJnt =  mDagpathArrayFKJnts[3]
	footBallFKJnt  = mDagpathArrayFKJnts[4]
	toeFKJnt   = mDagpathArrayFKJnts[5]

	# Set join labelling 
	for i in range(mDagpathArrayFKJnts.length()):
		SetJointNameAndLabel(mDagpathArrayFKJnts[i].fullPathName(), JointChainNames[i] + fk_suffix, side)
 
	mDagPathArray_ctrls, mDagPathArray_grp = CreateCtrlForJointChain(mDagPath=hipFKJnt)

	# --------------------  Step 2 : Create IK Joints /joint chain
	cmds.select(hipJnt.fullPathName())
	legIKJnts = cmds.duplicate()
	cmds.select(hierarchy=True)
	mDagpathArrayIKJnts = mu.GetSelected()

	hipIKJnt   = mDagpathArrayIKJnts[0]
	kneeIKJnt  = mDagpathArrayIKJnts[1]
	ankleIKJnt = mDagpathArrayIKJnts[2]
	shoeScaleIKJnt =  mDagpathArrayIKJnts[3]
	footBallIKJnt  = mDagpathArrayIKJnts[4]
	toeIKJnt   = mDagpathArrayIKJnts[5]

	# Set join labelling 
	for i in range(mDagpathArrayIKJnts.length()):
		SetJointNameAndLabel(mDagpathArrayIKJnts[i].fullPathName(), JointChainNames[i] + ik_suffix, side)

	cmds.joint(hipJnt.fullPathName(), e=True,spa=True,ch=True)
	cmds.joint(kneeJnt.fullPathName(), e=True,spa=True,ch=True)

	cmds.joint(hipIKJnt.fullPathName(), e=True,spa=True,ch=True)
	cmds.joint(kneeIKJnt.fullPathName(), e=True,spa=True,ch=True)

	# -------------------------- Step 3 : Create IK handles
	# ---- 3 a: Leg IK
	cmds.select(hipIKJnt.fullPathName(),r=True)
	cmds.select(ankleIKJnt.fullPathName(),add = True)
	ikLeg_handle_name = hipIKJnt.partialPathName() + "_IK"
	cmds.ikHandle(n= ikLeg_handle_name, sol="ikRPsolver")


	# --- 3 b: Foot IK
	cmds.select(ankleIKJnt.fullPathName(),r=True)
	cmds.select(footBallIKJnt.fullPathName(),add = True)
	ikFoot_handle_name = ankleIKJnt.partialPathName() + "_IK"
	ikFoot_handle_name = ikFoot_handle_name.replace("|","")
	cmds.ikHandle(n= ikFoot_handle_name, sol="ikRPsolver")

	# --- 3 c: Toe IK
	cmds.select(footBallIKJnt.fullPathName(),r=True)
	cmds.select(toeIKJnt.fullPathName(),add = True)
	ikToe_handle_name = toeIKJnt.partialPathName() + "_IK"
	ikToe_handle_name = ikToe_handle_name.replace("|","")
	cmds.ikHandle(n= ikToe_handle_name, sol="ikRPsolver")

	# ------------------------ Step 4 : Create Reverse Foot Control
	# mDagPath_reverseFootLoc, mObj_reverseFootLoc = ml.CreateNode("reverse_foot_Loc_" + side, "kJoint", mDagPath_hipParent.node())
	# reverseFootLoc_pos = ml.GetTranslation(heelJnt)
	# ml.SetTranslation(mDagPath_reverseFootLoc, reverseFootLoc_pos)

	mDagPath_ankleIKLoc, mObj_ankIKLoc = ml.CreateNode("ankle_Loc_" + side, "kTransform", heelJnt.node())
	ankleJnt_pos = ml.GetTranslation(ankleIKJnt)
	ml.SetTranslation(mDagPath_ankleIKLoc, ankleJnt_pos)
	
	mDagPath_toeIKLoc, mObj_toeIKLoc = ml.CreateNode("toe_Loc_" + side, "kTransform", mDagPath_ankleIKLoc.node())
	toeIKJnt_pos = ml.GetTranslation(toeIKJnt)
	ml.SetTranslation(mDagPath_toeIKLoc, toeIKJnt_pos)
	

	mDagPath_footBallIKLoc, mObj_footBallIKLoc = ml.CreateNode("footBall_Loc_" + side, "kTransform", mDagPath_toeIKLoc.node())
	footBallIKJnt_pos = ml.GetTranslation(footBallIKJnt)
	ml.SetTranslation(mDagPath_footBallIKLoc, footBallIKJnt_pos)

	cmds.select(cl=True)
	cmds.parent(ikLeg_handle_name, mDagPath_footBallIKLoc.fullPathName())
	cmds.select(ikLeg_handle_name)
	cmds.makeIdentity(apply=True,t=True,n=False,pn=True)

	cmds.parent(ikFoot_handle_name, mDagPath_footBallIKLoc.fullPathName())
	cmds.select(ikFoot_handle_name)
	cmds.makeIdentity(apply=True,t=True,n=False,pn=True)
	
	cmds.parent(ikToe_handle_name, mDagPath_toeIKLoc.fullPathName())
	cmds.select(ikToe_handle_name)
	cmds.makeIdentity(apply=True,t=True,n=False,pn=True)

	cmds.select(mDagPath_ankleIKLoc.fullPathName())
	cmds.makeIdentity(apply=True,t=True,n=False,pn=True)
	cmds.select(mDagPath_toeIKLoc.fullPathName())
	cmds.makeIdentity(apply=True,t=True,n=False,pn=True) 
	cmds.select(mDagPath_footBallIKLoc.fullPathName()) 
	cmds.makeIdentity(apply=True,t=True,n=False,pn=True)

	# -------------------------- Step 5: Setup Pole Vector constraint for Knee IK

	# ---- a. Create and Position Pole vector control
	poleVectorName = kneeIKJnt.partialPathName().replace("|","")
	mDagPath_poleVector, mObj_poleVector = ml.CreateNode(name = poleVectorName + "_poleV", type = 'kLocator')
	ml.CopyTransforms(kneeIKJnt, mDagPath_poleVector, OpenMaya.MSpace.kWorld, False)
	#offsetTranslation = ml.GetTranslation(mObj = kneeIKJnt.node())
	#offsetTranslation.z += 3
	ml.SetTranslation(mDagPath_poleVector, ml.GetTranslation(mObj = kneeIKJnt.node()))
	ml.SetRotation(mDagPath_poleVector, OpenMaya.MQuaternion())

	# ---- b. Place Pole vector control under Root joint
	cmds.parent(mDagPath_poleVector.fullPathName(), mDagPath_hipParent.fullPathName())

	# ---- c. Create Pole Vector constraint
	cmds.select(cl=True)
	cmds.select(mDagPath_poleVector.fullPathName())
	cmds.select(ikLeg_handle_name, tgl = True)
	cmds.poleVectorConstraint(weight=1)

	mDagPathArrayNewJnts = OpenMaya.MDagPathArray()
	for i in range(mDagpathArrayJnts.length()):
		if i == heelIndex:
			pass
		else:
			mDagPathArrayNewJnts.append(mDagpathArrayJnts[i])

	# ------------------------- Step 6: Create IKFKBlend node and attach joints

	mDagPath_ikFKBlend = ConnectWithIKFKBlendNode(mDagPathArray_ikrot = mDagpathArrayIKJnts, mDagPathArray_iktrans = mDagpathArrayIKJnts,
												  mDagPathArray_fkrot = mDagPathArray_ctrls, mDagPathArray_fktrans = mDagPathArray_grp,
												  mDagPathArray_outrot = mDagPathArrayNewJnts, mDagPathArray_outtrans = None)



# def BreakConnectionOfSelectedHierarchy(channels = ["tx","ty","tz"]):
#	 selectionList = OpenMaya.MSelectionList()
#	 OpenMaya.MGlobal.getActiveSelectionList( selectionList )
#	 selectionIter = OpenMaya.MItSelectionList( selectionList )

#	 dnNodeFn = OpenMaya.MFnDependencyNode()
#	 dagNodeFn = OpenMaya.MFnDependencyNode()
#	 dnGraphNodeFn = OpenMaya.MFnDependencyNode()

#	 while not selectionIter.isDone():
#		 dnObject = OpenMaya.MObject()
#		 selectionIter.getDependNode( dnObject )
#		 dnNodeFn.setObject( dnObject )
#		 dagIter = OpenMaya.MItDag(OpenMaya.MItDag.kBreadthFirst, OpenMaya.MFn.kNurbsCurve)
#		 dagIter.reset( dnObject )
#		 while not dagIter.isDone():
#			 mObj_current = dagIter.currentItem()
#			 mFnDagNode = OpenMaya.MFnDagNode(mObj_current)
#			 mDagPath = OpenMaya.MDagPath()
#			 mFnDagNode.getPath(mDagPath)
#			 mDagPath.pop()
#			 print(mDagPath.fullPathName())
#			 for channel in channels:
#				 mel.eval("CBdeleteConnection \"" + mDagPath.fullPathName() + "."+ channel +"\";")		   
#			 dagIter.next()
#		 selectionIter.next()





# mDagPathArray_joints = meshl.GetSelected()
# mDagPath_ctrlCurveGrp, mObj_ctrlCurveGrp = ml.CreateNode("CtrlCurve_grp", 'kTransform')
# cmds.xform(mDagPath_ctrlCurveGrp.fullPathName(), cp = True)
# mDagPath_locatorGrp, mObj_locatorGrp = ml.CreateNode("Locator_grp", 'kTransform')

# CreateRibbonSetup(mDagPathArray_joints, mDagPath_ctrlCurveGrp, mDagPath_locatorGrp, curveZOffset = 2.0)
