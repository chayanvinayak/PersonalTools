import maya.OpenMayaMPx as OpenMayaMPx
import maya.OpenMaya as OpenMaya
import math

# Ref: http://www.asimzaidi.com/blog/code/writing-a-simple-point-constraint-node-using-python-and-maya-api

class BlendNode(OpenMayaMPx.MPxNode):
	kPluginNodeId = OpenMaya.MTypeId(0x00047251)
	kNodeName = "BlendNode"
	kAuthor = "Chayan Vinayak"
	kVersion = '1.0'
	aInputA = OpenMaya.MObject()
	aInputB = OpenMaya.MObject()
	outTrans = OpenMaya.MObject()
	blend = OpenMaya.MObject()

	out_rx = OpenMaya.MObject()
	out_ry = OpenMaya.MObject()
	out_rz = OpenMaya.MObject()
	outRot = OpenMaya.MObject()

	__tempLerp__ =OpenMaya.MFloatVector()
	
	def __init__(self):
		OpenMayaMPx.MPxNode.__init__(self)

	def computeOld(self, plug, data):
		if plug != BlendNode.outTrans:
			return OpenMaya.MStatus.kUnknownParameter

		worldMatrixA = data.inputValue(BlendNode.aInputA).asMatrix()
		worldMatrixB = data.inputValue(BlendNode.aInputB).asMatrix()
		multi = data.inputValue(BlendNode.blend).asFloat()

		# MTransformationMatrix
		mTMA = OpenMaya.MTransformationMatrix(worldMatrixA)
		mTMB = OpenMaya.MTransformationMatrix(worldMatrixB)

		# Get the translation from world matrix
		transA = mTMA.getTranslation(OpenMaya.MSpace.kTransform)
		transB = mTMB.getTranslation(OpenMaya.MSpace.kTransform)

		# setting the output
		hOutput = data.outputValue(BlendNode.outTrans)
		resultTrans = OpenMaya.MFloatVector(
			(transA.x + transB.x)*multi, (transA.y + transB.y)*multi, (transA.z + transB.z)*multi)
		hOutput.setMFloatVector(resultTrans)
		data.setClean(plug)

	def lerpVector(self, v0, v1, t):
		self.__tempLerp__.x =  ((1.0 - t) * v0.x) + (t * v1.x)
		self.__tempLerp__.y =  ((1.0 - t) * v0.y) + (t * v1.y)
		self.__tempLerp__.z =  ((1.0 - t) * v0.z) + (t * v1.z)
		return self.__tempLerp__

	def lerpDouble(self, v0, v1, t):
		x =  ((1.0 - t) * v0.x) + (t * v1.x)
		y =  ((1.0 - t) * v0.y) + (t * v1.y)
		z =  ((1.0 - t) * v0.z) + (t * v1.z)
		return [x,y,z]

	def Degrees(self, v):
		v.x = math.degrees(v.x)
		v.y = math.degrees(v.y)
		v.z = math.degrees(v.z)
		return v
	
	def Radians(self, v):
		try:
			v.x = math.radians(v.x)
			v.y = math.radians(v.y)
			v.z = math.radians(v.z)
			return v
		except:
			v[0] = math.radians(v[0])
			v[1] = math.radians(v[1])
			v[2] = math.radians(v[2])
			return [v[0], v[1], v[2]]			
		

	def compute(self, plug, data):
		if plug != BlendNode.outTrans and plug != BlendNode.outRot:
			return OpenMaya.kUnknownParameter

		dataArrayHandle_matA = data.inputArrayValue(BlendNode.aInputA)
		dataArrayHandle_matB = data.inputArrayValue(BlendNode.aInputB)

		dataArrayHandle_matA.jumpToArrayElement(plug.logicalIndex())
		dataArrayHandle_matB.jumpToArrayElement(plug.logicalIndex())

		worldMatrixA = dataArrayHandle_matA.inputValue().asMatrix()
		worldMatrixB = dataArrayHandle_matB.inputValue().asMatrix()
		blend_val = data.inputValue(BlendNode.blend).asFloat()

		# MTransformationMatrix
		mTranMat_A = OpenMaya.MTransformationMatrix(worldMatrixA)
		mTranMat_B = OpenMaya.MTransformationMatrix(worldMatrixB)

		# Get the translation from world matrix
		if plug == BlendNode.outTrans:
			transA = mTranMat_A.getTranslation(OpenMaya.MSpace.kTransform)
			transB = mTranMat_B.getTranslation(OpenMaya.MSpace.kTransform)
			outTrans = self.lerpVector(transA, transB, blend_val)

			dataArrayHandle_outTrans = data.outputArrayValue(BlendNode.outTrans)
			dataArrayHandle_outTrans.jumpToArrayElement(plug.logicalIndex())
			dataArrayHandle_outTrans.outputValue().setMFloatVector(outTrans)
		
		elif plug == BlendNode.outRot:
			rotA = mTranMat_A.eulerRotation()
			rotB = mTranMat_B.eulerRotation()
			outRot = self.lerpDouble(self.Degrees(rotA), self.Degrees(rotB), blend_val)
			print "InA :" + str(rotA.y) + " -  InB :" + str(rotB.y)
			print "Out :" + str(outRot[1])
			outRot = self.Radians(outRot)
			print "Out :" + str(outRot[1])	  
			dataArrayHandle_outRot = data.outputArrayValue(BlendNode.outRot)
			dataArrayHandle_outRot.jumpToArrayElement(plug.logicalIndex())
			dataArrayHandle_outRot.outputValue().set3Double(outRot[0], outRot[1], outRot[2])

		data.setClean(plug)


def creator():
	return OpenMayaMPx.asMPxPtr(BlendNode())

# define new attributes here


def initialize():
	nAttr = OpenMaya.MFnNumericAttribute()
	nMAttr = OpenMaya.MFnMatrixAttribute()
	uAttr = OpenMaya.MFnUnitAttribute()

	BlendNode.blend = nAttr.create('blend', 'blend', OpenMaya.MFnNumericData.kFloat, 0.5)
	nAttr.setWritable(True)
	nAttr.setStorable(True)
	nAttr.setReadable(True)
	nAttr.setKeyable(True)
	nAttr.setMin(0.0)
	nAttr.setMax(1.0)

	BlendNode.aInputA = nMAttr.create('inMatrixA', 'inA', OpenMaya.MFnMatrixAttribute.kDouble)
	nMAttr.setArray(1)
	nMAttr.setUsesArrayDataBuilder(1)
	nMAttr.setDisconnectBehavior(OpenMaya.MFnAttribute.kDelete)
	nMAttr.setWritable(True)
	nMAttr.setStorable(True)
	nMAttr.setReadable(True)
	nMAttr.setKeyable(True)

	BlendNode.aInputB = nMAttr.create('inMatrixB', 'inB',OpenMaya.MFnMatrixAttribute.kDouble)
	nMAttr.setArray(1)
	nMAttr.setUsesArrayDataBuilder(1)
	nMAttr.setDisconnectBehavior(OpenMaya.MFnAttribute.kDelete)
	nMAttr.setWritable(True)
	nMAttr.setStorable(True)
	nMAttr.setReadable(True)
	nMAttr.setKeyable(True)

	BlendNode.outTrans = nAttr.createPoint("outTranslate", "ot" )
	nAttr.setArray(1)
	nAttr.setUsesArrayDataBuilder(1)
	nAttr.setDisconnectBehavior(OpenMaya.MFnAttribute.kDelete)
	nAttr.setWritable(False)
	nAttr.setStorable(False)
	nAttr.setReadable(True)

	BlendNode.out_rx = uAttr.create("out_rx","out_rx",OpenMaya.MFnUnitAttribute.kAngle)
	BlendNode.out_ry = uAttr.create("out_ry","out_ry",OpenMaya.MFnUnitAttribute.kAngle)
	BlendNode.out_rz = uAttr.create("out_rz","out_rz",OpenMaya.MFnUnitAttribute.kAngle)
	BlendNode.outRot = nAttr.create('out_rot', 'out_rot', BlendNode.out_rx 
																	  , BlendNode.out_ry
																	  , BlendNode.out_rz)
	nAttr.setArray(1)
	nAttr.setUsesArrayDataBuilder(1)
	nAttr.setDisconnectBehavior(OpenMaya.MFnAttribute.kDelete)
	nAttr.setWritable(False)
	nAttr.setStorable(False)
	nAttr.setReadable(True)

	BlendNode.addAttribute(BlendNode.blend)
	BlendNode.addAttribute(BlendNode.outTrans)
	BlendNode.addAttribute(BlendNode.outRot) 
	BlendNode.addAttribute(BlendNode.aInputA)
	BlendNode.addAttribute(BlendNode.aInputB)

	BlendNode.attributeAffects(BlendNode.blend, BlendNode.outTrans)
	BlendNode.attributeAffects(BlendNode.aInputA, BlendNode.outTrans)
	BlendNode.attributeAffects(BlendNode.aInputB, BlendNode.outTrans)
	BlendNode.attributeAffects(BlendNode.blend, BlendNode.outRot)
	BlendNode.attributeAffects(BlendNode.aInputA, BlendNode.outRot)
	BlendNode.attributeAffects(BlendNode.aInputB, BlendNode.outRot)

def initializePlugin(obj):
	plugin = OpenMayaMPx.MFnPlugin(obj, BlendNode.kAuthor, BlendNode.kVersion, 'Any')
	try:
		plugin.registerNode(BlendNode.kNodeName, BlendNode.kPluginNodeId, creator, initialize)
	except:
		raise RuntimeError, 'Failed to register node'

def uninitializePlugin(obj):
	plugin = OpenMayaMPx.MFnPlugin(obj)
	try:
		plugin.deregisterNode(BlendNode.kPluginNodeId)
	except:
		raise RuntimeError, 'Failed to register node'
