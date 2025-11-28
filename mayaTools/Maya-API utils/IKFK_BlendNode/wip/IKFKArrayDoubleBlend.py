import sys
import maya.OpenMaya as OpenMaya
import maya.OpenMayaMPx as OpenMayaMPx
import math


# http://hesperas.blog134.fc2.com/blog-entry-241.html

nodeName = "IKFKArrayDoubleBlend"
nodeId = OpenMaya.MTypeId(0x00136584)

class IKFKArrayDoubleBlend(OpenMayaMPx.MPxNode):

	# out_X = OpenMaya.MObject()
	# out_Y = OpenMaya.MObject()
	# out_Z = OpenMaya.MObject()


	in_ik = OpenMaya.MObject()
	in_fk = OpenMaya.MObject()
	out = OpenMaya.MObject()
	numOutPoints = OpenMaya.MObject()
	blend = OpenMaya.MObject()
	
	# 1. Constructor
	def __init__(self):
		OpenMayaMPx.MPxNode.__init__(self)

	def lerp(self, v0, v1, t):
		x =  (1 - t) * v0.x + t * v1.x
		y =  (1 - t) * v0.y + t * v1.y
		z =  (1 - t) * v0.z + t * v1.z
  		return OpenMaya.MFloatVector(x,y,z)
	
	def lerp2Double3(self, v0, v1, t):
		x = v0[0]
		y = v0[1]
		z = v0[2]
		if not v0[0] == v1[0]:
			x =  (1 - t) * v0[0] + t * v1[0]
		if not v0[1] == v1[1]:
			y =  (1 - t) * v0[1] + t * v1[1]
		if not v0[2] == v1[2]:
			z =  (1 - t) * v0[2] + t * v1[2]
  		return [x,y,z]

	def lerpDouble3(self, v0, v1, t):
		x = v0[0]
		y = v0[1]
		z = v0[2]
		if not abs(v0[0] == v1[0]) <= 0.001:
			x = (v0[0] * (1.0 - t)) + (v1[0] *t)
		if not abs(v0[1] == v1[1]) <= 0.001:
			y =  (v0[1] * (1.0 - t)) + (v1[1] *t)
		if not abs(v0[2] == v1[2]) <= 0.001:
			z =  (v0[2] * (1.0 - t)) + (v1[2] *t)
  		return [x,y,z]

	def compute(self, plug, dataBlock):

		# This can be optimized further by separating rotX, rotY and rotZ plug 
		# so that when rotX changes rotY and rotZ are not calculated.

		# TODO : check if previous values are same then dont run lerp calculation

		if plug == self.out:
    		# or plug == self.out_X or  plug == self.out_Y or plug == self.out_Z:
			dataHandle_blend = dataBlock.inputValue(self.blend)
			t  = dataHandle_blend.asDouble()

			# for Input array attributes
			dataHandle_inIkRot = dataBlock.inputArrayValue(self.in_ik)
			dataHandle_inFkRot = dataBlock.inputArrayValue(self.in_fk)

			# for Output array attributes
			dataHandle_outRot = dataBlock.outputArrayValue(self.out)
			arrayDataHandle_outRot = OpenMaya.MArrayDataHandle(dataHandle_outRot)

			in_ik_count = dataHandle_inIkRot.elementCount()
			in_fk_count = dataHandle_inFkRot.elementCount()
			out_count = arrayDataHandle_outRot.elementCount()

			# IK-input, FK-input or output count, whichever has lesser number of connections
			# Minimum requirement for lerp calculation to perform is that any nth array element
			# should have ik-input, fk-input and output node connected.
			lower_count = in_ik_count
			if lower_count > in_fk_count:
				lower_count = in_fk_count
			if lower_count > out_count:
				lower_count = out_count

			if lower_count > 0:	
				arrayDataBuilder_outRot = OpenMaya.MArrayDataBuilder(self.out, lower_count)

				for i in range(lower_count):
					# -- Reading Array Attribute
					# Get ik rotation values
					dataHandle_inIkRot.jumpToArrayElement(i)
					dataHandle_element = dataHandle_inIkRot.inputValue()
					ik_value = dataHandle_element.asDouble3()
			
					# Get fk rotation values
					dataHandle_inFkRot.jumpToArrayElement(i)
					dataHandle_element = dataHandle_inFkRot.inputValue()
					fk_value = dataHandle_element.asDouble3()

					lerp_value = self.lerpDouble3(fk_value, ik_value, t)

					# -- Writing Array Attribute
					arrayDataHandle_outRot.jumpToElement(i)
					dataHandle_element = arrayDataHandle_outRot.outputValue()
					dataHandle_element.set3Double(lerp_value[0], 
												lerp_value[1],
												lerp_value[2])
						
				arrayDataHandle_outRot.set(arrayDataBuilder_outRot)
				arrayDataHandle_outRot.setAllClean()
		else:
			return OpenMaya.kUnknownParameter

def nodeCreator():
	nodePrt = OpenMayaMPx.asMPxPtr(IKFKArrayDoubleBlend())
	return nodePrt

def nodeInitializer():
	nAttr = OpenMaya.MFnNumericAttribute()

	# 1. Create Attributes
	# -- Input Attribute : IK Rotation Array
	IKFKArrayDoubleBlend.in_ik = nAttr.createPoint( "in_ik", "in_ik")
	nAttr.setDefault(0.0, 0.0, 0.0)
	nAttr.setArray(1)
	nAttr.setUsesArrayDataBuilder(1)
	nAttr.setDisconnectBehavior(OpenMaya.MFnAttribute.kDelete)
	nAttr.setKeyable(1)
	nAttr.setStorable(1)
	nAttr.setReadable(1)
	nAttr.setWritable(1)

	# -- Input Attribute : FK Rotation Array
	IKFKArrayDoubleBlend.in_fk = nAttr.createPoint( "in_fk", "in_fk")
	nAttr.setDefault(0.0, 0.0, 0.0)
	nAttr.setArray(1)
	nAttr.setUsesArrayDataBuilder(1)
	nAttr.setDisconnectBehavior(OpenMaya.MFnAttribute.kDelete)
	nAttr.setKeyable(1)
	nAttr.setStorable(1)
	nAttr.setReadable(1)
	nAttr.setWritable(1)

	# -- Input Attribute : Blend 
	IKFKArrayDoubleBlend.blend = nAttr.create("blend", "bl", OpenMaya.MFnNumericData.kDouble, 0.0)
	nAttr.setStorable(1)
	nAttr.setKeyable(1)
	nAttr.setWritable(1)
	nAttr.setReadable(1)
	nAttr.setMin(0)
	nAttr.setMax(1)

	# -- Output Attribute : FK Rotation Array
	IKFKArrayDoubleBlend.out = nAttr.createPoint( "out", "out")
	nAttr.setArray(1)
	#nAttr.setUsesArrayDataBuilder(1)
	nAttr.setDisconnectBehavior(OpenMaya.MFnAttribute.kDelete)
	nAttr.setStorable(1)
	nAttr.setReadable(1)
	nAttr.setWritable(1)


	# 2. Add attibutes
	IKFKArrayDoubleBlend.addAttribute(IKFKArrayDoubleBlend.in_ik)
	IKFKArrayDoubleBlend.addAttribute(IKFKArrayDoubleBlend.in_fk)
	IKFKArrayDoubleBlend.addAttribute(IKFKArrayDoubleBlend.blend)
	IKFKArrayDoubleBlend.addAttribute(IKFKArrayDoubleBlend.out)


	# 3. Define Affects
	IKFKArrayDoubleBlend.attributeAffects(IKFKArrayDoubleBlend.in_ik, IKFKArrayDoubleBlend.out)
	IKFKArrayDoubleBlend.attributeAffects(IKFKArrayDoubleBlend.in_fk, IKFKArrayDoubleBlend.out)
	IKFKArrayDoubleBlend.attributeAffects(IKFKArrayDoubleBlend.blend, IKFKArrayDoubleBlend.out)

def initializePlugin(mobject):
	mplugin = OpenMayaMPx.MFnPlugin(mobject)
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


