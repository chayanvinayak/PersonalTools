import sys
import maya.OpenMaya as OpenMaya
import maya.OpenMayaMPx as OpenMayaMPx
import math


# http://hesperas.blog134.fc2.com/blog-entry-241.html

nodeName = "IKFKArrayRotationBlend"
nodeId = OpenMaya.MTypeId(0x00136582)

class IKFKArrayRotationBlend(OpenMayaMPx.MPxNode):

	out_rotX = OpenMaya.MObject()
	out_rotY = OpenMaya.MObject()
	out_rotZ = OpenMaya.MObject()

	in_ik_rot = OpenMaya.MObject()
	in_fk_rot = OpenMaya.MObject()

	out_rot = OpenMaya.MObject()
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
	
	def lerpDouble3(self, v0, v1, t):
		x =  (1 - t) * v0[0] + t * v1[0]
		y =  (1 - t) * v0[1] + t * v1[1]
		z =  (1 - t) * v0[2] + t * v1[2]
  		return [x,y,z]
	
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

	def compute(self, plug, dataBlock):

		# This can be optimized further by separating rotX, rotY and rotZ plug 
		# so that when rotX changes rotY and rotZ are not calculated.

		# TODO : check if previous values are same then dont run lerp calculation

		if plug == self.out_rot or plug == self.out_rotX or  plug == self.out_rotY or plug == self.out_rotZ:
			dataHandle_blend = dataBlock.inputValue(self.blend)
			t  = dataHandle_blend.asDouble()

			# for Input array attributes
			dataHandle_inIkRot = dataBlock.inputArrayValue(self.in_ik_rot)
			dataHandle_inFkRot = dataBlock.inputArrayValue(self.in_fk_rot)

			# for Output array attributes
			dataHandle_outRot = dataBlock.outputArrayValue(self.out_rot)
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
				arrayDataBuilder_outRot = OpenMaya.MArrayDataBuilder(self.out_rot, lower_count)

				for i in range(lower_count):
					# -- Reading Array Attribute
					# Get ik rotation values
					dataHandle_inIkRot.jumpToArrayElement(i)
					dataHandle_element = dataHandle_inIkRot.inputValue()
					ik_rot_value = dataHandle_element.asDouble3()
			
					# Get fk rotation values
					dataHandle_inFkRot.jumpToArrayElement(i)
					dataHandle_element = dataHandle_inFkRot.inputValue()
					fk_rot_value = dataHandle_element.asDouble3()

					lerp_trans_value = self.lerp2Double3(fk_rot_value, ik_rot_value, t)

					# -- Writing Array Attribute
					arrayDataHandle_outRot.jumpToElement(i)
					dataHandle_element = arrayDataHandle_outRot.outputValue()
					dataHandle_element.set3Double(lerp_trans_value[0], 
												lerp_trans_value[1],
												lerp_trans_value[2])
						
				arrayDataHandle_outRot.set(arrayDataBuilder_outRot)
				arrayDataHandle_outRot.setAllClean()
		else:
			return OpenMaya.kUnknownParameter

def nodeCreator():
	nodePrt = OpenMayaMPx.asMPxPtr(IKFKArrayRotationBlend())
	return nodePrt

def nodeInitializer():
	nAttr = OpenMaya.MFnNumericAttribute()
	uAttr = OpenMaya.MFnUnitAttribute()

	# 1. Create Attributes
	# -- Input Attribute : IK Rotation Array
	IKFKArrayRotationBlend.in_ik_rot = nAttr.create('in_ik_rot', 'in_ik_rot', uAttr.create("ik_px","ik_px",OpenMaya.MFnUnitAttribute.kAngle)
																    		, uAttr.create("ik_py","ik_py",OpenMaya.MFnUnitAttribute.kAngle)
																    		, uAttr.create("ik_pz","ik_pz",OpenMaya.MFnUnitAttribute.kAngle))
	nAttr.setArray(1)
	nAttr.setUsesArrayDataBuilder(1)
	nAttr.setDisconnectBehavior(OpenMaya.MFnAttribute.kDelete)
	nAttr.setKeyable(1)
	nAttr.setStorable(1)
	nAttr.setReadable(1)
	nAttr.setWritable(1)

	# -- Input Attribute : FK Rotation Array
	IKFKArrayRotationBlend.in_fk_rot = nAttr.create('in_fk_rot', 'in_fk_rot', uAttr.create("fk_px","fk_px",OpenMaya.MFnUnitAttribute.kAngle)
																    		, uAttr.create("fk_py","fk_py",OpenMaya.MFnUnitAttribute.kAngle)
																    		, uAttr.create("fk_pz","fk_pz",OpenMaya.MFnUnitAttribute.kAngle))
	nAttr.setArray(1)
	nAttr.setUsesArrayDataBuilder(1)
	nAttr.setDisconnectBehavior(OpenMaya.MFnAttribute.kDelete)
	nAttr.setKeyable(1)
	nAttr.setStorable(1)
	nAttr.setReadable(1)
	nAttr.setWritable(1)

	# -- Input Attribute : Blend 
	IKFKArrayRotationBlend.blend = nAttr.create("blend", "bl", OpenMaya.MFnNumericData.kDouble, 0.0)
	nAttr.setStorable(1)
	nAttr.setKeyable(1)
	nAttr.setWritable(1)
	nAttr.setReadable(1)
	nAttr.setMin(0)
	nAttr.setMax(1)

	# -- Output Attribute : FK Rotation Array
	IKFKArrayRotationBlend.out_rotX = uAttr.create("out_px","out_px",OpenMaya.MFnUnitAttribute.kAngle)
	IKFKArrayRotationBlend.out_rotY = uAttr.create("out_py","out_py",OpenMaya.MFnUnitAttribute.kAngle)
	IKFKArrayRotationBlend.out_rotZ = uAttr.create("out_pz","out_pz",OpenMaya.MFnUnitAttribute.kAngle)
	IKFKArrayRotationBlend.out_rot = nAttr.create('out_rot', 'out_rot', IKFKArrayRotationBlend.out_rotX 
																      , IKFKArrayRotationBlend.out_rotY
																      , IKFKArrayRotationBlend.out_rotZ)
	nAttr.setArray(1)
	#nAttr.setUsesArrayDataBuilder(1)
	nAttr.setDisconnectBehavior(OpenMaya.MFnAttribute.kDelete)
	nAttr.setStorable(1)
	nAttr.setReadable(1)
	nAttr.setWritable(1)


	# 2. Add attibutes
	IKFKArrayRotationBlend.addAttribute(IKFKArrayRotationBlend.in_ik_rot)
	IKFKArrayRotationBlend.addAttribute(IKFKArrayRotationBlend.in_fk_rot)
	IKFKArrayRotationBlend.addAttribute(IKFKArrayRotationBlend.blend)
	IKFKArrayRotationBlend.addAttribute(IKFKArrayRotationBlend.out_rot)


	# 3. Define Affects
	IKFKArrayRotationBlend.attributeAffects(IKFKArrayRotationBlend.in_ik_rot, IKFKArrayRotationBlend.out_rot)
	IKFKArrayRotationBlend.attributeAffects(IKFKArrayRotationBlend.in_fk_rot, IKFKArrayRotationBlend.out_rot)
	IKFKArrayRotationBlend.attributeAffects(IKFKArrayRotationBlend.blend, IKFKArrayRotationBlend.out_rot)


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


