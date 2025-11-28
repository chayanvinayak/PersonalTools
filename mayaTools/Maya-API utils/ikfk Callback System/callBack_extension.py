# =====================================================================
# Author : Chayan Vinayak
# Copyright Chayan Vinayak
#
# =====================================================================

import sys
import maya.OpenMaya as OpenMaya
import maya.OpenMayaAnim as OpenMayaAnim
import maya.OpenMayaMPx as OpenMayaMPx
#import pdb; pdb.set_trace()
nodeName = "CVGKNode"
nodeId = OpenMaya.MTypeId(0x100fff)

class CVG(OpenMayaMPx.MPxNode):
	idCallback = []
	ikHandles = []
	joint1 = OpenMaya.MObject()
	joint2 = OpenMaya.MObject()
	joint3 = OpenMaya.MObject()
	
	activeEffector = OpenMaya.MObject()
	activeHandle = OpenMaya.MObject()
	activePoleVector = OpenMaya.MObject()
	activePoleVectorControl = OpenMaya.MObject()
	autoKeyChildJoints = OpenMaya.MObject()
	callBackAdded = False
		
	def __init__(self):
		OpenMayaMPx.MPxNode.__init__(self)
		# Event Callback 
		self.idCallback.append(["",OpenMaya.MEventMessage.addEventCallback("SelectionChanged",self.callbackFunc)])
		# DG Callback 
		self.idCallback.append(["",OpenMaya.MDGMessage.addNodeRemovedCallback(self.remove,"dependNode")])
		#self.idCallback.append(["",OpenMayaAnim.MAnimMessage.addAnimCurveEditedCallback(self.addanimCurveCallback)])
		#self.idCallback.append(OpenMayaAnim.MAnimMessage.addAnimCurveEditedCallback(self.ikHandle_animCallbackFunc))
		
	def callbackFunc(self,*args):
		print "IK-FK Setup ready"
		# 1. Find active selection in the scene
		mSel = OpenMaya.MSelectionList()
		OpenMaya.MGlobal.getActiveSelectionList(mSel)
		mItSelectionList = OpenMaya.MItSelectionList(mSel,OpenMaya.MFn.kDagNode)
		mode = "fk"
		
		mFnDependencyNode = OpenMaya.MFnDependencyNode()
		
		# 2. Find IK-Effector		
		while(not mItSelectionList.isDone()):
			mObj = OpenMaya.MObject()
			mItSelectionList.getDependNode(mObj)		  
			# If effector itself is selected
			if mObj.apiTypeStr() == "kIkEffector":
				self.activeEffector = mObj
				mode = "ik"
				break
			# If control curve is selected
			if self.activePoleVectorControl.apiTypeStr() != "kInvalid":
				if OpenMaya.MFnTransform(mObj).fullPathName() == OpenMaya.MFnTransform(self.activePoleVectorControl).fullPathName():
					mode = "ik"
					print mode
					break				
			mFnDependencyNode.setObject(mObj)
			mPlugArray_joint = OpenMaya.MPlugArray()
			mFnDependencyNode.getConnections(mPlugArray_joint)
			# Check If effector is connected to selected object
			for i in xrange(mPlugArray_joint.length()):
				mPlug_joint = mPlugArray_joint[i]
				mPlugArray2 = OpenMaya.MPlugArray()
				mPlug_joint.connectedTo(mPlugArray2,True,True)
				mPlug2 = mPlugArray2[0]
				if mPlug2.node().apiTypeStr() == "kIkEffector":
					self.activeEffector = mPlug2.node()
					mode = "ik"
					break
	
				mItSelectionList.next()
			
			# 3. Find IK-Handle		 
			''' If IK-Effector is found then :
				- find IK-Handle
			'''  
			if self.activeEffector.apiTypeStr() == "kIkEffector":
				mFnDependencyNode.setObject(self.activeEffector)
				mPlugArray_effector = OpenMaya.MPlugArray()
				mFnDependencyNode.getConnections(mPlugArray_effector)
				for i in xrange(mPlugArray_effector.length()):
					mPlug_effector = mPlugArray_effector[i]
					mPlugArray2 = OpenMaya.MPlugArray()
					mPlug_effector.connectedTo(mPlugArray2,True,True)
					mPlug2 = mPlugArray2[0]
					if mPlug2.node().apiTypeStr() == "kIkHandle":
						self.activeHandle = mPlug2.node()
						break
				
				''' If IK-Handle is found then :
					- find IK-Blend Plug
					- find IK-PoleVector 
				'''				 
				
				if self.activeHandle.apiTypeStr() == "kIkHandle": 
					# 4 a. Find IK-Handle Plugs					
					
					# add Ik-handle to self.ikHandles if it doesn'y exist already
					mFnTransform_handle = OpenMaya.MFnTransform(self.activeHandle)
					mDagPath_handle = OpenMaya.MDagPath()
					mFnTransform_handle.getPath(mDagPath_handle)
					mFnTransform_handle = OpenMaya.MFnTransform(mDagPath_handle)
					ikHandleName = mFnTransform_handle.fullPathName()
					ikHandleExist = False
					for i in xrange(len(self.ikHandles)):
						if ikHandleName in self.ikHandles[i][0]:
							ikHandleExist= True
							break
					if ikHandleExist == False: 
						print "pushed : "+ikHandleName
						self.ikHandles.append([ikHandleName,self.activeHandle])					
					
					# make all attribute of IK-handle "unKeyable" and hidden from Channel box besides "visibility"		
					#"translateX","translateY","translateZ",											 
					attributes = ["ikBlend","rotateX","rotateY","rotateZ","scaleX","scaleY","scaleZ","offset","roll","twist"]
					self.setPlugs(self.activeHandle,attributes,"disable")	

					# IK-Blend attribute
					mFnDependNodeHandle = OpenMaya.MFnDependencyNode(self.activeHandle)
					mPlug_IkBlendAttr = mFnDependNodeHandle.findPlug("ikBlend")
					
					# 5. Find Pole Vector Constraint
					mFnDependencyNode.setObject(self.activeHandle)
					mPlugArray_handle = OpenMaya.MPlugArray()
					mFnDependencyNode.getConnections(mPlugArray_handle)
					for i in xrange(mPlugArray_handle.length()):
						mPlug_handle = mPlugArray_handle[i]
						mPlugArray2 = OpenMaya.MPlugArray()
						mPlug_handle.connectedTo(mPlugArray2,True,True)
						mPlug2 = mPlugArray2[0]
						if mPlug2.node().apiTypeStr() == "kPoleVectorConstraint":
							self.activePoleVector = mPlug2.node()
							break
	
					
					''' If IK-PoleVector is found then :
						- find IK-PoleVector Control Curve
					'''
									   
					if self.activePoleVector.apiTypeStr() == "kPoleVectorConstraint": 
						# 6. Find Curve controlling Pole Vector
						mFnDependencyNode.setObject(self.activePoleVector)
						mPlugArray_handle = OpenMaya.MPlugArray()
						mFnDependencyNode.getConnections(mPlugArray_handle)
						for i in xrange(mPlugArray_handle.length()):
							mPlug_handle = mPlugArray_handle[i]
							mPlugArray2 = OpenMaya.MPlugArray()
							mPlug_handle.connectedTo(mPlugArray2,True,True)
							mPlug2 = mPlugArray2[0]
							if mPlug2.node().apiTypeStr() == "kTransform":
								self.activePoleVectorControl = mPlug2.node()
								break 
							  
						''' If IK-PoleVector Control Curve is found then :
							- find middle joint of joint change, to which this control should be attached.
						'''		   
						if self.activePoleVectorControl.apiTypeStr() == "kTransform":  
							# 7. Find Joint2 of the chain.
							# 7. a : find joint connected to IK-Effector - call it : Joint3
							# 7. b : find joint connected to IK-Handle   - call it : Joint1
							# 7. c : find joint connected to Joint1 and Joint3 - call it Joint2
														 
							# 7. a : find joint connected to IK-Effector - call it : Joint3					
							mFnDependencyNode.setObject(self.activeEffector)
							mPlugArray_effector = OpenMaya.MPlugArray()
							mFnDependencyNode.getConnections(mPlugArray_effector)
							for i in xrange(mPlugArray_effector.length()):
								mPlug_effector = mPlugArray_effector[i]
								mPlugArray2 = OpenMaya.MPlugArray()
								mPlug_effector.connectedTo(mPlugArray2,True,True)
								mPlug2 = mPlugArray2[0]
								if mPlug2.node().apiTypeStr() == "kJoint":
									self.joint3 = mPlug2.node()
									break
							# 7. b : find joint connected to IK-Handle   - call it : Joint1				  
							mFnDependencyNode.setObject(self.activeHandle)
							mPlugArray_handle = OpenMaya.MPlugArray()
							mFnDependencyNode.getConnections(mPlugArray_handle)
							for i in xrange(mPlugArray_handle.length()):
								mPlug_handle = mPlugArray_handle[i]
								mPlugArray2 = OpenMaya.MPlugArray()
								mPlug_handle.connectedTo(mPlugArray2,True,True)
								mPlug2 = mPlugArray2[0]
								if mPlug2.node().apiTypeStr() == "kJoint":
									self.joint1 = mPlug2.node()
									break
							
							# make all attribute of pole vector control "unKeyable" and hidden from Channel box besides "visibility"		 
							attributes = ["translateX","translateY","translateZ","rotateX","rotateY","rotateZ","scaleX","scaleY","visibility",]
							mFnDependNode_poleVControl = OpenMaya.MFnDependencyNode(self.activePoleVectorControl)
							for attrib in attributes:		
								mPlug = mFnDependNode_poleVControl.findPlug(attrib)
								mPlug.setKeyable(0)
								mPlug.setChannelBox(0) 	
							 
							# 7. c : find joint connected to Joint1 and Joint3 - call it Joint2
							'''
							Find joints connected to Joint1 , and if any joint which is connected to Joint1 is also connected to Joint3
							then it is Joint2					   
							'''
							# MObjectArray() breaks -> python array is better
							mObj_joint1Connections = []#OpenMaya.MObjectArray()
							mObj_joint3Connections = []#OpenMaya.MObjectArray()
							
							# Collect child Joints connected to Joint1
							mFnDependencyNode.setObject(self.joint1)
							mPlugArray_joint1 = OpenMaya.MPlugArray()
							mPlug_joint1Scale = mFnDependencyNode.findPlug("scale")
							mPlug_joint1Scale.connectedTo(mPlugArray_joint1,True,True)				   
							for i in xrange(mPlugArray_joint1.length()):
								if mPlugArray_joint1[i].node().apiTypeStr() == "kJoint":
									mObj_joint1Connections.append(mPlugArray_joint1[i].node()) 
									 
							# Collect parent Joints connected to Joint3
							mFnDependencyNode.setObject(self.joint3)
							mPlugArray_joint3 = OpenMaya.MPlugArray()
							mPlug_joint3Scale = mFnDependencyNode.findPlug("inverseScale")
							mPlug_joint3Scale.connectedTo(mPlugArray_joint3,True,True)					  
							for i in xrange(mPlugArray_joint3.length()):
								if mPlugArray_joint3[i].node().apiTypeStr() == "kJoint":
									mObj_joint3Connections.append(mPlugArray_joint3[i].node())													   
	
			  
							mFnTransform_temp1 = OpenMaya.MFnTransform()
							mFnTransform_temp3 = OpenMaya.MFnTransform()
							
							for i in xrange(len(mObj_joint1Connections)):
								for j in xrange(len(mObj_joint3Connections)):
									mFnTransform_temp1.setObject(mObj_joint1Connections[i]) 
									mFnTransform_temp3.setObject(mObj_joint3Connections[j])
									if mFnTransform_temp1.fullPathName() == mFnTransform_temp3.fullPathName():
										self.joint2 = mObj_joint3Connections[j]
										break

			if self.activeEffector.apiTypeStr() == "kIkEffector":
				# Control curve 'visibility' plug
				if self.activePoleVectorControl.apiTypeStr() != "kInvalid":
					mPlug_controlCurveVisibility = OpenMaya.MFnTransform(self.activePoleVectorControl).findPlug("visibility")
				
				
				if mode=='fk':
					# Because fk is the default mode, even if IK-handle does not exist it will try to set the plug
					try:
						mPlug_IkBlendAttr.setBool(False)
						mPlug_controlCurveVisibility.setBool(False)
						
						# snap IK Handle to joint3
						mFnTransform_activeHandle = OpenMaya.MFnTransform(self.activeHandle)
						mFnTransform_joint3 = OpenMaya.MFnTransform(self.joint3)
						
						# Reading MDagPath from MObject.
						mDagPath_joint3 = OpenMaya.MDagPath()
						mFnTransform_joint3.getPath(mDagPath_joint3)
						mFnTransform_joint3.setObject(mDagPath_joint3)
											
						mDagPath_activeHandle = OpenMaya.MDagPath()
						mFnTransform_activeHandle.getPath(mDagPath_activeHandle)
						mFnTransform_activeHandle.setObject(mDagPath_activeHandle)				   

						mFnTransform_activeHandle.setTranslation(mFnTransform_joint3.getTranslation(OpenMaya.MSpace.kWorld),OpenMaya.MSpace.kWorld)						
						
					except:
						pass
				else:
					if self.joint2.apiTypeStr() == "kJoint":
						mFnTransform_poleControl = OpenMaya.MFnTransform(self.activePoleVectorControl)
						mFnTransform_joint2 = OpenMaya.MFnTransform(self.joint2)
						
						# Reading MDagPath from MObject.
						mDagPath_joint2 = OpenMaya.MDagPath()
						mFnTransform_joint2.getPath(mDagPath_joint2)
						mFnTransform_joint2.setObject(mDagPath_joint2)
											
						mDagPath_poleControl = OpenMaya.MDagPath()
						mFnTransform_poleControl.getPath(mDagPath_poleControl)
						mFnTransform_poleControl.setObject(mDagPath_poleControl)				   
												
						#joint2_transform = mFnTransform_joint2.getTranslation(OpenMaya.MSpace.kWorld)
						#newTransform = OpenMaya.MVector(joint2_transform[0],joint2_transform[1],joint2_transform[2])
						#mFnTransform_poleControl.setTranslation(newTransform,OpenMaya.MSpace.kWorld)
						mFnTransform_poleControl.setTranslation(mFnTransform_joint2.getTranslation(OpenMaya.MSpace.kWorld),OpenMaya.MSpace.kWorld)
						
						try:
							mPlug_controlCurveVisibility.setBool(True)
						except:
							pass
					mPlug_IkBlendAttr.setBool(True)
					

			# 8. Add a Callback on IK-handles "visibility" attribute					
			mFnDependNode = OpenMaya.MFnDependencyNode(self.thisMObject())
			mPlug_autoKey = mFnDependNode.findPlug("autoKeyChain")
			if mPlug_autoKey.asBool() == True:
				print "Auto Key"
				mPlug_visibility_ikHandle = mFnDependNodeHandle.findPlug("visibility")
				mPlugArray = OpenMaya.MPlugArray()
				mPlug_visibility_ikHandle.connectedTo(mPlugArray,True,False)
				mFnAnimCurve = OpenMayaAnim.MFnAnimCurve()
				mObj_animCurve_ikHandle = OpenMaya.MObject()
				mTime_currentTime = OpenMayaAnim.MAnimControl.currentTime()
				callbackExist= False
				curveName = ""						
				# If animation curve is already attached then addKeyFrame on it 
				# Else create an animation curve and add keyFrame on it
				try:
					if "kAnimCurve" in mPlugArray[0].node().apiTypeStr():
						mFnAnimCurve.setObject(mPlugArray[0].node())
						curveName = mFnAnimCurve.name()
						print "Anim Curve Exists" + " : " + curveName

				except:
					mObj_animCurve_ikHandle = mFnAnimCurve.create(mPlug_visibility_ikHandle)
					curveName = OpenMaya.MFnDependencyNode(mObj_animCurve_ikHandle).name()
					print "Anim Curve Created" + " : " + curveName
					#mFnAnimCurve = OpenMayaAnim.MFnAnimCurve(mFnAnimCurve.create(mPlug) )
				
				for i in xrange(len(self.idCallback)):
					if curveName in self.idCallback[i][0]:
						callbackExist= True
						break
				if callbackExist == False:
					self.idCallback.append([curveName,OpenMayaAnim.MAnimMessage.addNodeAnimKeyframeEditedCallback(mObj_animCurve_ikHandle,self.ikHandle_animCallbackFunc)])
					print "Callback added on : " +  curveName
				mPlug_visibility_ikHandle.setBool(True)

			
			
				# 9. Add a Callback on PoleVector "scaleZ" attribute (because "visibility" is controled based on IK-FK mode)					
				mFnDependNodePoleVector = OpenMaya.MFnDependencyNode(self.activePoleVectorControl)
				mPlug_visibility_pvControl = mFnDependNodePoleVector.findPlug("scaleZ")
				mPlugArray = OpenMaya.MPlugArray()
				mPlug_visibility_pvControl.connectedTo(mPlugArray,True,False)
				mFnAnimCurve = OpenMayaAnim.MFnAnimCurve()
				mObj_animCurve_pVControl = OpenMaya.MObject()
				mTime_currentTime = OpenMayaAnim.MAnimControl.currentTime()
				callbackExist= False
				curveName = ""						
				# If animation curve is already attached then addKeyFrame on it 
				# Else create an animation curve and add keyFrame on it
				try:
					if "kAnimCurve" in mPlugArray[0].node().apiTypeStr():
						mFnAnimCurve.setObject(mPlugArray[0].node())
						curveName = mFnAnimCurve.name()
						print "Anim Curve Exists" + " : " + curveName

				except:
					mObj_animCurve_pVControl = mFnAnimCurve.create(mPlug_visibility_pvControl)
					curveName = OpenMaya.MFnDependencyNode(mObj_animCurve_pVControl).name()
					print "Anim Curve Created" + " : " + curveName
					#mFnAnimCurve = OpenMayaAnim.MFnAnimCurve(mFnAnimCurve.create(mPlug) )
				
				for i in xrange(len(self.idCallback)):
					if curveName in self.idCallback[i][0]:
						callbackExist= True
						break
				if callbackExist == False:
					self.idCallback.append([curveName,OpenMayaAnim.MAnimMessage.addNodeAnimKeyframeEditedCallback(mObj_animCurve_pVControl,self.poleVC_animCallbackFunc)])
					print "Callback added on : " +  curveName
				mPlug_visibility_pvControl.setBool(True)

				
									

	def poleVC_animCallbackFunc(self,*args,**kwargs):
		mFnDependNode = OpenMaya.MFnDependencyNode(self.thisMObject())
		mPlug_autoKey = mFnDependNode.findPlug("autoKeyChain")
		if mPlug_autoKey.asBool() == True:
			print "Auto Key"
			mSel = OpenMaya.MSelectionList()
			OpenMaya.MGlobal.getActiveSelectionList(mSel)
			mItSelectionList = OpenMaya.MItSelectionList(mSel,OpenMaya.MFn.kDagNode)
			mObj = OpenMaya.MObject()
			mItSelectionList.getDependNode(mObj)

			# Callbackfunc is not executed atleast once.
			if self.activeHandle.apiTypeStr() == 'kInvalid':
				self.callbackFunc()
			# if IK-Handle is selected 
			if OpenMaya.MFnTransform(mObj).fullPathName() == OpenMaya.MFnTransform(self.activePoleVectorControl).fullPathName():
				print "active pole vector control"
				mObjArray = args[0]
				try:
					for i in xrange(mObjArray.length()):
						mFnDependNode = OpenMaya.MFnDependencyNode(mObjArray[i])
						print mFnDependNode.name() + " : " + mObjArray[i].apiTypeStr()
				except:
					mFnDependNode = OpenMaya.MFnDependencyNode(mObjArray)
					print mFnDependNode.name() + " : " + mObjArray.apiTypeStr()					


				# Step 2 : Add key on joint1, joint2 and joint3					
				mFnDependNode_joints = OpenMaya.MFnDagNode()
				for joint in [self.joint1,self.joint3,self.joint2]:
					try:			
						mFnDependNode_joints.setObject(joint)
						attributes = ["translateX","translateY","translateZ","rotateX","rotateY","rotateZ","scaleX","scaleY","scaleZ","visibility"]
						for attrib in attributes: 
							mPlug_jointAttr = mFnDependNode_joints.findPlug(attrib)
							mPlugArray = OpenMaya.MPlugArray()
							mPlug_jointAttr.connectedTo(mPlugArray,True,False)
							mFnAnimCurve_joint = OpenMayaAnim.MFnAnimCurve()
							value = mPlug_jointAttr.asDouble()
							# If animation curve is already attached then addKeyFrame on it 
							# Else create an animation curve and add keyFrame on it
							try: 
								if "kAnimCurve" in mPlugArray[0].node().apiTypeStr():
									mFnAnimCurve_joint.setObject(mPlugArray[0].node())
									print "Anim Curve Exists : "+ mFnAnimCurve_joint.name()
							except:
								# mAnimCurve.create(mPlug_jointAttr ) - does not work
								mFnAnimCurve_joint = OpenMayaAnim.MFnAnimCurve(mFnAnimCurve_joint.create(mPlug_jointAttr ) )
								print "Anim Curve Created : "+ mFnAnimCurve_joint.name()
							
							mTime_currentTime = OpenMayaAnim.MAnimControl.currentTime()
							try:		
								mFnAnimCurve_joint.addKeyframe(mTime_currentTime,value)#,mFnAnimCurve_joint.kTangentStep,mFnAnimCurve_joint.kTangentStep )
								print "KeyFrame Added"
							except:
								print "Could not add keyFrame on "+ mFnAnimCurve_joint.name()
					except:
						print sys.exc_info()
						print joint
								
	def ikHandle_animCallbackFunc(self,*args,**kwargs):
		mFnDependNode = OpenMaya.MFnDependencyNode(self.thisMObject())
		mPlug_autoKey = mFnDependNode.findPlug("autoKeyChain")
		if mPlug_autoKey.asBool() == True:
			print "Auto Key"
			mSel = OpenMaya.MSelectionList()
			OpenMaya.MGlobal.getActiveSelectionList(mSel)
			mItSelectionList = OpenMaya.MItSelectionList(mSel,OpenMaya.MFn.kDagNode)
			mObj = OpenMaya.MObject()
			mItSelectionList.getDependNode(mObj)
				
			# Callbackfunc is not executed atleast once.
			if self.activeHandle.apiTypeStr() == 'kInvalid':
				self.callbackFunc()
			# if IK-Handle is selected 
			if OpenMaya.MFnTransform(mObj).fullPathName() == OpenMaya.MFnTransform(self.activeHandle).fullPathName():
				mObjArray = args[0]
				try:
					for i in xrange(mObjArray.length()):
						mFnDependNode = OpenMaya.MFnDependencyNode(mObjArray[i])
						print mFnDependNode.name() + " : " + mObjArray[i].apiTypeStr()
				except:
					mFnDependNode = OpenMaya.MFnDependencyNode(mObjArray)
					print mFnDependNode.name() + " : " + mObjArray.apiTypeStr()					


				# Step 2 : Add key on joint1, joint2 and joint3					
				mFnDependNode_joints = OpenMaya.MFnDagNode()
				for joint in [self.joint1,self.joint3,self.joint2]:
					try:			
						mFnDependNode_joints.setObject(joint)
						attributes = ["translateX","translateY","translateZ","rotateX","rotateY","rotateZ","scaleX","scaleY","scaleZ","visibility"]
						for attrib in attributes: 
							mPlug_jointAttr = mFnDependNode_joints.findPlug(attrib)
							mPlugArray = OpenMaya.MPlugArray()
							mPlug_jointAttr.connectedTo(mPlugArray,True,False)
							mFnAnimCurve_joint = OpenMayaAnim.MFnAnimCurve()
							value = mPlug_jointAttr.asDouble()
							# If animation curve is already attached then addKeyFrame on it 
							# Else create an animation curve and add keyFrame on it
							try: 
								if "kAnimCurve" in mPlugArray[0].node().apiTypeStr():
									mFnAnimCurve_joint.setObject(mPlugArray[0].node())
									print "Anim Curve Exists : "+ mFnAnimCurve_joint.name()
							except:
								# mAnimCurve.create(mPlug_jointAttr ) - does not work
								mFnAnimCurve_joint = OpenMayaAnim.MFnAnimCurve(mFnAnimCurve_joint.create(mPlug_jointAttr ) )
								print "Anim Curve Created : "+ mFnAnimCurve_joint.name()
							
							mTime_currentTime = OpenMayaAnim.MAnimControl.currentTime()
							try:		
								mFnAnimCurve_joint.addKeyframe(mTime_currentTime,value)#,mFnAnimCurve_joint.kTangentStep,mFnAnimCurve_joint.kTangentStep )
								print "KeyFrame Added"
							except:
								print "Could not add keyFrame on "+ mFnAnimCurve_joint.name()
					except:
						print sys.exc_info()
						print joint
				
				'''
				attributes = ["translateX","translateY","rotateX","rotateY","rotateZ","translateZ","scaleX","scaleY","scaleZ","visibility","poleVectorX","poleVectorY","poleVectorZ"]
				mFnDependNode = OpenMaya.MFnDependencyNode(self.activeHandle)
				for attrib in attributes: 
					mPlug = mFnDependNode.findPlug(attrib)
					mPlugArray = OpenMaya.MPlugArray()
					mPlug.connectedTo(mPlugArray,True,False)
					mObj_attr = mPlug.attribute()
					mAnimCurve=""
					try:
						mFnAnimCurve = OpenMayaAnim.MFnAnimCurve()
						mFnAnimCurve.setObject(mPlugArray[0].node())
						mTime_currentTime = OpenMayaAnim.MAnimControl.currentTime()
						mScriptUtil = OpenMaya.MScriptUtil()
						keyIndex = mScriptUtil.asUintPtr()		
						#print mFnAnimCurve.find(mTime_currentTime,keyIndex)
						mFnAnimCurve.remove(mScriptUtil.getUint(keyIndex))
					except:
						#mAnimCurve = OpenMayaAnim.MFnAnimCurve()	
						#mObj_animCurve = mAnimCurve.create( mObj, mObj_attr ); 
						print "Could not remove key for : "+mPlugArray[0].name()
				'''

	def setPlugs(self,mObj,attributes,property= "Enable"):
		mFnDependNodeHandle = OpenMaya.MFnDependencyNode(mObj)
		if property.lower()== "enable":
			for attrib in attributes:		
				mPlug = mFnDependNodeHandle.findPlug(attrib)
				mPlug.setChannelBox(1)
				# setKeyable should come after setChannelBox
				mPlug.setKeyable(1)
		else:
			for attrib in attributes:		
				mPlug = mFnDependNodeHandle.findPlug(attrib)
				mPlug.setKeyable(0)
				mPlug.setChannelBox(0)  

	def remove(self,*args):
		try:
			# Check if this node exists in the scene
			OpenMaya.MSelectionList.add(self.thisMObject())
		except:
			# Remove callback 
			for i in xrange(len(self.idCallback)):
				callBack = self.idCallback.pop()
				try:
					OpenMaya.MEventMessage.removeCallback(callBack[1])
					#print str(i) + callBack[0] +  " Event Callback"					
					continue
				except:
					pass
				try:
					OpenMaya.MDGMessage.removeCallback(callBack[1])
					#print str(i) + callBack[0] + " Dependency Graph Callback"
					continue
				except:
					pass
				try:
					#OpenMayaAnim.MAnimMessage.removeCallback(callBack[1])
					OpenMaya.MMessage.removeCallback(callBack[1])
					#print str(i) + callBack[0] + " Anim Callback"
					continue
				except:
					pass
			# Restore IK-Handles
			attributes = ["ikBlend","rotateX","rotateY","rotateZ","scaleX","scaleY","scaleZ","offset","roll","twist"]
			print "IKs : "+ str(len(self.ikHandles))
			while (len(self.ikHandles)):
				print str(len(self.ikHandles))
				ik_mObj = self.ikHandles.pop(0)[1]		
				print ik_mObj	
				self.setPlugs(mObj = ik_mObj, attributes=attributes, property="enable")
				print OpenMaya.MFnDependencyNode(ik_mObj).name() 			
			print str(len(self.idCallback)) + " : callbacks in the background"

	'''
	def addanimCurveCallback(self,*args,**kwargs):
		mFnDependNode = OpenMaya.MFnDependencyNode(self.thisMObject())
		mPlug_autoKey = mFnDependNode.findPlug("autoKeyChain")
		if mPlug_autoKey.asBool() == True:
			print "Auto Key"
			mSel = OpenMaya.MSelectionList()
			OpenMaya.MGlobal.getActiveSelectionList(mSel)
			mItSelectionList = OpenMaya.MItSelectionList(mSel,OpenMaya.MFn.kDagNode)
			mObj = OpenMaya.MObject()
			mItSelectionList.getDependNode(mObj)
			mFnDependNode = OpenMaya.MFnDependencyNode(self.activeHandle)
			attribute = ["visibility"]
			mPlug = mFnDependNode.findPlug(attribute)
			mPlugArray = OpenMaya.MPlugArray()
			mPlug.connectedTo(mPlugArray,True,False)
			mFnAnimCurve = OpenMayaAnim.MFnAnimCurve()
			mObj_animCurve = OpenMaya.MObject()
			mTime_currentTime = OpenMayaAnim.MAnimControl.currentTime()
			
			# If animation curve is already attached then addKeyFrame on it 
			# Else create an animation curve and add keyFrame on it
			if mPlugArray.length()>0:
				if "kAnimCurve" in mPlugArray[0].node().apiTypeStr():
					mFnAnimCurve.setObject(mPlugArray[0].node())
					mObj_animCurve = mFnAnimCurve.object()
				else:
					 mObj_animCurve = mAnimCurve.create(mPlug)
					#mFnAnimCurve = OpenMayaAnim.MFnAnimCurve(mFnAnimCurve.create(mPlug) )
				callbackExist= False
				for i in xrange(len(self.idCallback)):
					if mPlugArray[0].name() in self.idCallback[i][0]:
						callbackExist= True
						break
				if callbackExist == False:
					self.idCallback.append([mPlugArray[0].name(),OpenMayaAnim.MAnimMessage.addNodeAnimKeyframeEditedCallback(mObj_animCurve,self.animCallbackFunc)])
					print "Callback added on : " +  mPlugArray[0].name()
	'''



	def compute(self, plug, dataBlock):
		pass
		
def nodeCreator():
	nodePtr = OpenMayaMPx.asMPxPtr(CVG())
	return nodePtr

def nodeInitializer():	
	mFnNumAttr = OpenMaya.MFnNumericAttribute()
	CVG.autoKeyChildJoints = mFnNumAttr.create("autoKeyChain", "autoKC", OpenMaya.MFnNumericData.kBoolean, True)
	mFnNumAttr.setKeyable(1)
	mFnNumAttr.setHidden(False)
	mFnNumAttr.setChannelBox(1)
	CVG.addAttribute(CVG.autoKeyChildJoints)

def initializePlugin(mobject):
	mplugin = OpenMayaMPx.MFnPlugin(mobject,"Chayan Vinayak", "1.0")
	try:
		mplugin.registerNode(nodeName, nodeId, nodeCreator, nodeInitializer)
	except:
		sys.stderr.write("Failed to register node: %s" % nodeName)
		raise

def uninitializePlugin(mobject):
	mplugin = OpenMayaMPx.MFnPlugin(mobject)
	try:
		mplugin.deregisterNode(nodeId)
	except:
		sys.stderr.write("Failed to deregister node: %s" % nodeName)
		raise