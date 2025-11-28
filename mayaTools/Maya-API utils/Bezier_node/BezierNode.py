import sys
import maya.OpenMaya as OpenMaya
import maya.OpenMayaMPx as OpenMayaMPx

# https://www.gamasutra.com/blogs/VivekTank/20180806/323709/How_to_work_with_Bezier_Curve_in_Games_with_Unity.php

nodeName = "BezierCubicNode"
nodeId = OpenMaya.MTypeId(0xEFE01)

class BezierCubicNode(OpenMayaMPx.MPxNode):

	point0 = OpenMaya.MObject()
	point1 = OpenMaya.MObject()
	point2 = OpenMaya.MObject()
	point3 = OpenMaya.MObject()
	blend = OpenMaya.MObject()
	numOutPoints = OpenMaya.MObject()

	# outPoint is a point on bezier curve based 
	# on blend value
	outPoint = OpenMaya.MObject()

	# outPoints is an array of values on curve
	# based on a fixed offset value of blend
	# eg: if you need 10 points on curve
    #     then add 10 output points and each
    #     point will be offset by 0.1
	outPoints = OpenMaya.MObject()
	outOffsets = OpenMaya.MObject()
	

	# 1. Constructor
	def __init__(self):
		OpenMayaMPx.MPxNode.__init__(self)

	def bezier(self,p0,p1,p2,p3,t):
		#B(t) = (1-t)3P0 + 3(1-t)2tP1 + 3(1-t)t2P2 + t3P3
		u = 1 - t;
		tt = t * t;
		uu = u * u;
		uuu = uu * u;
		ttt = tt * t;

		x = uuu * p0.x
		x += 3 * uu * t * p1.x
		x += 3 * u * tt * p2.x
		x += ttt * p3.x

		y = uuu * p0.y
		y += 3 * uu * t * p1.y
		y += 3 * u * tt * p2.y
		y += ttt * p3.y

		z = uuu * p0.z
		z += 3 * uu * t * p1.z
		z += 3 * u * tt * p2.z
		z += ttt * p3.z

		output = OpenMaya.MFloatVector(x, y, z )
		return output

	def compute(self, plug, dataBlock):
		if ( plug == BezierCubicNode.outPoint or plug == BezierCubicNode.outPoints):

			dataHandle0 = dataBlock.inputValue(BezierCubicNode.point0)
			dataHandle1 = dataBlock.inputValue(BezierCubicNode.point1)
			dataHandle2 = dataBlock.inputValue(BezierCubicNode.point2)
			dataHandle3 = dataBlock.inputValue(BezierCubicNode.point3)			
			dataHandle4 = dataBlock.inputValue(BezierCubicNode.blend)
			dataHandle5 = dataBlock.inputValue(BezierCubicNode.numOutPoints)

			
			P0 = dataHandle0.asFloatVector()
			P1 = dataHandle1.asFloatVector()
			P2 = dataHandle2.asFloatVector()
			P3 = dataHandle3.asFloatVector()
			t  = dataHandle4.asDouble()
			numberOfOutPoints = dataHandle5.asInt()
			
			output = self.bezier(P0,P1,P2,P3,t)

			dataHandleOut = dataBlock.outputValue(BezierCubicNode.outPoint)
			dataHandleOut.setMFloatVector(output)

			arrayDataHandle_outPoints = OpenMaya.MArrayDataHandle(dataBlock.outputArrayValue(BezierCubicNode.outPoints))
			arrayDataBuilder_outPoints = OpenMaya.MArrayDataBuilder(BezierCubicNode.outPoints, 0)
			arrayDataHandle_outOffsets = OpenMaya.MArrayDataHandle(dataBlock.outputArrayValue(BezierCubicNode.outOffsets))
			arrayDataBuilder_outOffsets = OpenMaya.MArrayDataBuilder(BezierCubicNode.outOffsets, 0)

			connectedOutCounts = arrayDataHandle_outPoints.elementCount()
			for i in range(connectedOutCounts):
				if numberOfOutPoints<=0:
					numberOfOutPoints = 1.0
				elif numberOfOutPoints > connectedOutCounts:
					numberOfOutPoints = connectedOutCounts
				blend = i / (numberOfOutPoints * 1.0)
				outValue = self.bezier(P0,P1,P2,P3, blend)
				arrayDataHandle_outPoint = OpenMaya.MDataHandle(arrayDataBuilder_outPoints.addElement(i))
				arrayDataHandle_outPoint.setMFloatVector(outValue)				
				arrayDataHandle_outOffset = OpenMaya.MDataHandle(arrayDataBuilder_outOffsets.addElement(i))
				arrayDataHandle_outOffset.setFloat(blend)

			arrayDataHandle_outPoints.set(arrayDataBuilder_outPoints)
			arrayDataHandle_outPoints.setAllClean()
			arrayDataHandle_outOffsets.set(arrayDataBuilder_outOffsets)
			arrayDataHandle_outOffsets.setAllClean()
			#- Tell Maya the plug is now clean
			dataBlock.setClean(plug)

		else:
			return OpenMaya.kUnknownParameter

def nodeCreator():
	nodePrt = OpenMayaMPx.asMPxPtr(BezierCubicNode())
	return nodePrt

def nodeInitializer():
	nAttr = OpenMaya.MFnNumericAttribute()


	# 1. Define inputs and outputs
	# Input1 ----------------
	BezierCubicNode.point0 = nAttr.createPoint( "Point0", "p0" )
	nAttr.setDefault(0.0, 0.0, 0.0)
	nAttr.setKeyable(1)
	nAttr.setStorable(1)
	nAttr.setReadable(1)
	nAttr.setWritable(1)

	BezierCubicNode.point1 = nAttr.createPoint( "Point1", "p1" )
	nAttr.setDefault(0.0, 0.0, 0.0)
	nAttr.setKeyable(1)
	nAttr.setStorable(1)
	nAttr.setReadable(1)
	nAttr.setWritable(1)

	BezierCubicNode.point2 = nAttr.createPoint( "Point2", "p2" )
	nAttr.setDefault(0.0, 0.0, 0.0)
	nAttr.setKeyable(1)
	nAttr.setStorable(1)
	nAttr.setReadable(1)
	nAttr.setWritable(1)

	BezierCubicNode.point3 = nAttr.createPoint( "Point3", "p3" )
	nAttr.setDefault(0.0, 0.0, 0.0)
	nAttr.setKeyable(1)
	nAttr.setStorable(1)
	nAttr.setReadable(1)
	nAttr.setWritable(1)


	# Blend ----------------
	BezierCubicNode.blend = nAttr.create("blend", "bl", OpenMaya.MFnNumericData.kDouble, 0.0)
	nAttr.setStorable(1)
	nAttr.setKeyable(1)
	nAttr.setWritable(1)
	nAttr.setReadable(1)
	nAttr.setMin(0)
	nAttr.setMax(1)

	BezierCubicNode.numOutPoints = nAttr.create("numberOfPoints", "nop", OpenMaya.MFnNumericData.kInt, 0)
	nAttr.setStorable(1)
	nAttr.setKeyable(1)
	nAttr.setWritable(1)
	nAttr.setReadable(1)


	# Output ----------------

	BezierCubicNode.outPoint  = nAttr.createPoint( "outPoint", "op" )
	nAttr.setStorable(0)
	nAttr.setHidden(0)
	nAttr.setReadable(1)
	nAttr.setWritable(0)

	BezierCubicNode.outPoints  = nAttr.createPoint( "outPoints", "ops" )
	nAttr.setArray(1)
	nAttr.setUsesArrayDataBuilder(1)
	nAttr.setDisconnectBehavior(OpenMaya.MFnAttribute.kDelete)
	nAttr.setStorable(0)
	nAttr.setHidden(0)
	nAttr.setReadable(1)
	nAttr.setWritable(0)

	# BezierCubicNode.outOffsets  = nAttr.create( "outOffsets", "ofs", OpenMaya.MFnNumericData.kFloat)
	# kDouble give incorrect value, always set kFloat
	BezierCubicNode.outOffsets  = nAttr.create( "outOffsets", "ofs", OpenMaya.MFnNumericData.kFloat)
	nAttr.setArray(1)
	nAttr.setUsesArrayDataBuilder(1)
	nAttr.setDisconnectBehavior(OpenMaya.MFnAttribute.kDelete)
	nAttr.setStorable(0)
	nAttr.setHidden(0)
	nAttr.setReadable(1)
	nAttr.setWritable(0)

	# 2. Add Attributes
	BezierCubicNode.addAttribute(BezierCubicNode.point0)
	BezierCubicNode.addAttribute(BezierCubicNode.point1)
	BezierCubicNode.addAttribute(BezierCubicNode.point2)
	BezierCubicNode.addAttribute(BezierCubicNode.point3)
	BezierCubicNode.addAttribute(BezierCubicNode.blend)
	BezierCubicNode.addAttribute(BezierCubicNode.numOutPoints)
	BezierCubicNode.addAttribute(BezierCubicNode.outPoint)
	BezierCubicNode.addAttribute(BezierCubicNode.outPoints)
	BezierCubicNode.addAttribute(BezierCubicNode.outOffsets)

	# 3. Define Affects
	BezierCubicNode.attributeAffects(BezierCubicNode.point0, BezierCubicNode.outPoint)
	BezierCubicNode.attributeAffects(BezierCubicNode.point1, BezierCubicNode.outPoint)
	BezierCubicNode.attributeAffects(BezierCubicNode.point2, BezierCubicNode.outPoint)
	BezierCubicNode.attributeAffects(BezierCubicNode.point3, BezierCubicNode.outPoint)	
	BezierCubicNode.attributeAffects(BezierCubicNode.blend, BezierCubicNode.outPoint)

	BezierCubicNode.attributeAffects(BezierCubicNode.point0, BezierCubicNode.outPoints)
	BezierCubicNode.attributeAffects(BezierCubicNode.point1, BezierCubicNode.outPoints)
	BezierCubicNode.attributeAffects(BezierCubicNode.point2, BezierCubicNode.outPoints)
	BezierCubicNode.attributeAffects(BezierCubicNode.point3, BezierCubicNode.outPoints)	
	BezierCubicNode.attributeAffects(BezierCubicNode.numOutPoints, BezierCubicNode.outPoints)	

	BezierCubicNode.attributeAffects(BezierCubicNode.point0, BezierCubicNode.outOffsets)
	BezierCubicNode.attributeAffects(BezierCubicNode.point1, BezierCubicNode.outOffsets)
	BezierCubicNode.attributeAffects(BezierCubicNode.point2, BezierCubicNode.outOffsets)
	BezierCubicNode.attributeAffects(BezierCubicNode.point3, BezierCubicNode.outOffsets)	
	BezierCubicNode.attributeAffects(BezierCubicNode.numOutPoints, BezierCubicNode.outOffsets)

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


