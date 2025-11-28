import sys
import maya.OpenMaya as OpenMaya
import maya.OpenMayaMPx as OpenMayaMPx
import math


# http://hesperas.blog134.fc2.com/blog-entry-241.html

nodeName = "IKFKRotationBlendNode"
nodeId = OpenMaya.MTypeId(0x00136580)

class IKFKRotationBlendNode(OpenMayaMPx.MPxNode):
	# Rotation handles
	ik_px0 = OpenMaya.MObject()
	ik_py0 = OpenMaya.MObject()
	ik_pz0 = OpenMaya.MObject()
	ik_p0 = OpenMaya.MObject()

	ik_px1 = OpenMaya.MObject()
	ik_py1 = OpenMaya.MObject()
	ik_pz1 = OpenMaya.MObject()
	ik_p1 = OpenMaya.MObject()

	ik_px2 = OpenMaya.MObject()
	ik_py2 = OpenMaya.MObject()
	ik_pz2 = OpenMaya.MObject()
	ik_p2 = OpenMaya.MObject()

	fk_px0 = OpenMaya.MObject()
	fk_py0 = OpenMaya.MObject()
	fk_pz0 = OpenMaya.MObject()
	fk_p0 = OpenMaya.MObject()

	fk_px1 = OpenMaya.MObject()
	fk_py1 = OpenMaya.MObject()
	fk_pz1 = OpenMaya.MObject()
	fk_p1 = OpenMaya.MObject()

	fk_px2 = OpenMaya.MObject()
	fk_py2 = OpenMaya.MObject()
	fk_pz2 = OpenMaya.MObject()	
	fk_p2 = OpenMaya.MObject()

	px0 = OpenMaya.MObject()
	py0 = OpenMaya.MObject()
	pz0 = OpenMaya.MObject()
	p0 = OpenMaya.MObject()

	px1 = OpenMaya.MObject()
	py1 = OpenMaya.MObject()
	pz1 = OpenMaya.MObject()
	p1 = OpenMaya.MObject()

	px2 = OpenMaya.MObject()
	py2 = OpenMaya.MObject()
	pz2 = OpenMaya.MObject()	
	p2 = OpenMaya.MObject()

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

	def compute(self, plug, dataBlock):
		dataHandle_blend = dataBlock.inputValue(self.blend)
		t  = dataHandle_blend.asDouble()

		if (plug == self.p0 ):
			dataHandle_ik_p0 = dataBlock.inputValue(self.ik_p0)
			double_ik_p0 = dataHandle_ik_p0.asDouble3()

			dataHandle_fk_p0 = dataBlock.inputValue(self.fk_p0)
			double_fk_p0 = dataHandle_fk_p0.asDouble3()

			double_p0 = self.lerpDouble3(double_fk_p0, double_ik_p0, t)

			dataHandleOut = dataBlock.outputValue(self.px0)
			dataHandleOut.setDouble(double_p0[0])
			dataHandleOut = dataBlock.outputValue(self.py0)
			dataHandleOut.setDouble(double_p0[1])
			dataHandleOut = dataBlock.outputValue(self.pz0)
			dataHandleOut.setDouble(double_p0[2])

			dataHandleOut = dataBlock.outputValue(self.p0)
			dataHandleOut.set3Double(double_p0[0], double_p0[1], double_p0[2])


			#- Tell Maya the plug is now clean
			dataBlock.setClean(plug)
			dataBlock.setClean(self.px0)
			dataBlock.setClean(self.py0)
			dataBlock.setClean(self.pz0)
			dataBlock.setClean(self.p0)


		if (plug == self.p1):
			dataHandle_ik_p1 = dataBlock.inputValue(self.ik_p1)
			double_ik_p1 = dataHandle_ik_p1.asDouble3()

			dataHandle_fk_p1 = dataBlock.inputValue(self.fk_p1)
			double_fk_p1 = dataHandle_fk_p1.asDouble3()

			double_p1 = self.lerpDouble3(double_fk_p1, double_ik_p1, t)

			dataHandleOut = dataBlock.outputValue(self.px1)
			dataHandleOut.setDouble(double_p1[0])
			dataHandleOut = dataBlock.outputValue(self.py1)
			dataHandleOut.setDouble(double_p1[1])
			dataHandleOut = dataBlock.outputValue(self.pz1)
			dataHandleOut.setDouble(double_p1[2])

			# print ("Input 1 : " + str(double_ik_p1[0]) + " : " + str(double_ik_p1[1]) + " : " + str(double_ik_p1[2]))
			# print ("Input 2 : " + str(double_fk_p1[0]) + " : " + str(double_fk_p1[1]) + " : " + str(double_fk_p1[2]))
			# print ("Output  : " + str(double_p1[0]) + " : " + str(double_p1[1]) + " : " + str(double_p1[2]))

			dataHandleOut = dataBlock.outputValue(self.p1)		
			dataHandleOut.set3Double(double_p1[0], double_p1[1], double_p1[2])


			# dataHandleOut = dataBlock.inputValue(self.px1)
			# x = dataHandleOut.asDouble()
			# dataHandleOut = dataBlock.inputValue(self.py1)
			# y = dataHandleOut.asDouble()
			# dataHandleOut = dataBlock.inputValue(self.pz1)
			# z = dataHandleOut.asDouble()
			# print ("Output H  : " + str(x) + " : " + str(y) + " : " + str(z))

			dataBlock.setClean(plug)
			dataBlock.setClean(self.px1)
			dataBlock.setClean(self.py1)
			dataBlock.setClean(self.pz1)
			dataBlock.setClean(self.p1)

			
		if (plug == self.p2):
			dataHandle_ik_p2 = dataBlock.inputValue(self.ik_p2)
			double_ik_p2 = dataHandle_ik_p2.asDouble3()

			dataHandle_fk_p2 = dataBlock.inputValue(self.fk_p2)
			double_fk_p2 = dataHandle_fk_p2.asDouble3()

			double_p2 = self.lerpDouble3(double_fk_p2, double_ik_p2, t)

			dataHandleOut = dataBlock.outputValue(self.px2)
			dataHandleOut.setDouble(double_p2[0])
			dataHandleOut = dataBlock.outputValue(self.py2)
			dataHandleOut.setDouble(double_p2[1])
			dataHandleOut = dataBlock.outputValue(self.pz2)
			dataHandleOut.setDouble(double_p2[2])

			dataHandleOut = dataBlock.outputValue(self.p2)		
			dataHandleOut.set3Double(double_p2[0], double_p2[1], double_p2[2])
			
			dataBlock.setClean(plug)
			dataBlock.setClean(self.px2)
			dataBlock.setClean(self.py2)
			dataBlock.setClean(self.pz2)
			dataBlock.setClean(self.p2)

		else:
			return OpenMaya.kUnknownParameter

def nodeCreator():
	nodePrt = OpenMayaMPx.asMPxPtr(IKFKRotationBlendNode())
	return nodePrt

def nodeInitializer():
	nAttr = OpenMaya.MFnNumericAttribute()
	uAttr = OpenMaya.MFnUnitAttribute()

	# 1. Define inputs and outputs
	# Input1 ----------------
	IKFKRotationBlendNode.ik_px0 = uAttr.create("ik_px0","ik_px0",OpenMaya.MFnUnitAttribute.kAngle)
	IKFKRotationBlendNode.ik_py0 = uAttr.create("ik_py0","ik_py0",OpenMaya.MFnUnitAttribute.kAngle)
	IKFKRotationBlendNode.ik_pz0 = uAttr.create("ik_pz0","ik_pz0",OpenMaya.MFnUnitAttribute.kAngle)
	IKFKRotationBlendNode.ik_p0 = nAttr.create('ik_p0', 'ik_p0',	IKFKRotationBlendNode.ik_px0, IKFKRotationBlendNode.ik_py0, IKFKRotationBlendNode.ik_pz0)
	#nAttr.setChannelBox(1)
	nAttr.setKeyable(1)
	nAttr.setStorable(1)
	nAttr.setReadable(1)
	nAttr.setWritable(1)

	IKFKRotationBlendNode.ik_px1 = uAttr.create("ik_px1","ik_px1",OpenMaya.MFnUnitAttribute.kAngle)
	IKFKRotationBlendNode.ik_py1 = uAttr.create("ik_py1","ik_py1",OpenMaya.MFnUnitAttribute.kAngle)
	IKFKRotationBlendNode.ik_pz1 = uAttr.create("ik_pz1","ik_pz1",OpenMaya.MFnUnitAttribute.kAngle)
	IKFKRotationBlendNode.ik_p1 = nAttr.create('ik_p1', 'ik_p1',	IKFKRotationBlendNode.ik_px1, IKFKRotationBlendNode.ik_py1, IKFKRotationBlendNode.ik_pz1)
	nAttr.setKeyable(1)
	nAttr.setStorable(1)
	nAttr.setReadable(1)
	nAttr.setWritable(1)

	IKFKRotationBlendNode.ik_px2 = uAttr.create("ik_px2","ik_px2",OpenMaya.MFnUnitAttribute.kAngle)
	IKFKRotationBlendNode.ik_py2 = uAttr.create("ik_py2","ik_py2",OpenMaya.MFnUnitAttribute.kAngle)
	IKFKRotationBlendNode.ik_pz2 = uAttr.create("ik_pz2","ik_pz2",OpenMaya.MFnUnitAttribute.kAngle)
	IKFKRotationBlendNode.ik_p2 = nAttr.create('ik_p2', 'ik_p2',	IKFKRotationBlendNode.ik_px2, IKFKRotationBlendNode.ik_py2, IKFKRotationBlendNode.ik_pz2)
	nAttr.setKeyable(1)
	nAttr.setStorable(1)
	nAttr.setReadable(1)
	nAttr.setWritable(1)


	IKFKRotationBlendNode.fk_px0 = uAttr.create("fk_px0","fk_px0",OpenMaya.MFnUnitAttribute.kAngle)
	IKFKRotationBlendNode.fk_py0 = uAttr.create("fk_py0","fk_py0",OpenMaya.MFnUnitAttribute.kAngle)
	IKFKRotationBlendNode.fk_pz0 = uAttr.create("fk_pz0","fk_pz0",OpenMaya.MFnUnitAttribute.kAngle)
	IKFKRotationBlendNode.fk_p0 = nAttr.create('fk_p0', 'fk_p0',	IKFKRotationBlendNode.fk_px0, IKFKRotationBlendNode.fk_py0, IKFKRotationBlendNode.fk_pz0)
	nAttr.setKeyable(1)
	nAttr.setStorable(1)
	nAttr.setReadable(1)
	nAttr.setWritable(1)

	IKFKRotationBlendNode.fk_px1 = uAttr.create("fk_px1","fk_px1",OpenMaya.MFnUnitAttribute.kAngle)
	IKFKRotationBlendNode.fk_py1 = uAttr.create("fk_py1","fk_py1",OpenMaya.MFnUnitAttribute.kAngle)
	IKFKRotationBlendNode.fk_pz1 = uAttr.create("fk_pz1","fk_pz1",OpenMaya.MFnUnitAttribute.kAngle)
	IKFKRotationBlendNode.fk_p1 = nAttr.create('fk_p1', 'fk_p1',	IKFKRotationBlendNode.fk_px1, IKFKRotationBlendNode.fk_py1, IKFKRotationBlendNode.fk_pz1)
	nAttr.setKeyable(1)
	nAttr.setStorable(1)
	nAttr.setReadable(1)
	nAttr.setWritable(1)

	IKFKRotationBlendNode.fk_px2 = uAttr.create("fk_px2","fk_px2",OpenMaya.MFnUnitAttribute.kAngle)
	IKFKRotationBlendNode.fk_py2 = uAttr.create("fk_py2","fk_py2",OpenMaya.MFnUnitAttribute.kAngle)
	IKFKRotationBlendNode.fk_pz2 = uAttr.create("fk_pz2","fk_pz2",OpenMaya.MFnUnitAttribute.kAngle)
	IKFKRotationBlendNode.fk_p2 = nAttr.create('fk_p2', 'fk_p2',	IKFKRotationBlendNode.fk_px2, IKFKRotationBlendNode.fk_py2, IKFKRotationBlendNode.fk_pz2)
	nAttr.setKeyable(1)
	nAttr.setStorable(1)
	nAttr.setReadable(1)
	nAttr.setWritable(1)


	# Blend ----------------
	IKFKRotationBlendNode.blend = nAttr.create("blend", "bl", OpenMaya.MFnNumericData.kDouble, 0.0)
	nAttr.setStorable(1)
	nAttr.setKeyable(1)
	nAttr.setWritable(1)
	nAttr.setReadable(1)
	nAttr.setMin(0)
	nAttr.setMax(1)


	# Output ----------------
	IKFKRotationBlendNode.px0 = uAttr.create("px0","px0",OpenMaya.MFnUnitAttribute.kAngle)
	IKFKRotationBlendNode.py0 = uAttr.create("py0","py0",OpenMaya.MFnUnitAttribute.kAngle)
	IKFKRotationBlendNode.pz0 = uAttr.create("pz0","pz0",OpenMaya.MFnUnitAttribute.kAngle)
	IKFKRotationBlendNode.p0 = nAttr.create('p0', 'p0',	IKFKRotationBlendNode.px0, IKFKRotationBlendNode.py0, IKFKRotationBlendNode.pz0)
	nAttr.setChannelBox(1)
	nAttr.setStorable(0)
	nAttr.setHidden(0)
	nAttr.setReadable(1)
	nAttr.setWritable(0)

	IKFKRotationBlendNode.px1 = uAttr.create("px1","px1",OpenMaya.MFnUnitAttribute.kAngle)
	IKFKRotationBlendNode.py1 = uAttr.create("py1","py1",OpenMaya.MFnUnitAttribute.kAngle)
	IKFKRotationBlendNode.pz1 = uAttr.create("pz1","pz1",OpenMaya.MFnUnitAttribute.kAngle)
	IKFKRotationBlendNode.p1 = nAttr.create('p1', 'p1',	IKFKRotationBlendNode.px1, IKFKRotationBlendNode.py1, IKFKRotationBlendNode.pz1)
	nAttr.setChannelBox(1)
	nAttr.setStorable(0)
	nAttr.setHidden(0)
	nAttr.setReadable(1)
	nAttr.setWritable(0)

	IKFKRotationBlendNode.px2 = uAttr.create("px2","px2",OpenMaya.MFnUnitAttribute.kAngle)
	IKFKRotationBlendNode.py2 = uAttr.create("py2","py2",OpenMaya.MFnUnitAttribute.kAngle)
	IKFKRotationBlendNode.pz2 = uAttr.create("pz2","pz2",OpenMaya.MFnUnitAttribute.kAngle)
	IKFKRotationBlendNode.p2 = nAttr.create('p2', 'p2',	IKFKRotationBlendNode.px2, IKFKRotationBlendNode.py2, IKFKRotationBlendNode.pz2)
	nAttr.setChannelBox(1)
	nAttr.setStorable(0)
	nAttr.setHidden(0)
	nAttr.setReadable(1)
	nAttr.setWritable(0)

	# 2. Add Attributes
	IKFKRotationBlendNode.addAttribute(IKFKRotationBlendNode.ik_p0)
	IKFKRotationBlendNode.addAttribute(IKFKRotationBlendNode.ik_p1)
	IKFKRotationBlendNode.addAttribute(IKFKRotationBlendNode.ik_p2)
	IKFKRotationBlendNode.addAttribute(IKFKRotationBlendNode.fk_p0)
	IKFKRotationBlendNode.addAttribute(IKFKRotationBlendNode.fk_p1)
	IKFKRotationBlendNode.addAttribute(IKFKRotationBlendNode.fk_p2)
	IKFKRotationBlendNode.addAttribute(IKFKRotationBlendNode.blend)

	IKFKRotationBlendNode.addAttribute(IKFKRotationBlendNode.p0)
	IKFKRotationBlendNode.addAttribute(IKFKRotationBlendNode.p1)
	IKFKRotationBlendNode.addAttribute(IKFKRotationBlendNode.p2)


	# 3. Define Affects
	IKFKRotationBlendNode.attributeAffects(IKFKRotationBlendNode.ik_px0, IKFKRotationBlendNode.p0)
	IKFKRotationBlendNode.attributeAffects(IKFKRotationBlendNode.ik_py0, IKFKRotationBlendNode.p0)
	IKFKRotationBlendNode.attributeAffects(IKFKRotationBlendNode.ik_pz0, IKFKRotationBlendNode.p0)
	IKFKRotationBlendNode.attributeAffects(IKFKRotationBlendNode.ik_p0, IKFKRotationBlendNode.p0)

	IKFKRotationBlendNode.attributeAffects(IKFKRotationBlendNode.fk_px0, IKFKRotationBlendNode.p0)
	IKFKRotationBlendNode.attributeAffects(IKFKRotationBlendNode.fk_py0, IKFKRotationBlendNode.p0)
	IKFKRotationBlendNode.attributeAffects(IKFKRotationBlendNode.fk_pz0, IKFKRotationBlendNode.p0)	
	IKFKRotationBlendNode.attributeAffects(IKFKRotationBlendNode.fk_p0, IKFKRotationBlendNode.p0)
	IKFKRotationBlendNode.attributeAffects(IKFKRotationBlendNode.blend, IKFKRotationBlendNode.p0)	

	IKFKRotationBlendNode.attributeAffects(IKFKRotationBlendNode.ik_px1, IKFKRotationBlendNode.p1)
	IKFKRotationBlendNode.attributeAffects(IKFKRotationBlendNode.ik_py1, IKFKRotationBlendNode.p1)
	IKFKRotationBlendNode.attributeAffects(IKFKRotationBlendNode.ik_pz1, IKFKRotationBlendNode.p1)	
	IKFKRotationBlendNode.attributeAffects(IKFKRotationBlendNode.ik_p1, IKFKRotationBlendNode.p1)

	IKFKRotationBlendNode.attributeAffects(IKFKRotationBlendNode.fk_px1, IKFKRotationBlendNode.p1)
	IKFKRotationBlendNode.attributeAffects(IKFKRotationBlendNode.fk_py1, IKFKRotationBlendNode.p1)
	IKFKRotationBlendNode.attributeAffects(IKFKRotationBlendNode.fk_pz1, IKFKRotationBlendNode.p1)
	IKFKRotationBlendNode.attributeAffects(IKFKRotationBlendNode.fk_p1, IKFKRotationBlendNode.p1)
	IKFKRotationBlendNode.attributeAffects(IKFKRotationBlendNode.blend, IKFKRotationBlendNode.p1)	


	IKFKRotationBlendNode.attributeAffects(IKFKRotationBlendNode.ik_px2, IKFKRotationBlendNode.p2)
	IKFKRotationBlendNode.attributeAffects(IKFKRotationBlendNode.ik_py2, IKFKRotationBlendNode.p2)
	IKFKRotationBlendNode.attributeAffects(IKFKRotationBlendNode.ik_pz2, IKFKRotationBlendNode.p2)
	IKFKRotationBlendNode.attributeAffects(IKFKRotationBlendNode.ik_p2, IKFKRotationBlendNode.p2)

	IKFKRotationBlendNode.attributeAffects(IKFKRotationBlendNode.fk_px2, IKFKRotationBlendNode.p2)
	IKFKRotationBlendNode.attributeAffects(IKFKRotationBlendNode.fk_py2, IKFKRotationBlendNode.p2)
	IKFKRotationBlendNode.attributeAffects(IKFKRotationBlendNode.fk_pz2, IKFKRotationBlendNode.p2)
	IKFKRotationBlendNode.attributeAffects(IKFKRotationBlendNode.fk_p2, IKFKRotationBlendNode.p2)
	IKFKRotationBlendNode.attributeAffects(IKFKRotationBlendNode.blend, IKFKRotationBlendNode.p2)	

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


