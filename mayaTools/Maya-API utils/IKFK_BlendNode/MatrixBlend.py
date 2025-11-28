# To auto load plugins in a folder add these lines in maya.env file located 
# at C:\Users\Valued Customer\Documents\maya\2022
# CVGPLUGINS = C:\gitRepo\mayaTools\Maya-API utils\IKFK_BlendNode
# MAYA_PLUG_IN_PATH = %REDSHIFT_PLUG_IN_PATH%;%CVGPLUGINS%
#
# MatBlend:  # MBM:  plugin to interpolate two matrix and the output is a blended translation, rotation and scale 



import sys
import maya.OpenMaya as OpenMaya
import maya.OpenMayaMPx as OpenMayaMPx
import math

# http://hesperas.blog134.fc2.com/blog-entry-241.html

nodeName = "MatrixBlend"
nodeId = OpenMaya.MTypeId(0x00136583)

class MatBlend(OpenMayaMPx.MPxNode):
	kAuthor = "Chayan Vinayak"
	kVersion = '1.0'
	
	out_rx = OpenMaya.MObject()
	out_ry = OpenMaya.MObject()
	out_rz = OpenMaya.MObject()

	inMatrixA = OpenMaya.MObject()
	inMatrixB = OpenMaya.MObject()

	out_rot = OpenMaya.MObject()
	out_trans = OpenMaya.MObject()
	out_scale = OpenMaya.MObject()

	numOutPoints = OpenMaya.MObject()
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
		output = OpenMaya.MFloatVector()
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
		if plug != self.out_trans and plug != self.out_rot and plug != self.out_scale:
			return OpenMaya.kUnknownParameter
		#print plug.name()

		blend_val = dataBlock.inputValue(MatBlend.blend).asDouble()
		
		try:
			plugIndex = plug.logicalIndex()
			self.LerpPlug(dataBlock, plug, plugIndex, blend_val)
		except:
			self.LerpPlugArray(dataBlock, plug, blend_val)

	def LerpPlug(self, dataBlock, plug, plugIndex, blend_val):

			arrayDataHandle_inMatrixA = dataBlock.inputArrayValue(MatBlend.inMatrixA)
			arrayDataHandle_inMatrixB = dataBlock.inputArrayValue(MatBlend.inMatrixB)
			arrayDataHandle_outTrans = dataBlock.outputArrayValue(MatBlend.out_trans)
			arrayDataHandle_outRot = dataBlock.outputArrayValue(MatBlend.out_rot)
			arrayDataHandle_outScale = dataBlock.outputArrayValue(MatBlend.out_scale)	

			arrayDataHandle_inMatrixA.jumpToArrayElement(plugIndex)
			arrayDataHandle_inMatrixB.jumpToArrayElement(plugIndex)
			arrayDataHandle_outTrans.jumpToArrayElement(plugIndex)
			arrayDataHandle_outRot.jumpToArrayElement(plugIndex)
			arrayDataHandle_outScale.jumpToArrayElement(plugIndex)

			matrixA = arrayDataHandle_inMatrixA.inputValue().asMatrix()
			matrixB = arrayDataHandle_inMatrixB.inputValue().asMatrix()

			# MTransformationMatrix
			transA, rotA, scaleA = self.GetTransRotScaleFromMatrix(matrix = matrixA, space = OpenMaya.MSpace.kTransform)
			transB, rotB, scaleB = self.GetTransRotScaleFromMatrix(matrix = matrixB, space = OpenMaya.MSpace.kTransform)

			lerp_trans = self.lerpVector(transA, transB, blend_val)
			arrayDataHandle_outTrans.outputValue().setMFloatVector(lerp_trans)

			try:
				arrayDataHandle_outRot.jumpToArrayElement(plugIndex)
				lerp_rot = self.lerpVector(rotA, rotB, blend_val)
				arrayDataHandle_outRot.outputValue().set3Double(lerp_rot.x, lerp_rot.y, lerp_rot.z)
			except:
				pass

			try:
				arrayDataHandle_outScale.jumpToArrayElement(plugIndex)
				lerp_scale = self.lerpVector(scaleA, scaleB, blend_val)
				arrayDataHandle_outScale.outputValue().setMFloatVector(lerp_scale)
			except:
				pass
			
			dataBlock.setClean(plug)
		


	def LerpPlugArray(self, dataBlock, plug, blend_val):
		# Iterating on complete array is necessary when plug comes in the form of ".out_rot" or ".out_trans"
		# instead of "out.rot[0]" or "out_trans[0]" or "out.rot[n]"
		# This is usually the case when a rig is attached with Human IK for animating with motion capture data
		# specially in Maya 2022
		# Maya 2018 used to send plug in the form of "out.rot[0]" or "out_trans[0]" 
		# but in Maya 2022 plug also comes in the form of ".out_rot" or ".out_trans"

		arrayDataHandle_inMatrixA = dataBlock.inputArrayValue(MatBlend.inMatrixA)
		arrayDataHandle_inMatrixB = dataBlock.inputArrayValue(MatBlend.inMatrixB)
		arrayDataHandle_outTrans = dataBlock.outputArrayValue(MatBlend.out_trans)
		arrayDataHandle_outRot = dataBlock.outputArrayValue(MatBlend.out_rot)
		arrayDataHandle_outScale = dataBlock.outputArrayValue(MatBlend.out_scale)	

		# We will exclude arrayDataHandle_outRot, arrayDataHandle_outScale from the list below because if out scale or  out rotation are not connected
		# then out translation will not be calculated as minimum will become 0 
		# deciding factor amongst output plugs becomes outTrans
		minElementCount = self.MinimumElementCount([arrayDataHandle_inMatrixA, arrayDataHandle_inMatrixB, arrayDataHandle_outTrans])
		
		for i in range(minElementCount):
			plugIndex = i
			arrayDataHandle_inMatrixA.jumpToArrayElement(plugIndex)
			arrayDataHandle_inMatrixB.jumpToArrayElement(plugIndex)
			arrayDataHandle_outTrans.jumpToArrayElement(plugIndex)
			
			matrixA = arrayDataHandle_inMatrixA.inputValue().asMatrix()
			matrixB = arrayDataHandle_inMatrixB.inputValue().asMatrix()

			# MTransformationMatrix
			transA, rotA, scaleA = self.GetTransRotScaleFromMatrix(matrix = matrixA, space = OpenMaya.MSpace.kTransform)
			transB, rotB, scaleB = self.GetTransRotScaleFromMatrix(matrix = matrixB, space = OpenMaya.MSpace.kTransform)

			lerp_trans = self.lerpVector(transA, transB, blend_val)
			arrayDataHandle_outTrans.outputValue().setMFloatVector(lerp_trans)
		
			try:
				arrayDataHandle_outRot.jumpToArrayElement(plugIndex)
				lerp_rot = self.lerpVector(rotA, rotB, blend_val)
				arrayDataHandle_outRot.outputValue().set3Double(lerp_rot.x, lerp_rot.y, lerp_rot.z)
			except:
				pass

			try:
				arrayDataHandle_outScale.jumpToArrayElement(plugIndex)
				lerp_scale = self.lerpVector(scaleA, scaleB, blend_val)
				arrayDataHandle_outScale.outputValue().setMFloatVector(lerp_scale)
			except:
				pass

			dataBlock.setClean(plug)


def nodeCreator():
	nodePrt = OpenMayaMPx.asMPxPtr(MatBlend())
	return nodePrt

def nodeInitializer():
	nAttr = OpenMaya.MFnNumericAttribute()
	mAttr = OpenMaya.MFnMatrixAttribute()
	uAttr = OpenMaya.MFnUnitAttribute()

	MatBlend.blend = nAttr.create("blend", "bl", OpenMaya.MFnNumericData.kDouble, 0.5)
	nAttr.setStorable(1)
	nAttr.setKeyable(1)
	nAttr.setWritable(1)
	nAttr.setReadable(1)
	nAttr.setMin(0.0)
	nAttr.setMax(1.0)


	MatBlend.inMatrixA = mAttr.create('inMatrixA', 'inA', OpenMaya.MFnMatrixAttribute.kDouble)
	mAttr.setArray(1)
	mAttr.setUsesArrayDataBuilder(1)
	mAttr.setDisconnectBehavior(OpenMaya.MFnAttribute.kDelete)
	mAttr.setWritable(True)
	mAttr.setStorable(True)
	mAttr.setReadable(True)
	mAttr.setKeyable(True)

	MatBlend.inMatrixB = mAttr.create('inMatrixB', 'inB', OpenMaya.MFnMatrixAttribute.kDouble)
	mAttr.setArray(1)
	mAttr.setUsesArrayDataBuilder(1)
	mAttr.setDisconnectBehavior(OpenMaya.MFnAttribute.kDelete)
	mAttr.setWritable(True)
	mAttr.setStorable(True)
	mAttr.setReadable(True)
	mAttr.setKeyable(True)


	MatBlend.out_trans = nAttr.createPoint( "out_trans", "out_trans")
	nAttr.setArray(1)
	nAttr.setUsesArrayDataBuilder(1)
	nAttr.setDisconnectBehavior(OpenMaya.MFnAttribute.kDelete)
	nAttr.setWritable(False)
	nAttr.setStorable(False)
	nAttr.setReadable(True)

	MatBlend.out_rx = uAttr.create("out_rx","out_rx",OpenMaya.MFnUnitAttribute.kAngle)
	MatBlend.out_ry = uAttr.create("out_ry","out_ry",OpenMaya.MFnUnitAttribute.kAngle)
	MatBlend.out_rz = uAttr.create("out_rz","out_rz",OpenMaya.MFnUnitAttribute.kAngle)
	MatBlend.out_rot = nAttr.create('out_rot', 'out_rot', MatBlend.out_rx	, MatBlend.out_ry, MatBlend.out_rz)
	nAttr.setArray(1)
	nAttr.setUsesArrayDataBuilder(1)
	nAttr.setDisconnectBehavior(OpenMaya.MFnAttribute.kDelete)
	nAttr.setWritable(False)
	nAttr.setStorable(False)
	nAttr.setReadable(True)

	MatBlend.out_scale = nAttr.createPoint( "out_scale", "out_scale")
	nAttr.setArray(1)
	nAttr.setUsesArrayDataBuilder(1)
	nAttr.setDisconnectBehavior(OpenMaya.MFnAttribute.kDelete)
	nAttr.setWritable(False)
	nAttr.setStorable(False)
	nAttr.setReadable(True)

	MatBlend.addAttribute(MatBlend.blend)
	MatBlend.addAttribute(MatBlend.inMatrixA)
	MatBlend.addAttribute(MatBlend.inMatrixB)
	MatBlend.addAttribute(MatBlend.out_trans)
	MatBlend.addAttribute(MatBlend.out_rot)
	MatBlend.addAttribute(MatBlend.out_scale)
	# 3. Define Affects
	MatBlend.attributeAffects(MatBlend.inMatrixA, MatBlend.out_trans)
	MatBlend.attributeAffects(MatBlend.inMatrixB, MatBlend.out_trans)
	MatBlend.attributeAffects(MatBlend.blend, MatBlend.out_trans)

	MatBlend.attributeAffects(MatBlend.inMatrixA, MatBlend.out_rot)
	MatBlend.attributeAffects(MatBlend.inMatrixB, MatBlend.out_rot)
	MatBlend.attributeAffects(MatBlend.blend, MatBlend.out_rot)

	MatBlend.attributeAffects(MatBlend.inMatrixA, MatBlend.out_scale)
	MatBlend.attributeAffects(MatBlend.inMatrixB, MatBlend.out_scale)
	MatBlend.attributeAffects(MatBlend.blend, MatBlend.out_scale)

def initializePlugin(mobject):
	mplugin = OpenMayaMPx.MFnPlugin(mobject, MatBlend.kAuthor, MatBlend.kVersion, '2018')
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


