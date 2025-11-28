import sys
import maya.OpenMaya as OpenMaya
import maya.OpenMayaMPx as OpenMayaMPx
import math


# http://hesperas.blog134.fc2.com/blog-entry-241.html

nodeName = "IKFKBlend"
nodeId = OpenMaya.MTypeId(0x00136582)

class IKFKBlend(OpenMayaMPx.MPxNode):

	in_ik_rx = OpenMaya.MObject()
	in_ik_ry = OpenMaya.MObject()
	in_ik_rz = OpenMaya.MObject()
	in_ik_rot = OpenMaya.MObject()


	in_fk_rx = OpenMaya.MObject()
	in_fk_ry = OpenMaya.MObject()
	in_fk_rz = OpenMaya.MObject()
	in_fk_rot = OpenMaya.MObject()

	in_ik_tx = OpenMaya.MObject()
	in_ik_ty = OpenMaya.MObject()
	in_ik_tz = OpenMaya.MObject()
	in_ik_trans = OpenMaya.MObject()

	in_fk_tx = OpenMaya.MObject()
	in_fk_ty = OpenMaya.MObject()
	in_fk_tz = OpenMaya.MObject()	
	in_fk_trans = OpenMaya.MObject()

	out_rx = OpenMaya.MObject()
	out_ry = OpenMaya.MObject()
	out_rz = OpenMaya.MObject()
	out_rot = OpenMaya.MObject()

	out_tx = OpenMaya.MObject()
	out_ty = OpenMaya.MObject()
	out_tz = OpenMaya.MObject()
	out_trans = OpenMaya.MObject()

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
	
	def RoundDecimals(self, x):
		print x
		print round(x,6)
		return round(x,6)

	def lerp2FloatVector(self, v0, v1, t):
		mFloatVector_lerp = OpenMaya.MFloatVector()
		# x = v0.x
		# y = v0.y
		# z = v0.z
		# if both value differ by less than 0.001
		if not abs(v0.x == v1.x) <= 0.001:
			mFloatVector_lerp.x = (v0.x * (1.0 - t)) + (v1.x *t)
		if not abs(v0.y == v1.y) <= 0.001:
			mFloatVector_lerp.y =  (v0.y * (1.0 - t)) + (v1.y *t)
		if not abs(v0.z == v1.z) <= 0.001:
			mFloatVector_lerp.z =  (v0.z * (1.0 - t)) + (v1.z *t)
		return mFloatVector_lerp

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
		# x = self.RoundDecimals(x)
		# y = self.RoundDecimals(y)
		# z = self.RoundDecimals(z)
		return [x,y,z]

	def floatArrayPlugCompute(self, ikplug, fkPlug, outPlug, blendPlug, plug, dataBlock):
		blend_value = dataBlock.inputValue(blendPlug).asDouble()
		ik_value = dataBlock.inputArrayValue(ikplug).jumpToArrayElement(plug.logicalIndex()).asDouble()
		fk_value = dataBlock.inputArrayValue(fkPlug).jumpToArrayElement(plug.logicalIndex()).asDouble()
		lerp_value = (ik_value * (1.0 - blend_value)) + (fk_value * blend_value)
		dataBlock.outputArrayValue(outPlug).builder().addElement(plug.logicalIndex()).setFloat(lerp_value)
		dataBlock.setClean(plug)

	def floatPlugCompute(self, ikplug, fkPlug, outPlug, blendPlug, plug, dataBlock):
		blend_value = dataBlock.inputValue(blendPlug).asDouble()
		ik_value = dataBlock.inputValue(ikplug).asDouble()
		fk_value = dataBlock.inputValue(fkPlug).asDouble()
		lerp_value = (ik_value * (1.0 - blend_value)) + (fk_value * blend_value)
		print lerp_value
		dataBlock.outputValue(outPlug).setDouble(lerp_value)
		dataBlock.setClean(plug)

	def anglePlugCompute(self, ikplug, fkPlug, outPlug, blendPlug, plug, dataBlock):
		blend_value = dataBlock.inputValue(blendPlug).asDouble()
		ik_value = dataBlock.inputArrayValue(ikplug).asAngle()
		fk_value = dataBlock.inputValue(fkPlug).asAngle()
		lerp_value = (ik_value * (1.0 - blend_value)) + (fk_value * blend_value)
		print lerp_value
		mAngle = OpenMaya.MAngle(lerp_value, OpenMaya.MAngle.kDegrees)
		dataBlock.outputValue(outPlug).setMAngle(mAngle)
		dataBlock.setClean(plug)

	def float3ArrayPlugCompute(self, ikplug, fkPlug, outPlug, blendPlug, plug, dataBlock):
		pass
		#blend_value = dataBlock.inputValue(blendPlug).asDouble()
		#mDataHandle_ik_value = dataBlock.inputArrayValue(ikplug).jumpToArrayElement(plug.logicalIndex())
		# ik_x = mDataHandle_ik_value.child(x).asDouble3()
		# ik_y = mDataHandle_ik_value.child(y).asDouble3()
		# ik_z = mDataHandle_ik_value.child(z).asDouble3()
		# ik_value = [ik_x, ik_y, ik_z]

		# fk_value = dataBlock.inputArrayValue(fkPlug).jumpToArrayElement(plug.logicalIndex())
		# .asDouble3()
		# lerp_value = (ik_value * (1.0 - blend_value)) + (fk_value * blend_value)
		# dataBlock.outputArrayValue(outPlug).builder().addElement(plug.logicalIndex()).setDouble3(lerp_value)
		# dataBlock.setClean(plug)
	
	# def angle3ArrayPlugCompute(self, ikplug, fkPlug, outPlug, blendPlug, plug, dataBlock):
	# 	blend_value = dataBlock.inputValue(blendPlug).asDouble()
	# 	ik_value = dataBlock.inputArrayValue(ikplug).jumpToArrayElement(plug.logicalIndex()).asDouble3()
	# 	fk_value = dataBlock.inputArrayValue(fkPlug).jumpToArrayElement(plug.logicalIndex()).asDouble3()
		# 	ik_x = mDataHandle_ik_value.child(x).asAngle().asDegrees()
		# ik_y = mDataHandle_ik_value.child(y).asAngle().asDegrees()
		# ik_z = mDataHandle_ik_value.child(z).asAngle().asDegrees()
		# ik_value = [ik_x, ik_y, ik_z]
	# 	lerp_value = (ik_value * (1.0 - blend_value)) + (fk_value * blend_value)
	# 	dataBlock.outputArrayValue(outPlug).builder().addElement(plug.logicalIndex()).setDouble3(lerp_value)
	# 	dataBlock.setClean(plug)

	def compute(self, plug, dataBlock):
		# This can be optimized further by separating rotX, rotY and rotZ plug 
		# so that when rotX changes rotY and rotZ are not calculated.
		# TODO : check if previous values are same then dont run lerp calculation
		print plug.name()
		
		if plug.parent() == self:
			#if plug == self.out_trans:
			return true
				#float3ArrayPlugCompute(self, IKFKBlend.in_ik_trans, IKFKBlend.in_fk_trans, IKFKBlend.out_trans, blendPlug, plug, dataBlock)
		else:
			print "Not Parent"
			# if plug == IKFKBlend.out_tx:
			# 	self.floatPlugCompute(self.in_ik_tx, self.in_fk_tx, self.out_tx, self.blend, plug, dataBlock)
			# elif plug == IKFKBlend.out_ty:
			# 	self.floatPlugCompute(IKFKBlend.in_ik_ty, IKFKBlend.in_fk_ty, IKFKBlend.out_ty, IKFKBlend.blend, plug, dataBlock)
			# elif plug == IKFKBlend.out_tz:
			# 	self.floatPlugCompute(IKFKBlend.in_ik_tz, IKFKBlend.in_fk_tz, IKFKBlend.out_tz, IKFKBlend.blend, plug, dataBlock)
			# elif plug == IKFKBlend.out_rx:
			# 	self.anglePlugCompute(IKFKBlend.in_ik_rx, IKFKBlend.in_fk_rx, IKFKBlend.out_rx, IKFKBlend.blend, plug, dataBlock)
			# elif plug == IKFKBlend.out_ry:
			# 	self.anglePlugCompute(IKFKBlend.in_ik_ry, IKFKBlend.in_fk_ry, IKFKBlend.out_ry, IKFKBlend.blend, plug, dataBlock)
			# elif plug == IKFKBlend.out_rz:
			# 	self.anglePlugCompute(IKFKBlend.in_ik_rz, IKFKBlend.in_fk_rz, IKFKBlend.out_rz, IKFKBlend.blend, plug, dataBlock)
	
			# if plug == IKFKBlend.out_trans:
			# 	dataHandle_blend = dataBlock.inputValue(IKFKBlend.blend)
			# 	t  = dataHandle_blend.asFloat()

			# 	# for Input array attributes
			# 	dataHandle_inIkTrans = dataBlock.inputArrayValue(IKFKBlend.in_ik_trans)
			# 	dataHandle_inFkTrans = dataBlock.inputArrayValue(IKFKBlend.in_fk_trans)

			# 	# for Output array attributes
			# 	dataHandle_outTrans = dataBlock.outputArrayValue(IKFKBlend.out_trans)
			# 	databuilder_outTrans = dataHandle_outTrans.builder()
			# 	# -- Reading Array Attribute
			# 	# Get ik translation values
			# 	dataHandle_inIkTrans.jumpToArrayElement(plug.logicalIndex())
			# 	dataHandle_element = dataHandle_inIkTrans.inputValue()
			# 	ik_value = dataHandle_element.asDouble3()

			# 	# Get fk translation values
			# 	dataHandle_inFkTrans.jumpToArrayElement(plug.logicalIndex())
			# 	dataHandle_element = dataHandle_inFkTrans.inputValue()
			# 	fk_value = dataHandle_element.asDouble3()

			# 	lerp_value = self.lerpDouble3(fk_value, ik_value, t)
			# 	mFloatVector_lerp = OpenMaya.MFloatVector(lerp_value[0], lerp_value[1], lerp_value[2]) #self.lerp2FloatVector(fk_value, ik_value, t)
			# 	# -- Writing Array Attribute
			# 	#dataHandle_outTrans.jumpToElement(plug.logicalIndex())
			# 	#dataHandle_element = dataHandle_outTrans.outputValue()
			# 	dataHandle_element = databuilder_outTrans.addElement(plug.logicalIndex())
			# 	#dataHandle_element.set3Double(1.0,1.0,1.0)
			# 	# self.mFloatVector_lerp.x = lerp_value[0];
			# 	# self.mFloatVector_lerp.y = lerp_value[1];			
			# 	# self.mFloatVector_lerp.z = lerp_value[2];

			# 	print mFloatVector_lerp.x 
			# 	print mFloatVector_lerp.y
			# 	print mFloatVector_lerp.z
			# 	#dataHandle_element.setMFloatVector(mFloatVector_lerp)
			# 	dataHandle_element.set3Double(mFloatVector_lerp.x,
			# 								mFloatVector_lerp.y,
			# 								mFloatVector_lerp.z)
			# 	dataBlock.setClean(plug)

			# elif plug == IKFKBlend.out_rot:
			# 	dataHandle_blend = dataBlock.inputValue(IKFKBlend.blend)
			# 	t  = dataHandle_blend.asFloat()

			# 	# for Input array attributes
			# 	dataHandle_inIkRot = dataBlock.inputArrayValue(IKFKBlend.in_ik_rot)
			# 	dataHandle_inFkRot = dataBlock.inputArrayValue(IKFKBlend.in_fk_rot)

			# 	# for Output array attributes
			# 	dataHandle_outRot = dataBlock.outputArrayValue(IKFKBlend.out_rot)
			# 	dataBuilder_outRot = dataHandle_outRot.builder()
			# 	# IK-input, FK-input or output count, whichever has lesser number of connections
			# 	# Minimum requirement for lerp calculation to perform is that any nth array element
			# 	# should have ik-input, fk-input and output node connected.

			# 	# -- Reading Array Attribute
			# 	# Get ik rotation values
			# 	dataHandle_inIkRot.jumpToArrayElement(plug.logicalIndex())
			# 	dataHandle_element = dataHandle_inIkRot.inputValue()
			# 	ik_rot_value = dataHandle_element.asDouble3()

			# 	# Get fk rotation values
			# 	dataHandle_inFkRot.jumpToArrayElement(plug.logicalIndex())
			# 	dataHandle_element = dataHandle_inFkRot.inputValue()
			# 	fk_rot_value = dataHandle_element.asDouble3()

			# 	lerp_rot_value = self.lerpDouble3(fk_rot_value, ik_rot_value, t)
			# 	mFloatVector_lerp = OpenMaya.MFloatVector(lerp_rot_value[0], lerp_rot_value[1], lerp_rot_value[2]) #self.lerp2FloatVector(fk_rot_value, fk_rot_value, t)

			# 	# -- Writing Array Attribute
			# 	#dataHandle_outRot.jumpToElement(plug.logicalIndex())
			# 	#dataHandle_element = dataHandle_outRot.outputValue()
			# 	dataHandle_element = dataBuilder_outRot.addElement(plug.logicalIndex())
			# 	dataHandle_element.set3Double(lerp_rot_value[0], 
			# 								lerp_rot_value[1],
			# 								lerp_rot_value[2])
			# 	#dataHandle_element.setMFloatVector(mFloatVector_lerp)
			# 	dataBlock.setClean(plug)
			# else:
			# 	return OpenMaya.kUnknownParameter

def nodeCreator():
	nodePrt = OpenMayaMPx.asMPxPtr(IKFKBlend())
	return nodePrt

def nodeInitializer():
	nAttr = OpenMaya.MFnNumericAttribute()
	uAttr = OpenMaya.MFnUnitAttribute()

	# 1. Create Attributes
	# -- Input Attribute : IK Rotation Array
	IKFKBlend.in_ik_rot = nAttr.create('in_ik_rot', 'in_ik_rot', uAttr.create("ik_px","ik_px",OpenMaya.MFnUnitAttribute.kAngle)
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
	IKFKBlend.in_fk_rot = nAttr.create('in_fk_rot', 'in_fk_rot', uAttr.create("fk_px","fk_px",OpenMaya.MFnUnitAttribute.kAngle)
																    		, uAttr.create("fk_py","fk_py",OpenMaya.MFnUnitAttribute.kAngle)
																    		, uAttr.create("fk_pz","fk_pz",OpenMaya.MFnUnitAttribute.kAngle))
	nAttr.setArray(1)
	nAttr.setUsesArrayDataBuilder(1)
	nAttr.setDisconnectBehavior(OpenMaya.MFnAttribute.kDelete)
	nAttr.setKeyable(1)
	nAttr.setStorable(1)
	nAttr.setReadable(1)
	nAttr.setWritable(1)

	# -- Input Attribute : IK Translation Array	
	# IKFKBlend.in_ik_tx = nAttr.create("in_ik_tx","in_ik_tx", OpenMaya.MFnNumericData.kDouble)
	# IKFKBlend.in_ik_ty = nAttr.create("in_ik_ty","in_ik_ty", OpenMaya.MFnNumericData.kDouble)
	# IKFKBlend.in_ik_tz = nAttr.create("in_ik_tz","in_ik_tz", OpenMaya.MFnNumericData.kDouble)
	# IKFKBlend.in_ik_trans = nAttr.create("in_ik_trans", "in_ik_trans", IKFKBlend.in_ik_tx 
	# 														   , IKFKBlend.in_ik_ty
	# 														   , IKFKBlend.in_ik_tz)

	IKFKBlend.in_ik_trans = nAttr.createPoint( "in_ik_trans", "in_ik_trans")
	#nAttr.setDefault(0.0, 0.0, 0.0)
	nAttr.setArray(1)
	nAttr.setUsesArrayDataBuilder(1)
	nAttr.setDisconnectBehavior(OpenMaya.MFnAttribute.kDelete)
	nAttr.setKeyable(1)
	nAttr.setStorable(1)
	nAttr.setReadable(1)
	nAttr.setWritable(1)

	# -- Input Attribute : FK Translation Array
	# IKFKBlend.in_fk_tx = nAttr.create("in_fk_tx","in_fk_tx",OpenMaya.MFnNumericData.kDouble)
	# IKFKBlend.in_fk_ty = nAttr.create("in_fk_ty","in_fk_ty",OpenMaya.MFnNumericData.kDouble)
	# IKFKBlend.in_fk_tz = nAttr.create("in_fk_tz","in_fk_tz",OpenMaya.MFnNumericData.kDouble)
	# IKFKBlend.in_fk_trans = nAttr.create('in_fk_trans', 'in_fk_trans', IKFKBlend.in_fk_tx 
	# 														   , IKFKBlend.in_fk_ty
	# 														   , IKFKBlend.in_fk_tz)
	IKFKBlend.in_fk_trans = nAttr.createPoint( "in_fk_trans", "in_fk_trans")
	#nAttr.setDefault(0.0, 0.0, 0.0)
	nAttr.setArray(1)
	nAttr.setUsesArrayDataBuilder(1)
	nAttr.setDisconnectBehavior(OpenMaya.MFnAttribute.kDelete)
	nAttr.setKeyable(1)
	nAttr.setStorable(1)
	nAttr.setReadable(1)
	nAttr.setWritable(1)

	# -- Input Attribute : Blend 
	IKFKBlend.blend = nAttr.create("blend", "bl", OpenMaya.MFnNumericData.kDouble, 0.0)
	nAttr.setStorable(1)
	nAttr.setKeyable(1)
	nAttr.setWritable(1)
	nAttr.setReadable(1)
	nAttr.setMin(0)
	nAttr.setMax(1)

	# -- Output Attribute : FK Rotation Array
	IKFKBlend.out_rx = uAttr.create("out_rx","out_rx",OpenMaya.MFnUnitAttribute.kAngle)
	IKFKBlend.out_ry = uAttr.create("out_ry","out_ry",OpenMaya.MFnUnitAttribute.kAngle)
	IKFKBlend.out_rz = uAttr.create("out_rz","out_rz",OpenMaya.MFnUnitAttribute.kAngle)
	IKFKBlend.out_rot = nAttr.create('out_rot', 'out_rot', IKFKBlend.out_rx 
																      , IKFKBlend.out_ry
																      , IKFKBlend.out_rz)
	nAttr.setArray(1)
	nAttr.setUsesArrayDataBuilder(1)
	nAttr.setDisconnectBehavior(OpenMaya.MFnAttribute.kDelete)
	nAttr.setStorable(1)
	nAttr.setReadable(1)
	nAttr.setWritable(1)


	IKFKBlend.out_tx = nAttr.create("out_tx","out_tx", OpenMaya.MFnNumericData.kDouble)
	IKFKBlend.out_ty = nAttr.create("out_ty","out_ty", OpenMaya.MFnNumericData.kDouble)
	IKFKBlend.out_tz = nAttr.create("out_tz","out_tz", OpenMaya.MFnNumericData.kDouble)
	IKFKBlend.out_trans = nAttr.create('out_trans', 'out_trans', IKFKBlend.out_tx 
																      , IKFKBlend.out_ty
																      , IKFKBlend.out_tz)

	#IKFKBlend.out_trans = nAttr.createPoint("out_trans", "out_trans")
	nAttr.setArray(1)
	nAttr.setUsesArrayDataBuilder(1)
	nAttr.setDisconnectBehavior(OpenMaya.MFnAttribute.kDelete)
	nAttr.setStorable(1)
	nAttr.setReadable(1)
	nAttr.setWritable(1)

	# 2. Add attibutes
	IKFKBlend.addAttribute(IKFKBlend.blend)
	IKFKBlend.addAttribute(IKFKBlend.in_ik_rot)
	IKFKBlend.addAttribute(IKFKBlend.in_fk_rot)
	IKFKBlend.addAttribute(IKFKBlend.in_ik_trans)
	IKFKBlend.addAttribute(IKFKBlend.in_fk_trans)	
	IKFKBlend.addAttribute(IKFKBlend.out_rot)
	IKFKBlend.addAttribute(IKFKBlend.out_trans)

	# 3. Define Affects
	IKFKBlend.attributeAffects(IKFKBlend.in_ik_rot, IKFKBlend.out_rot)
	IKFKBlend.attributeAffects(IKFKBlend.in_fk_rot, IKFKBlend.out_rot)
	IKFKBlend.attributeAffects(IKFKBlend.blend, IKFKBlend.out_rot)
	IKFKBlend.attributeAffects(IKFKBlend.in_ik_trans, IKFKBlend.out_trans)
	IKFKBlend.attributeAffects(IKFKBlend.in_fk_trans, IKFKBlend.out_trans)
	IKFKBlend.attributeAffects(IKFKBlend.blend, IKFKBlend.out_trans)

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


