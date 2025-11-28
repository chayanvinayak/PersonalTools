import sys
import maya.OpenMaya as OpenMaya
import maya.OpenMayaMPx as OpenMayaMPx

# Your Node ID Block is: 0x00136580 - 0x001365bf
nodeName = "RotationLerpNode"
typeId = 0x00136581
nodeId = OpenMaya.MTypeId(typeId)

class RotationLerpNode(OpenMayaMPx.MPxNode):
	rot0 = OpenMaya.MObject()
	rx0 = OpenMaya.MObject()
	ry0 = OpenMaya.MObject()
	rz0 = OpenMaya.MObject()

	rot1 = OpenMaya.MObject()
	rx1 = OpenMaya.MObject()
	ry1 = OpenMaya.MObject()
	rz1 = OpenMaya.MObject()

	operation = OpenMaya.MObject()
	blend = OpenMaya.MObject()

	outRotate = OpenMaya.MObject()
	rx = OpenMaya.MObject()
	ry = OpenMaya.MObject()
	rz = OpenMaya.MObject()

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
		if (plug == RotationLerpNode.outRotate):
			dataHandle_r0 = dataBlock.inputValue(RotationLerpNode.rot0)
			dataHandle_r1 = dataBlock.inputValue(RotationLerpNode.rot1)
			dataHandle_op = dataBlock.inputValue(RotationLerpNode.operation)
			dataHandle_blend = dataBlock.inputValue(RotationLerpNode.blend)
			
			r0 = dataHandle_r0.asDouble3()
			r1 = dataHandle_r1.asDouble3()
			op  = dataHandle_op.asShort()
			t = dataHandle_blend.asFloat()

			output = [0,0,0]
			if op == 0:
				output = self.lerpDouble3(r0, r1, t)
				print (output.x, output.y, output.z)
			elif op == 1:
				output[0] = r0[0] - r1[0]
				output[1] = r0[1] - r1[1]
				output[2] = r0[2] - r1[2]
			elif op == 2:
				output[0] = r0[0] * r1[0]
				output[1] = r0[1] * r1[1]
				output[2] = r0[2] * r1[2]
			elif op == 3:
				d= [r1[0], r1[1], r1[2]]
				if d[0] == 0:
					d[0] = 1
				if d[1] == 0:
					d[1] = 1
				if d[2] == 0:
					d[2] = 1							
				output[0] = r0[0] / d[0]
				output[1] = r0[1] / d[1]
				output[2] = r0[2] / d[2]
			elif op == 4:
				output[0] = r0[0] + r1[0]
				output[1] = r0[1] + r1[1]
				output[2] = r0[2] + r1[2]

			dataHandleOut = dataBlock.outputValue(RotationLerpNode.outRotate)
			dataHandleOut.set3Double(output[0], output[1], output[2])

			#- Tell Maya the plug is now clean
			dataBlock.setClean(plug)

		else:
			return OpenMaya.kUnknownParameter

def nodeCreator():
	nodePrt = OpenMayaMPx.asMPxPtr(RotationLerpNode())
	return nodePrt

def nodeInitializer():
	nAttr = OpenMaya.MFnNumericAttribute()
	enumAttribute = OpenMaya.MFnEnumAttribute()
	uAttr = OpenMaya.MFnUnitAttribute()


 	# 1. Define inputs and outputs
	# Rotation0 ----------------
	RotationLerpNode.rx0 = uAttr.create("rotate0X","0rx",OpenMaya.MFnUnitAttribute.kAngle)
	RotationLerpNode.ry0 = uAttr.create("rotate0Y","0ry",OpenMaya.MFnUnitAttribute.kAngle)
	RotationLerpNode.rz0 = uAttr.create("rotate0Z","0rz",OpenMaya.MFnUnitAttribute.kAngle)
	RotationLerpNode.rot0 = nAttr.create('inRotate0', 'inRot0',	RotationLerpNode.rx0, RotationLerpNode.ry0, RotationLerpNode.rz0)
	nAttr.setChannelBox(1)
	nAttr.setKeyable(1)
	nAttr.setStorable(1)
	nAttr.setReadable(1)
	nAttr.setWritable(1)

	RotationLerpNode.rx1 = uAttr.create("rotate1X","1rx",OpenMaya.MFnUnitAttribute.kAngle)
	RotationLerpNode.ry1 = uAttr.create("rotate1Y","1ry",OpenMaya.MFnUnitAttribute.kAngle)
	RotationLerpNode.rz1 = uAttr.create("rotate1Z","1rz",OpenMaya.MFnUnitAttribute.kAngle)
	RotationLerpNode.rot1 = nAttr.create('inRotate1', 'inRot1',RotationLerpNode.rx1, RotationLerpNode.ry1, RotationLerpNode.rz1)
	nAttr.setChannelBox(1)
	nAttr.setKeyable(1)
	nAttr.setStorable(1)
	nAttr.setReadable(1)
	nAttr.setWritable(1)

	# Operation ----------------
	RotationLerpNode.operation = enumAttribute.create("Operation", "op")
	enumAttribute.addField( 'Lerp', 0 )
	enumAttribute.addField( 'Sub', 1 )
	enumAttribute.addField( 'Mul', 2 )
	enumAttribute.addField( 'Divide', 3 )
	enumAttribute.addField( 'Add', 4 )
	enumAttribute.setDefault('Lerp')
	enumAttribute.setStorable(1)
	enumAttribute.setKeyable(0)
	enumAttribute.setWritable(1)
	enumAttribute.setReadable(1)
	enumAttribute.setChannelBox(1)


	RotationLerpNode.blend = nAttr.create( "Blend", "bl", OpenMaya.MFnNumericData.kFloat, 0.0)
	nAttr.setDefault(0.0)
	nAttr.setKeyable(1)
	nAttr.setStorable(1)
	nAttr.setReadable(1)
	nAttr.setWritable(1)
	nAttr.setMin(0)
	nAttr.setMax(1)

	# Output ----------------
	RotationLerpNode.rx = uAttr.create("outRotateX","orx",OpenMaya.MFnUnitAttribute.kAngle)
	RotationLerpNode.ry = uAttr.create("outRotateY","ory",OpenMaya.MFnUnitAttribute.kAngle)
	RotationLerpNode.rz = uAttr.create("outRotateZ","orz",OpenMaya.MFnUnitAttribute.kAngle)
	RotationLerpNode.outRotate = nAttr.create('outRotate', 'outRot',RotationLerpNode.rx, RotationLerpNode.ry, RotationLerpNode.rz)
	nAttr.setStorable(0)
	nAttr.setHidden(0)
	nAttr.setReadable(1)
	nAttr.setWritable(0)

	# 2. Add Attributes
	RotationLerpNode.addAttribute(RotationLerpNode.rot0)
	RotationLerpNode.addAttribute(RotationLerpNode.rot1)
	RotationLerpNode.addAttribute(RotationLerpNode.operation)
	RotationLerpNode.addAttribute(RotationLerpNode.outRotate)
	RotationLerpNode.addAttribute(RotationLerpNode.blend)


	# 3. Define Affects
	RotationLerpNode.attributeAffects(RotationLerpNode.rot0, RotationLerpNode.outRotate)
	RotationLerpNode.attributeAffects(RotationLerpNode.rot1, RotationLerpNode.outRotate)
	RotationLerpNode.attributeAffects(RotationLerpNode.operation, RotationLerpNode.outRotate)
	RotationLerpNode.attributeAffects(RotationLerpNode.blend, RotationLerpNode.outRotate)


def initializePlugin(mobject):
	mplugin = OpenMayaMPx.MFnPlugin(mobject)
	try:
		mplugin.registerNode(nodeName, nodeId, nodeCreator, nodeInitializer)
	except:
		sys.stderr.write("Failed to register node:" + nodeName + " of type: " + str(typeId))
		raise

# Uninitialize the script plug-in
def uninitializePlugin(mobject):
	mplugin = OpenMayaMPx.MFnPlugin(mobject)
	try:
		mplugin.deregisterNode(nodeId)
	except:
		sys.stderr.write("Failed to deregister node:" + nodeName + " of type: " + str(typeId))
		raise


