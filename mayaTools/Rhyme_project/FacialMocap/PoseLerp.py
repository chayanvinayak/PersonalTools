# To auto load plugins in a folder add these lines in maya.env file located 
# at C:\Users\Valued Customer\Documents\maya\2022
# CVGPLUGINS = C:\gitRepo\mayaTools\Maya-API utils\IKFK_BlendNode
# MAYA_PLUG_IN_PATH = %REDSHIFT_PLUG_IN_PATH%;%CVGPLUGINS%
#
# PoseLerp:  plugin to interpolate two matrix and the output is a blended matrix 


import sys
import maya.OpenMaya as OpenMaya
import maya.OpenMayaMPx as OpenMayaMPx
import math

nodeName = "PoseLerp"
nodeId = OpenMaya.MTypeId(0x00136586)

class PoseLerp(OpenMayaMPx.MPxNode):
	kAuthor = "Chayan Vinayak"
	kVersion = '1.0'
	
	restMat = OpenMaya.MObject()
	inMatrix = OpenMaya.MObject()
	outMatrix = OpenMaya.MObject()

	enabled = OpenMaya.MObject()
	blend = OpenMaya.MObject()
	__tempLerp__ = OpenMaya.MFloatVector()
	
	# 1. Constructor
	def __init__(self):
		OpenMayaMPx.MPxNode.__init__(self)

	def lerp(self, v0, v1, t):	
		x =  (1 - t) * v0.x + t * v1.x
		y =  (1 - t) * v0.y + t * v1.y
		z =  (1 - t) * v0.z + t * v1.z
		return OpenMaya.MFloatVector(x,y,z)
	
	def lerpDouble3(self, v0, v1, t):
		x =  ((1.0 - t) * v0[0]) + (t * v1[0])
		y =  ((1.0 - t) * v0[1]) + (t * v1[1])
		z =  ((1.0 - t) * v0[2]) + (t * v1[2])
		return [x,y,z]

	def lerpVector(self, v0, v1, t):
		output = OpenMaya.MVector()
		if t <= 0.0 or v0 == v1:
			output.x = v0.x
			output.y = v0.y
			output.z = v0.z
			return output
		elif t >= 1.0:
			output.x = v1.x
			output.y = v1.y
			output.z = v1.z
			return output
		else:
			if not v0.x == v1.x:
				output.x =  ((1.0 - t) * v0.x) + (t * v1.x)
			else:
				output.x = v0.x

			if not v0.y == v1.y:
				output.y =  ((1.0 - t) * v0.y) + (t * v1.y)
			else:
				output.y = v0.y

			if not v0.z == v1.z:
				output.z =  ((1.0 - t) * v0.z) + (t * v1.z)
			else:
				output.z = v0.z
			return output

	def lerp2Double3(self, v0, v1, t):
		x = v0[0]
		y = v0[1]
		z = v0[2]
		# if both value differ by less than 0.001
		if not abs(v0[0] == v1[0]) <= 0.001:
			x = (v0[0] * (1.0 - t)) + (v1[0] *t)
		if not abs(v0[1] == v1[1]) <= 0.001:
			y =  (v0[1] * (1.0 - t)) + (v1[1] *t)
		if not abs(v0[2] == v1[2]) <= 0.001:
			z =  (v0[2] * (1.0 - t)) + (v1[2] *t)
		return [x,y,z]

	def MinimumElementCount(self, dataHandleArray):
		minElementCount = 1000
		for dataHandle in dataHandleArray:
			if dataHandle.elementCount() < minElementCount:
				minElementCount =  dataHandle.elementCount()
		return minElementCount
			
	def GetTransRotScaleFromMatrix(self, matrix, space = OpenMaya.MSpace.kTransform):
		mTranMat = OpenMaya.MTransformationMatrix(matrix)
		trans = mTranMat.getTranslation(space)
		rot = mTranMat.eulerRotation()

		scale = [0,0,0]
		scaleUtil = OpenMaya.MScriptUtil()
		scaleUtil.createFromList(scale,len(scale))
		scaleVec = scaleUtil.asDoublePtr()
		mTranMat.getScale(scaleVec, space)

		scale = [OpenMaya.MScriptUtil.getDoubleArrayItem(scaleVec,i) for i in range(len(scale))]
		scale = OpenMaya.MVector(scale[0], scale[1], scale[2])
		return [trans, rot, scale]



	def compute(self, plug, dataBlock):
		if plug != self.outMatrix:
			return OpenMaya.kUnknownParameter
		blend_val = dataBlock.inputValue(PoseLerp.blend).asDouble()
		arrayDataHandle_restMat = dataBlock.inputArrayValue(PoseLerp.restMat)
		arrayDataHandle_inMatrix = dataBlock.inputArrayValue(PoseLerp.inMatrix)
		arrayDataHandle_outMatrix = dataBlock.outputArrayValue(PoseLerp.outMatrix)
		try:
			plugIndex = plug.logicalIndex()
			self.LerpPlug(arrayDataHandle_restMat, 
							arrayDataHandle_inMatrix,
							arrayDataHandle_outMatrix, 
							plug, plugIndex, blend_val)
			dataBlock.setClean(plug)
		except:
			self.LerpPlugArray(arrayDataHandle_restMat, 
								arrayDataHandle_inMatrix,
								arrayDataHandle_outMatrix, 
								plug, blend_val)
			dataBlock.setClean(plug)
		
	def LerpPlug(self, arrayDataHandle_restMat, 
						arrayDataHandle_inMatrix,
						arrayDataHandle_outMatrix,
						plug, plugIndex, blend_val):

		arrayDataHandle_restMat.jumpToArrayElement(plugIndex)
		arrayDataHandle_inMatrix.jumpToArrayElement(plugIndex)
		arrayDataHandle_outMatrix.jumpToArrayElement(plugIndex)
		
		matrix_rest = arrayDataHandle_restMat.inputValue().asMatrix()
		matrix_pose = arrayDataHandle_inMatrix.inputValue().asMatrix()
		outMatrix = self.LerpLogic(matrix_rest, matrix_pose, blend_val)

		arrayDataHandle_outMatrix.outputValue().setMMatrix(outMatrix.asMatrix())
		
	def LerpPlugArray(self, arrayDataHandle_restMat, 
							arrayDataHandle_inMatrix,
							arrayDataHandle_outMatrix,
							plug, blend_val):
		minElementCount = self.MinimumElementCount([arrayDataHandle_restMat, arrayDataHandle_inMatrix, arrayDataHandle_outMatrix])
		for i in range(minElementCount):
			plugIndex = i
			self.LerpPlug(arrayDataHandle_restMat, 
						arrayDataHandle_inMatrix,
						arrayDataHandle_outMatrix,
						plug, plugIndex, blend_val)

	def LerpLogic(self, matrix_rest, matrix_pose, blend_val):
		# MTransformationMatrix
		space = OpenMaya.MSpace.kTransform
		trans_rest, rot_rest, scale_rest = self.GetTransRotScaleFromMatrix(matrix = matrix_rest, space = space)
		trans_pos, rot_pos, scale_pos = self.GetTransRotScaleFromMatrix(matrix = matrix_pose, space = space)

		trans_lerp = self.lerpVector(trans_rest, trans_pos, blend_val)
		rot_lerp = self.lerpVector(rot_rest, rot_pos, blend_val)
		scale_lerp = self.lerpVector(scale_rest, scale_pos, blend_val)

		# diff of lerp_value and restPos_value
		# we will output not the lerp result instead we will output difference of lerp result and rest pos
		# because in Pose_combiner node will add up all the differences which will give us the shift value 
		
		trans_diff = trans_lerp - trans_rest 
		scale_diff = scale_lerp - scale_rest 
		
		rot_diff = rot_lerp
		rot_diff.x -= rot_rest.x
		rot_diff.y -= rot_rest.y
		rot_diff.z -= rot_rest.z
				
		outMatrix = OpenMaya.MTransformationMatrix()
		outMatrix.setTranslation(trans_diff, space)

		util = OpenMaya.MScriptUtil()
		util.createFromDouble(rot_diff[0], rot_diff[1], rot_diff[2])
		rotation_ptr = util.asDoublePtr()
		outMatrix.setRotation(rotation_ptr, OpenMaya.MTransformationMatrix.kXYZ)

		util = OpenMaya.MScriptUtil()
		# print("Scale Lerp: " + str(scale_lerp[0]) + " : " + str(scale_lerp[1]) + " : " + str(scale_lerp[2]) )
		# print("Scale Rest: " + str(scale_rest[0]) + " : " + str(scale_rest[1]) + " : " + str(scale_rest[2]) )
		# print("Scale Diff: " + str(scale_diff[0]) + " : " + str(scale_diff[1]) + " : " + str(scale_diff[2]) )

		util.createFromDouble(scale_diff[0],
							  scale_diff[1], 
							  scale_diff[2])
		scale_ptr = util.asDoublePtr()
		outMatrix.setScale(scale_ptr, space)
		return outMatrix

def nodeCreator():
	nodePrt = OpenMayaMPx.asMPxPtr(PoseLerp())
	return nodePrt

def nodeInitializer():
	nAttr = OpenMaya.MFnNumericAttribute()
	mAttr = OpenMaya.MFnMatrixAttribute()

	# If you are not using any particular pose set this property off/false 
	# This property is used in PoseCombiner node to make sure that PoseLerp's output matrix 
	# is used calculated only if this property is turned on 
	PoseLerp.enabled = nAttr.create("enabled", "on", OpenMaya.MFnNumericData.kBoolean, 0)
	nAttr.setStorable(True)
	nAttr.setKeyable(True)
	nAttr.setWritable(True)
	nAttr.setReadable(True)

	PoseLerp.blend = nAttr.create("blend", "bl", OpenMaya.MFnNumericData.kDouble, 0.0)
	nAttr.setStorable(True)
	nAttr.setKeyable(True)
	nAttr.setWritable(True)
	nAttr.setReadable(True)
	nAttr.setCached(True)
	nAttr.setMin(0.0)
	nAttr.setMax(1.0)

	PoseLerp.restMat = mAttr.create('restMat', 'restMat', OpenMaya.MFnMatrixAttribute.kDouble)
	mAttr.setArray(1)
	mAttr.setUsesArrayDataBuilder(1)
	mAttr.setDisconnectBehavior(OpenMaya.MFnAttribute.kDelete)
	mAttr.setWritable(True)
	mAttr.setStorable(True)
	mAttr.setReadable(True)
	mAttr.setKeyable(True)

	PoseLerp.inMatrix = mAttr.create('inMatrix', 'inMat', OpenMaya.MFnMatrixAttribute.kDouble)
	mAttr.setArray(1)
	mAttr.setUsesArrayDataBuilder(1)
	mAttr.setDisconnectBehavior(OpenMaya.MFnAttribute.kDelete)
	mAttr.setWritable(True)
	mAttr.setStorable(True)
	mAttr.setReadable(True)
	mAttr.setKeyable(True)

	PoseLerp.outMatrix = mAttr.create('outMatrix', 'outM', OpenMaya.MFnMatrixAttribute.kDouble)
	mAttr.setArray(1)
	mAttr.setUsesArrayDataBuilder(1)
	mAttr.setDisconnectBehavior(OpenMaya.MFnAttribute.kDelete)
	mAttr.setWritable(False)
	mAttr.setStorable(False)
	mAttr.setReadable(True)

	PoseLerp.addAttribute(PoseLerp.enabled)
	PoseLerp.addAttribute(PoseLerp.blend)
	PoseLerp.addAttribute(PoseLerp.restMat)
	PoseLerp.addAttribute(PoseLerp.inMatrix)
	PoseLerp.addAttribute(PoseLerp.outMatrix)

	# 3. Define Affects
	PoseLerp.attributeAffects(PoseLerp.inMatrix, PoseLerp.outMatrix)
	PoseLerp.attributeAffects(PoseLerp.restMat, PoseLerp.outMatrix)
	PoseLerp.attributeAffects(PoseLerp.blend, PoseLerp.outMatrix)

def initializePlugin(mobject):
	mplugin = OpenMayaMPx.MFnPlugin(mobject, PoseLerp.kAuthor, PoseLerp.kVersion, '2018')
	try:
		mplugin.registerNode(nodeName, nodeId, nodeCreator, nodeInitializer)
	except:
		sys.stderr.write("Failed to register node: %s" % nodeName)
		raise

# Uninitialize the script plug-in
def uninitializePlugin(mobject):
	mplugin = OpenMayaMPx.MFnPlugin(mobject)
	try:
		mplugin.deregisterNode(nodeId)
	except:
		sys.stderr.write("Failed to deregister node: %s" % nodeName)
		raise