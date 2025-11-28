# To auto load plugins in a folder add these lines in maya.env file located 
# at C:\Users\Valued Customer\Documents\maya\2022
# CVGPLUGINS = C:\gitRepo\mayaTools\Maya-API utils\IKFK_BlendNode
# MAYA_PLUG_IN_PATH = %REDSHIFT_PLUG_IN_PATH%;%CVGPLUGINS%
#
# IKFKBlend:  plugin to interpolate translations and rotations from a series of items/joints


import sys
import maya.OpenMaya as OpenMaya
import maya.OpenMayaMPx as OpenMayaMPx
import math
#from datetime import datetime - for locking the plugin/ set an expiry date

# http://hesperas.blog134.fc2.com/blog-entry-241.html

nodeName = "IKFKBlend"
nodeId = OpenMaya.MTypeId(0x00136582)
kAuthor = "Chayan Vinayak"
kVersion = '1.0'
class IKFKBlend(OpenMayaMPx.MPxNode):
	ik_rx = OpenMaya.MObject()
	ik_ry = OpenMaya.MObject()
	ik_rz = OpenMaya.MObject()

	fk_rx = OpenMaya.MObject()
	fk_ry = OpenMaya.MObject()
	fk_rz = OpenMaya.MObject()

	out_rx = OpenMaya.MObject()
	out_ry = OpenMaya.MObject()
	out_rz = OpenMaya.MObject()

	in_ik_rot = OpenMaya.MObject()
	in_fk_rot = OpenMaya.MObject()

	in_ik_trans = OpenMaya.MObject()
	in_fk_trans = OpenMaya.MObject()

	out_rot = OpenMaya.MObject()
	out_trans = OpenMaya.MObject()

	numOutPoints = OpenMaya.MObject()
	blend = OpenMaya.MObject()
	__tempLerp__ =OpenMaya.MFloatVector()
	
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
		self.__tempLerp__.x =  ((1.0 - t) * v0.x) + (t * v1.x)
		self.__tempLerp__.y =  ((1.0 - t) * v0.y) + (t * v1.y)
		self.__tempLerp__.z =  ((1.0 - t) * v0.z) + (t * v1.z)
		return self.__tempLerp__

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
		# if datetime.today().year > 2021:
		# 		return
		if plug != self.out_trans and plug != self.out_rot :
			return OpenMaya.kUnknownParameter
		#print plug.name()

		blend_val = dataBlock.inputValue(IKFKBlend.blend).asDouble()
		
		try:
			plugIndex = plug.logicalIndex()
			self.LerpPlug(dataBlock, plug, plugIndex, blend_val)
		except:
			self.LerpPlugArray(dataBlock, plug, blend_val)

	def LerpPlug(self, dataBlock, plug, plugIndex, blend_val):
		if plug == IKFKBlend.out_trans:
			arrayDataHandle_inIkTrans = dataBlock.inputArrayValue(IKFKBlend.in_ik_trans)
			arrayDataHandle_inFkTrans = dataBlock.inputArrayValue(IKFKBlend.in_fk_trans)
			arrayDataHandle_outTrans = dataBlock.outputArrayValue(IKFKBlend.out_trans)
			
			arrayDataHandle_inIkTrans.jumpToArrayElement(plugIndex)
			arrayDataHandle_inFkTrans.jumpToArrayElement(plugIndex)
			arrayDataHandle_outTrans.jumpToArrayElement(plugIndex)

			ik_value = arrayDataHandle_inIkTrans.inputValue().asFloatVector()
			fk_value = arrayDataHandle_inFkTrans.inputValue().asFloatVector()
			lerp_value = self.lerpVector(fk_value, ik_value, blend_val)
			arrayDataHandle_outTrans.outputValue().setMFloatVector(lerp_value)
			dataBlock.setClean(plug)
		
		elif plug == IKFKBlend.out_rot:
			arrayDataHandle_inIkRot	= dataBlock.inputArrayValue(IKFKBlend.in_ik_rot)
			arrayDataHandle_inFkRot	= dataBlock.inputArrayValue(IKFKBlend.in_fk_rot)
			arrayDataHandle_outRot = dataBlock.outputArrayValue(IKFKBlend.out_rot)
			
			arrayDataHandle_inIkRot.jumpToArrayElement(plugIndex)
			arrayDataHandle_inFkRot.jumpToArrayElement(plugIndex)
			arrayDataHandle_outRot.jumpToArrayElement(plugIndex)

			# Because we composing x,y,z in rotation by getting asDouble3() 
			# we get euler rotation value in radians.
			ik_rot = arrayDataHandle_inIkRot.inputValue().asDouble3()
			fk_rot = arrayDataHandle_inFkRot.inputValue().asDouble3()
			outRot = self.lerpDouble3(fk_rot, ik_rot, blend_val)
			#print str(math.degrees(ik_rot[0])) + " : " + str(math.degrees(ik_rot[1])) + " : " + str(math.degrees(ik_rot[2]))
			#print str(math.degrees(fk_rot[0])) + " : " + str(math.degrees(fk_rot[1])) + " : " + str(math.degrees(fk_rot[2]))
			#print " OUT : " + str(math.degrees(outRot[0])) + " : " + str(math.degrees(outRot[1])) + " : " + str(math.degrees(outRot[2]))
			arrayDataHandle_outRot.outputValue().set3Double(outRot[0], outRot[1], outRot[2])
			dataBlock.setClean(plug)

	def LerpPlugArray(self, dataBlock, plug, blend_val):
		# Iterating on complete array is necessary when plug comes in the form of ".out_rot" or ".out_trans"
		# instead of "out.rot[0]" or "out_trans[0]" or "out.rot[n]"
		# This is usually the case when a rig is attached with Human IK for animating with motion capture data
		# specially in Maya 2022
		# Maya 2018 used to send plug in the form of "out.rot[0]" or "out_trans[0]" 
		# but in Maya 2022 plug also comes in the form of ".out_rot" or ".out_trans"

		if plug == IKFKBlend.out_trans:
			arrayDataHandle_inIkTrans = dataBlock.inputArrayValue(IKFKBlend.in_ik_trans)
			arrayDataHandle_inFkTrans = dataBlock.inputArrayValue(IKFKBlend.in_fk_trans)
			arrayDataHandle_outTrans = dataBlock.outputArrayValue(IKFKBlend.out_trans)
			
			minElementCount = arrayDataHandle_outTrans.elementCount()
			if arrayDataHandle_inFkTrans.elementCount() < minElementCount:
				minElementCount = arrayDataHandle_inFkTrans.elementCount()
			if arrayDataHandle_inIkTrans.elementCount() < minElementCount:
				minElementCount = arrayDataHandle_inIkRot.elementCount()

			for i in range(minElementCount):
				plugIndex = i
				arrayDataHandle_inIkTrans.jumpToArrayElement(plugIndex)
				arrayDataHandle_inFkTrans.jumpToArrayElement(plugIndex)
				arrayDataHandle_outTrans.jumpToArrayElement(plugIndex)

				ik_value = arrayDataHandle_inIkTrans.inputValue().asFloatVector()
				fk_value = arrayDataHandle_inFkTrans.inputValue().asFloatVector()
				lerp_value = self.lerpVector(fk_value, ik_value, blend_val)
				arrayDataHandle_outTrans.outputValue().setMFloatVector(lerp_value)
			dataBlock.setClean(plug)
		
		elif plug == IKFKBlend.out_rot:
			arrayDataHandle_inIkRot	= dataBlock.inputArrayValue(IKFKBlend.in_ik_rot)
			arrayDataHandle_inFkRot	= dataBlock.inputArrayValue(IKFKBlend.in_fk_rot)
			arrayDataHandle_outRot = dataBlock.outputArrayValue(IKFKBlend.out_rot)
			
			minElementCount = arrayDataHandle_outRot.elementCount()
			if arrayDataHandle_inFkRot.elementCount() < minElementCount:
				minElementCount = arrayDataHandle_inFkRot.elementCount()
			if arrayDataHandle_inIkRot.elementCount() < minElementCount:
				minElementCount = arrayDataHandle_inIkRot.elementCount()

			for i in range(minElementCount):
				plugIndex = i
				arrayDataHandle_inIkRot.jumpToArrayElement(plugIndex)
				arrayDataHandle_inFkRot.jumpToArrayElement(plugIndex)
				arrayDataHandle_outRot.jumpToArrayElement(plugIndex)

				# Because we composing x,y,z in rotation by getting asDouble3() 
				# we get euler rotation value in radians.
				ik_rot = arrayDataHandle_inIkRot.inputValue().asDouble3()
				#print str(math.degrees(ik_rot[0])) + " : " + str(math.degrees(ik_rot[1])) + " : " + str(math.degrees(ik_rot[2]))
				fk_rot = arrayDataHandle_inFkRot.inputValue().asDouble3()
				#print str(math.degrees(fk_rot[0])) + " : " + str(math.degrees(fk_rot[1])) + " : " + str(math.degrees(fk_rot[2]))
				outRot = self.lerpDouble3(fk_rot, ik_rot, blend_val)
				#print " OUT : " + str(math.degrees(outRot[0])) + " : " + str(math.degrees(outRot[1])) + " : " + str(math.degrees(outRot[2]))
				arrayDataHandle_outRot.outputValue().set3Double(outRot[0], outRot[1], outRot[2])
			dataBlock.setClean(plug)


def nodeCreator():
	nodePrt = OpenMayaMPx.asMPxPtr(IKFKBlend())
	return nodePrt

def nodeInitializer():
	nAttr = OpenMaya.MFnNumericAttribute()
	uAttr = OpenMaya.MFnUnitAttribute()

	IKFKBlend.blend = nAttr.create("blend", "bl", OpenMaya.MFnNumericData.kDouble, 0.5)
	nAttr.setStorable(1)
	nAttr.setKeyable(1)
	nAttr.setWritable(1)
	nAttr.setReadable(1)
	nAttr.setMin(0.0)
	nAttr.setMax(1.0)

	IKFKBlend.in_ik_trans = nAttr.createPoint( "in_ik_trans", "in_ik_trans")
	nAttr.setDefault(0.0, 0.0, 0.0)
	nAttr.setArray(1)
	nAttr.setUsesArrayDataBuilder(1)
	nAttr.setDisconnectBehavior(OpenMaya.MFnAttribute.kDelete)
	nAttr.setKeyable(1)
	nAttr.setStorable(1)
	nAttr.setReadable(1)
	nAttr.setWritable(1)

	IKFKBlend.in_fk_trans = nAttr.createPoint( "in_fk_trans", "in_fk_trans")
	nAttr.setDefault(0.0, 0.0, 0.0)
	nAttr.setArray(1)
	nAttr.setUsesArrayDataBuilder(1)
	nAttr.setDisconnectBehavior(OpenMaya.MFnAttribute.kDelete)
	nAttr.setKeyable(1)
	nAttr.setStorable(1)
	nAttr.setReadable(1)
	nAttr.setWritable(1)

	IKFKBlend.out_trans = nAttr.createPoint( "out_trans", "out_trans")
	nAttr.setArray(1)
	nAttr.setUsesArrayDataBuilder(1)
	nAttr.setDisconnectBehavior(OpenMaya.MFnAttribute.kDelete)
	nAttr.setWritable(False)
	nAttr.setStorable(False)
	nAttr.setReadable(True)

	IKFKBlend.ik_rx = uAttr.create("ik_rx","ik_rx",OpenMaya.MFnUnitAttribute.kAngle)
	IKFKBlend.ik_ry = uAttr.create("ik_ry","ik_ry",OpenMaya.MFnUnitAttribute.kAngle)
	IKFKBlend.ik_rz = uAttr.create("ik_rz","ik_rz",OpenMaya.MFnUnitAttribute.kAngle)
	IKFKBlend.in_ik_rot = nAttr.create('in_ik_rot', 'in_ik_rot', IKFKBlend.ik_rx, IKFKBlend.ik_ry, IKFKBlend.ik_rz)
	nAttr.setArray(1)
	nAttr.setUsesArrayDataBuilder(1)
	nAttr.setDisconnectBehavior(OpenMaya.MFnAttribute.kDelete)
	nAttr.setKeyable(1)
	nAttr.setStorable(1)
	nAttr.setReadable(1)
	nAttr.setWritable(1)

	IKFKBlend.fk_rx = uAttr.create("fk_rx","fk_rx",OpenMaya.MFnUnitAttribute.kAngle)
	IKFKBlend.fk_ry = uAttr.create("fk_ry","fk_ry",OpenMaya.MFnUnitAttribute.kAngle)
	IKFKBlend.fk_rz = uAttr.create("fk_rz","fk_rz",OpenMaya.MFnUnitAttribute.kAngle)
	IKFKBlend.in_fk_rot = nAttr.create('in_fk_rot', 'in_fk_rot', IKFKBlend.fk_rx, IKFKBlend.fk_ry, IKFKBlend.fk_rz)
	nAttr.setArray(1)
	nAttr.setUsesArrayDataBuilder(1)
	nAttr.setDisconnectBehavior(OpenMaya.MFnAttribute.kDelete)
	nAttr.setKeyable(1)
	nAttr.setStorable(1)
	nAttr.setReadable(1)
	nAttr.setWritable(1)

	IKFKBlend.out_rx = uAttr.create("out_rx","out_rx",OpenMaya.MFnUnitAttribute.kAngle)
	IKFKBlend.out_ry = uAttr.create("out_ry","out_ry",OpenMaya.MFnUnitAttribute.kAngle)
	IKFKBlend.out_rz = uAttr.create("out_rz","out_rz",OpenMaya.MFnUnitAttribute.kAngle)
	IKFKBlend.out_rot = nAttr.create('out_rot', 'out_rot', IKFKBlend.out_rx	, IKFKBlend.out_ry, IKFKBlend.out_rz)
	nAttr.setArray(1)
	nAttr.setUsesArrayDataBuilder(1)
	nAttr.setDisconnectBehavior(OpenMaya.MFnAttribute.kDelete)
	nAttr.setWritable(False)
	nAttr.setStorable(False)
	nAttr.setReadable(True)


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
	mplugin = OpenMayaMPx.MFnPlugin(mobject, kAuthor, kVersion, '2018')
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


