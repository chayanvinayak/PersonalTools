import maya.OpenMaya as OpenMaya
import maya.cmds as cmds
import maya.mel as mel
import math


def Set_TPose_Rotations_Based_On_Next_KeyFrame():
	'''
	This function sets the rotation for T-pose based on next keyed-frame 
	(iterating from the selected joint)
	so that it remains T-pose and the animation between T-post and next keyed-frame is smooth/joints dont loop multiple times

	if keyedFrame rotation-x is -350 T-pose rotation will become -360
	if                          -10                                 0
    if                           300                              360
	'''
				
	mObject = OpenMaya.MObject()
	mSelectionList = OpenMaya.MSelectionList()
	OpenMaya.MGlobal.getActiveSelectionList(mSelectionList)
	mSelectionList.getDependNode(0,mObject)
	dagIterator = OpenMaya.MItDag( OpenMaya.MItDag.kDepthFirst,OpenMaya.MFn.kJoint)
	dagIterator.reset(mObject,OpenMaya.MItDag.kDepthFirst)
	dagNodeFn = OpenMaya.MFnDagNode()
	currentFrame = cmds.currentTime(q=True)

	while(not dagIterator.isDone()):			
		currentObj = dagIterator.currentItem()
		dagNodeFn.setObject( currentObj )
		name = dagNodeFn.name()
		type = currentObj.apiTypeStr()
		path = dagNodeFn.fullPathName()
		
		mFnDependNode = OpenMaya.MFnDependencyNode(currentObj)
		for prop in ["rotateX", "rotateY", "rotateZ"]:
			mPlug = mFnDependNode.findPlug(prop)
			value = math.degrees(mPlug.asDouble())
			initVal = 0
			if value < -180:
				initVal = -360
			elif value > -180 and value < 180:
				initVal = 0
			else:
				initVal = 360
			initVal = math.radians(initVal)
			print(name + " : " + prop + " : " + str(value) + " : " + str(initVal))
			cmds.currentTime(0,e=True)
			mPlug.setDouble(initVal)
			cmds.currentTime(currentFrame,e=True)
			
		dagIterator.next()







def Setup_RhymeScene_For_Redshift_Rendering():
	'''
	This function sets the resolution and redshift properties for 4k rendering
	
	'''
    cmds.optionVar(sv=("workingUnitTime", "30fps"))
    cmds.currentUnit(t="30fps")
    cmds.setAttr("redshiftOptions.primaryGIEngine",4)
    cmds.setAttr("redshiftOptions.secondaryGIEngine",2)
    cmds.setAttr("redshiftOptions.unifiedMaxSamples",256)
    cmds.setAttr("redshiftOptions.unifiedAdaptiveErrorThreshold",0.001)
    cmds.setAttr("redshiftOptions.multipleScatteringSamplesOverrideEnable",1)
    cmds.setAttr("redshiftOptions.multipleScatteringSamplesOverrideReplace",1024)
    cmds.setAttr("redshiftOptions.percentageOfGPUMemoryToUse",95)
    cmds.setAttr("redshiftOptions.maxNumGPUMBForIrradiancePointCloudHierarchy",4096)
    cmds.setAttr("redshiftOptions.maxNumGPUMBForForICPHierarchy",1024)
    cmds.setAttr("redshiftOptions.percentageOfFreeMemoryUsedForTextureCache",50)
    cmds.setAttr("redshiftOptions.maxNumGPUMBForTextureCache",2048)
    cmds.setAttr("defaultResolution.width",4096)
    cmds.setAttr("defaultResolution.height",2306)



