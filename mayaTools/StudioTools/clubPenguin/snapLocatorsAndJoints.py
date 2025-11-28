import maya.OpenMaya as OpenMaya
import maya.cmds as cmds
def listJoints():
	dagIterator = OpenMaya.MItDag(OpenMaya.MItDag.kDepthFirst, OpenMaya.MFn.kJoint)
	dagNodeFn = OpenMaya.MFnDagNode()
	mObjJoints = []
	mDagPathJoints = []
	while( not dagIterator.isDone()):
		currentObj = dagIterator.currentItem()
		mDagPath_joint = OpenMaya.MDagPath()
		dagIterator.getPath(mDagPath_joint)
		
		mObjJoints.append(currentObj)
		mDagPathJoints.append(mDagPath_joint)
		
		dagNodeFn.setObject(currentObj)
		name = dagNodeFn.name()
		type = currentObj.apiTypeStr()
		path = dagNodeFn.fullPathName()
		dagIterator.next()
	return mObjJoints,mDagPathJoints
		
		
		
		
def attachLocator(mObjJoints):
	mObjLocators = []
	for i in xrange(len(mObjJoints)):
		
		mFnDagNodeJoint = OpenMaya.MFnDagNode(mObjJoints[i])
		jointName = mFnDagNodeJoint.fullPathName()
		locatorName =  jointName.replace("|","_")
		#print locatorName
		# Creating Locator
		# MTypeId of Locator shape node is : 1280262996
		mDagMod = OpenMaya.MDagModifier()
		mObjLocator = mDagMod.createNode(OpenMaya.MTypeId(1280262996))
		mDagMod.renameNode(mObjLocator, locatorName)
		mDagMod.doIt()
		
		mObjLocators.append(mObjLocator)
		
		
		mFnDagNode_joints = OpenMaya.MFnDagNode(mObjJoints[i])
		
		mDagPath_joint = mFnDagNode_joints.dagPath()
		mFnTransform_joint = OpenMaya.MFnTransform(mDagPath_joint)
		jointTranslation = mFnTransform_joint.getTranslation(OpenMaya.MSpace.kWorld)
		
		
		try:
			mFnDagNode_locator = OpenMaya.MFnDagNode(mObjLocator)		
			mDagPath_locator = mFnDagNode_locator.dagPath()
			mFnTransform_locator = OpenMaya.MFnTransform(mDagPath_locator)
			mFnTransform_locator.setTranslation(jointTranslation,OpenMaya.MSpace.kWorld)
		except:
			print sys.exc_info()
			mFnTransform_locator = OpenMaya.MFnTransform(mObjLocator)
			mFnTransform_locator.setTranslation(jointTranslation,OpenMaya.MSpace.kObject)		
			
	return mObjLocators
		
def snapLocators(mObject_locators,dagPaths_joints):
	for i in xrange(len(mObject_locators)):
		mFnTransform_locator = OpenMaya.MFnTransform(mObject_locators[i])
		locatorTranslation = mFnTransform_locator.getTranslation(OpenMaya.MSpace.kObject)		
		
		mFnTransform_joint = OpenMaya.MFnTransform(dagPaths_joints[i])
		jointTranslation = mFnTransform_joint.setTranslation(locatorTranslation,OpenMaya.MSpace.kWorld)
		
		

	
	
# How to use the script
# Call following to lines to create locators on the joints 	

mObject_joints, dagPaths_joints = listJoints()
mObject_locators = attachLocator(dagPaths_joints)

# Call following line to snap joints back to locators

snapLocators(mObject_locators,dagPaths_joints)