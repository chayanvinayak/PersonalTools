'''
Add a callback on the selection of Elbow joint:

1. When Elbow joint is selected : Switch to FK
		 - attach pole vector controller to the elbow joint ( apply matrix of elbow joint to the controller )
		 
		 
2. When Elbow joint is de-select : Switch to IK
'''
'''
Callback are the way of linking a functions with a specific event and watch for the occurrence of event all the time.
In other words it allows you to register certain functions against specific events.
 - they are like listeners in Java.
 - they are like triggers in Oracle.

Base Class for the CallBack is MMessage 


'''
import maya.OpenMaya as OpenMaya

class Callback(OpenMaya.MDagModifier):
	def __init__(self,handle,joint1,joint2,poleVector):
		self.idCallback = OpenMaya.MEventMessage.addEventCallback("SelectionChanged",self.callbackFunc)
		self.handle = handle
		self.joint1 = joint1
		self.joint2 = joint2
		self.pole   = poleVector
		
	def __del__(self):
		self.remove()
		#OpenMaya.MCommandMessage.removeCallback(self.idCallback)
	
	def remove(self):
		OpenMaya.MCommandMessage.removeCallback(self.idCallback)
	
	def callbackFunc(self,*args):
		# 1. Find active selection in the scene
		mSel = OpenMaya.MSelectionList()
		OpenMaya.MGlobal.getActiveSelectionList(mSel)
		mItSelectionList = OpenMaya.MItSelectionList(mSel,OpenMaya.MFn.kDagNode)
		mode = "fk"
		activeEffector = OpenMaya.MObject()
		activeHandle = OpenMaya.MObject()
		
		mFnDependencyNode = OpenMaya.MFnDependencyNode()
		while(not mItSelectionList.isDone()):
			mObj = OpenMaya.MObject()
			mItSelectionList.getDependNode(mObj)
			
			# If effector itself is selected
			if mObj.apiTypeStr() == "kIkEffector":
				activeEffector = mObj
				mode = "ik"
				break
			
			mFnDependencyNode.setObject(mObj)
			mPlugArray_joint = OpenMaya.MPlugArray()
			mFnDependencyNode.getConnections(mPlugArray_joint)
			
			# If effector is connected to selected object
			for i in xrange(mPlugArray_joint.length()):
				mPlug_joint = mPlugArray_joint[i]
				mPlugArray2 = OpenMaya.MPlugArray()
				mPlug_joint.connectedTo(mPlugArray2,True,True)
				mPlug2 = mPlugArray2[0]
				if mPlug2.node().apiTypeStr() == "kIkEffector":
					activeEffector = mPlug2.node()
					mode = "ik"
					break
			mItSelectionList.next()
		
		# Find Ik-handle 
		
		mFnDependencyNode.setObject(activeEffector)
		mPlugArray_effector = OpenMaya.MPlugArray()
		mFnDependencyNode.getConnections(mPlugArray_effector)
		for i in xrange(mPlugArray_effector.length()):
			mPlug_effector = mPlugArray_effector[i]
			mPlugArray2 = OpenMaya.MPlugArray()
			mPlug_effector.connectedTo(mPlugArray2,True,True)
			mPlug2 = mPlugArray2[0]
			print mPlug2.node().apiTypeStr()
			if mPlug2.node().apiTypeStr() == "kIkHandle":
				activeHandle = mPlug2.node()
				break
		print mode
				
		# 3. If mode = 1 then :
		#      -  Switch to IK 
		#      -  Hide Pole Vector
		#      -  Connect Pole Vector World Matrix to joint2 World Matrix
		
		#   It mode = 0 then :
		#      - Switch to FK
		#      - Unhide Pole Vector
		
		mFnDependNodeHandle = OpenMaya.MFnDependencyNode(activeHandle)
		mPlug_blendAttr = mFnDependNodeHandle.findPlug("ikBlend")
		
		'''
		mdagPath_pole = OpenMaya.MDagPath()
		mSel.add(self.pole)
		mSel.getDagPath(1,mdagPath_pole)
		mFnTransform_pole = OpenMaya.MFnTransform(mdagPath_pole)
		
		
		mdagPath_joint2 = OpenMaya.MDagPath()
		mSel.add(self.joint2)
		mSel.getDagPath(2,mdagPath_joint2)
		mFnTransform_joint2 = OpenMaya.MFnTransform(mdagPath_joint2)
		'''
		print mode
		if mode=="fk":
			mPlug_blendAttr.setInt(0)
		else:
			#mFnTransform_pole.setTranslation(mFnTransform_joint2.getTranslation(OpenMaya.MSpace.kWorld),OpenMaya.MSpace.kWorld)
			mPlug_blendAttr.setInt(1)
	
		#print mFnDependNodeHandle.name()
		
		
	def showAllEvents(self):
		eventNames = []
		OpenMaya.MEventMessage.getEventNames(eventNames)
		for i in eventNames:
			print i

#c = Callback("ikHandle","joint1","joint2","poleVector")
#c.remove()