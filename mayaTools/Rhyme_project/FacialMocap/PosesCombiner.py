# To auto load plugins in a folder add these lines in maya.env file located 
# at C:\Users\Valued Customer\Documents\maya\2022
# CVGPLUGINS = C:\gitRepo\mayaTools\Maya-API utils\IKFK_BlendNode
# MAYA_PLUG_IN_PATH = %REDSHIFT_PLUG_IN_PATH%;%CVGPLUGINS%
#
# PoseCombiner:  plugin to interpolate two matrix and the output is a blended matrix 


import sys
import maya.OpenMaya as OpenMaya
import maya.OpenMayaMPx as OpenMayaMPx
import math

nodeName = "PoseCombiner"
nodeId = OpenMaya.MTypeId(0x00136587)

class PoseCombiner(OpenMayaMPx.MPxNode):
	kAuthor = "Chayan Vinayak"
	kVersion = '1.0'
	
	inMatrix = OpenMaya.MObject()
	restPoseMat = OpenMaya.MObject()
	outMatrix = OpenMaya.MObject()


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
		if t == 0 or v0 == v1:
			output.x = v0.x
			output.y = v0.y
			output.z = v0.z
			return output
		elif t == 1:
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
		mTranMat.getScale(scaleVec, OpenMaya.MSpace.kObject)
		scale = [OpenMaya.MScriptUtil.getDoubleArrayItem(scaleVec,i) for i in range(len(scale))]
		scale = OpenMaya.MVector(scale[0], scale[1], scale[2])
		return [trans, rot, scale]



	def compute(self, plug, dataBlock):
		if plug != self.outMatrix:
			return OpenMaya.kUnknownParameter
		#print plug.name()
		# try:
		# 	plugIndex = plug.logicalIndex()
		# 	self.LerpPlug(dataBlock, plug, plugIndex, blend_val)
		# except:
		self.AddPlugArray(dataBlock, plug)

	def LerpPlug(self, dataBlock, plug, plugIndex, blend_val):
			arrayDataHandle_inMatrixA = dataBlock.inputArrayValue(PoseCombiner.inMatrixA)
			arrayDataHandle_inMatrixB = dataBlock.inputArrayValue(PoseCombiner.inMatrixB)
			arrayDataHandle_outMatrix = dataBlock.outputArrayValue(PoseCombiner.outMatrix)

			arrayDataHandle_inMatrixA.jumpToArrayElement(plugIndex)
			arrayDataHandle_inMatrixB.jumpToArrayElement(plugIndex)
			arrayDataHandle_outMatrix.jumpToArrayElement(plugIndex)

			matrixA = arrayDataHandle_inMatrixA.inputValue().asMatrix()
			matrixB = arrayDataHandle_inMatrixB.inputValue().asMatrix()

			# MTransformationMatrix
			space = OpenMaya.MSpace.kTransform
			transA, rotA, scaleA = self.GetTransRotScaleFromMatrix(matrix = matrixA, space = space)
			transB, rotB, scaleB = self.GetTransRotScaleFromMatrix(matrix = matrixB, space = space)

			lerp_trans = self.lerpVector(transA, transB, blend_val)
			lerp_rot = self.lerpVector(rotA, rotB, blend_val)
			lerp_scale = self.lerpVector(scaleA, scaleB, blend_val)

			outMatrix = OpenMaya.MTransformationMatrix()
			outMatrix.setTranslation(lerp_trans, space)

			util = OpenMaya.MScriptUtil()
			util.createFromDouble(lerp_rot[0], lerp_rot[1], lerp_rot[2])
			rotation_ptr = util.asDoublePtr()
			outMatrix.setRotation(rotation_ptr, OpenMaya.MTransformationMatrix.kXYZ)

			util = OpenMaya.MScriptUtil()
			util.createFromDouble(lerp_scale[0], lerp_scale[1], lerp_scale[2])
			scale_ptr = util.asDoublePtr()
			outMatrix.setScale(scale_ptr, space)

			arrayDataHandle_outMatrix.outputValue().setMMatrix(outMatrix.asMatrix())
			dataBlock.setClean(plug)
		

	def AddPlugArray(self, dataBlock, plug):
		arrayDataHandle_inMatrix = dataBlock.inputArrayValue(PoseCombiner.inMatrix)
		arrayDataHandle_restPoseMatrix = dataBlock.inputValue(PoseCombiner.restPoseMat)
		
		arrayDataHandle_outMatrix = dataBlock.outputValue(PoseCombiner.outMatrix)

		elementCount = arrayDataHandle_inMatrix.elementCount()
		
		total_trans = OpenMaya.MVector()
		total_rot = OpenMaya.MEulerRotation()
		total_scale = OpenMaya.MVector()
		space = OpenMaya.MSpace.kTransform
		for i in range(elementCount):
			plugIndex = i
			arrayDataHandle_inMatrix.jumpToArrayElement(plugIndex)			
			matrix = arrayDataHandle_inMatrix.inputValue().asMatrix()

			# MTransformationMatrix
			
			trans, rot, scale = self.GetTransRotScaleFromMatrix(matrix = matrix, space = space)

			total_trans += trans
			total_rot += rot
			total_scale += scale


		matrixRestPose = arrayDataHandle_restPoseMatrix.asMatrix()
		rest_trans, rest_rot, rest_scale = self.GetTransRotScaleFromMatrix(matrix = matrixRestPose, space = space)
		total_trans += rest_trans
		total_scale += rest_scale
		
		total_rot.x += rest_rot.x
		total_rot.y += rest_rot.y
		total_rot.z += rest_rot.z
		

		outMatrix = OpenMaya.MTransformationMatrix()
		outMatrix.setTranslation(total_trans, space)

		util = OpenMaya.MScriptUtil()
		util.createFromDouble(total_rot[0], total_rot[1], total_rot[2])
		rotation_ptr = util.asDoublePtr()
		outMatrix.setRotation(rotation_ptr, OpenMaya.MTransformationMatrix.kXYZ)

		util = OpenMaya.MScriptUtil()
		util.createFromDouble(total_scale[0], total_scale[1], total_scale[2])
		scale_ptr = util.asDoublePtr()
		outMatrix.setScale(scale_ptr, space)

		arrayDataHandle_outMatrix.setMMatrix(outMatrix.asMatrix())

		dataBlock.setClean(plug)


def nodeCreator():
	nodePrt = OpenMayaMPx.asMPxPtr(PoseCombiner())
	return nodePrt

def nodeInitializer():
	nAttr = OpenMaya.MFnNumericAttribute()
	mAttr = OpenMaya.MFnMatrixAttribute()

	PoseCombiner.inMatrix = mAttr.create('inMatrix', 'inMat', OpenMaya.MFnMatrixAttribute.kDouble)
	mAttr.setArray(1)
	mAttr.setUsesArrayDataBuilder(1)
	mAttr.setDisconnectBehavior(OpenMaya.MFnAttribute.kDelete)
	mAttr.setWritable(True)
	mAttr.setStorable(True)
	mAttr.setReadable(True)
	mAttr.setKeyable(True)

	PoseCombiner.restPoseMat = mAttr.create('restPoseMat', 'inA', OpenMaya.MFnMatrixAttribute.kDouble)
	# mAttr.setArray(1)
	# mAttr.setUsesArrayDataBuilder(1)
	# mAttr.setDisconnectBehavior(OpenMaya.MFnAttribute.kDelete)
	mAttr.setWritable(True)
	mAttr.setStorable(True)
	mAttr.setReadable(True)
	mAttr.setKeyable(True)


	PoseCombiner.outMatrix = mAttr.create('outMatrix', 'outM', OpenMaya.MFnMatrixAttribute.kDouble)
	#mAttr.setArray(1)
	#mAttr.setUsesArrayDataBuilder(1)
	#mAttr.setDisconnectBehavior(OpenMaya.MFnAttribute.kDelete)
	mAttr.setWritable(False)
	mAttr.setStorable(False)
	mAttr.setReadable(True)

	PoseCombiner.addAttribute(PoseCombiner.inMatrix)
	PoseCombiner.addAttribute(PoseCombiner.restPoseMat)
	
	PoseCombiner.addAttribute(PoseCombiner.outMatrix)

	# 3. Define Affects
	PoseCombiner.attributeAffects(PoseCombiner.inMatrix, PoseCombiner.outMatrix)
	PoseCombiner.attributeAffects(PoseCombiner.restPoseMat, PoseCombiner.outMatrix)

def initializePlugin(mobject):
	mplugin = OpenMayaMPx.MFnPlugin(mobject, PoseCombiner.kAuthor, PoseCombiner.kVersion, '2018')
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


