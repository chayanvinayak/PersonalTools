import sys
import maya.OpenMaya as OpenMaya
import maya.OpenMayaMPx as OpenMayaMPx

nodeName = "VectorMathNode"
nodeId = OpenMaya.MTypeId(0xEFE06)

class VectorMathNode(OpenMayaMPx.MPxNode):

	point0 = OpenMaya.MObject()
	point1 = OpenMaya.MObject()
	operation = OpenMaya.MObject()
	blend = OpenMaya.MObject()
	outPoint = OpenMaya.MObject()

	# 1. Constructor
	def __init__(self):
		OpenMayaMPx.MPxNode.__init__(self)

	def lerp(self, v0, v1, t):
		x =  0
		y =  0
		z =  0
		if t <= 0:
			x =  v0.x
			y =  v0.y
			z =  v0.z
		elif t <= 1:
			x =  v1.x
			y =  v1.y
			z =  v1.z
		else:    			
			x =  (1 - t) * v0.x + t * v1.x
			y =  (1 - t) * v0.y + t * v1.y
			z =  (1 - t) * v0.z + t * v1.z
  		return OpenMaya.MFloatVector(x,y,z)

	def compute(self, plug, dataBlock):
		if (plug == VectorMathNode.outPoint):

			dataHandle_p0 = dataBlock.inputValue(VectorMathNode.point0)
			dataHandle_p1 = dataBlock.inputValue(VectorMathNode.point1)
			dataHandle_op = dataBlock.inputValue(VectorMathNode.operation)
			dataHandle_blend = dataBlock.inputValue(VectorMathNode.blend)
			
			
			p0 = dataHandle_p0.asFloatVector()
			p1 = dataHandle_p1.asFloatVector()
			op  = dataHandle_op.asShort()
			t = dataHandle_blend.asFloat()

			output = OpenMaya.MFloatVector(0,0,0)
			if op == 0:
				output = p0 + p1
			elif op == 1:
				output = p0 - p1
			elif op == 2:
				# p0 * p1 gives dot product 
				# which is scaler value
				output.x = p0.x * p1.x
				output.y = p0.y * p1.y
				output.z = p0.z * p1.z
			elif op == 3:
				output = p0 / p1
			elif op == 4:
	   			output = self.lerp(p0, p1, t)

			dataHandleOut = dataBlock.outputValue(VectorMathNode.outPoint)
			dataHandleOut.setMFloatVector(output)

			#- Tell Maya the plug is now clean
			dataBlock.setClean(plug)

		else:
			return OpenMaya.kUnknownParameter

def nodeCreator():
	nodePrt = OpenMayaMPx.asMPxPtr(VectorMathNode())
	return nodePrt

def nodeInitializer():
	nAttr = OpenMaya.MFnNumericAttribute()
	enumAttribute = OpenMaya.MFnEnumAttribute()


	# 1. Define inputs and outputs
	# Input1 ----------------
	VectorMathNode.point0 = nAttr.createPoint( "Point0", "p0" )
	nAttr.setDefault(0.0, 0.0, 0.0)
	nAttr.setKeyable(1)
	nAttr.setStorable(1)
	nAttr.setReadable(1)
	nAttr.setWritable(1)

	VectorMathNode.point1 = nAttr.createPoint( "Point1", "p1" )
	nAttr.setDefault(0.0, 0.0, 0.0)
	nAttr.setKeyable(1)
	nAttr.setStorable(1)
	nAttr.setReadable(1)
	nAttr.setWritable(1)

	# Operation ----------------
	VectorMathNode.operation = enumAttribute.create("Operation", "op")
	enumAttribute.addField( 'Add', 0 )
	enumAttribute.addField( 'Sub', 1 )
	enumAttribute.addField( 'Mul', 2 )
	enumAttribute.addField( 'Divide', 3 )
	enumAttribute.addField( 'Lerp', 4 )
	enumAttribute.setDefault('Add')
	enumAttribute.setStorable(1)
	enumAttribute.setKeyable(0)
	enumAttribute.setWritable(1)
	enumAttribute.setReadable(1)
	enumAttribute.setChannelBox(1)


	VectorMathNode.blend = nAttr.create( "Blend", "bl", OpenMaya.MFnNumericData.kFloat, 0.0)
	nAttr.setDefault(0.0)
	nAttr.setKeyable(1)
	nAttr.setStorable(1)
	nAttr.setReadable(1)
	nAttr.setWritable(1)
	nAttr.setMin(0)
	nAttr.setMax(1)

	# Output ----------------
	VectorMathNode.outPoint  = nAttr.createPoint( "result", "rs" )
	nAttr.setStorable(0)
	nAttr.setHidden(0)
	nAttr.setReadable(1)
	nAttr.setWritable(0)
	nAttr.setChannelBox(1)


	# 2. Add Attributes
	VectorMathNode.addAttribute(VectorMathNode.point0)
	VectorMathNode.addAttribute(VectorMathNode.point1)
	VectorMathNode.addAttribute(VectorMathNode.operation)
	VectorMathNode.addAttribute(VectorMathNode.outPoint)
	VectorMathNode.addAttribute(VectorMathNode.blend)


	# 3. Define Affects
	VectorMathNode.attributeAffects(VectorMathNode.point0, VectorMathNode.outPoint)
	VectorMathNode.attributeAffects(VectorMathNode.point1, VectorMathNode.outPoint)
	VectorMathNode.attributeAffects(VectorMathNode.operation, VectorMathNode.outPoint)
	VectorMathNode.attributeAffects(VectorMathNode.blend, VectorMathNode.outPoint)


def initializePlugin(mobject):
	mplugin = OpenMayaMPx.MFnPlugin(mobject)
	try:
		mplugin.registerNode(nodeName, nodeId, nodeCreator, nodeInitializer)
	except:
		sys.stderr.write("Failed to register node:" + nodeName + " of type: " + nodeId)
		raise

# Uninitialize the script plug-in
def uninitializePlugin(mobject):
	mplugin = OpenMayaMPx.MFnPlugin(mobject)
	try:
		mplugin.deregisterNode(nodeId)
	except:
		sys.stderr.write("Failed to deregister node:" + nodeName + " of type: " + nodeId)
		raise


