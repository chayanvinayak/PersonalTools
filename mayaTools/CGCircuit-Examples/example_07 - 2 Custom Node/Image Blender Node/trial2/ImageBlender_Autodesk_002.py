import sys
import maya.OpenMaya as OpenMaya
import maya.OpenMayaMPx as OpenMayaMPx


nodeName = "ImageBlender"
nodeId = OpenMaya.MTypeId(0x90001)

class ImageBlendNode(OpenMayaMPx.MPxNode):
	
	input1 = OpenMaya.MObject()
	input2 = OpenMaya.MObject()
	blend = OpenMaya.MObject()
	output = OpenMaya.MObject()
	# 1. Constructor
	def __init__(self):
		OpenMayaMPx.MPxNode.__init__(self)
        
	def compute(self, plug, dataBlock):
		if (plug == ImageBlendNode.output):		
			dataHandle1 = dataBlock.inputValue(ImageBlendNode.input1)
			dataHandle2 = dataBlock.inputValue(ImageBlendNode.input2)
			dataHandle3 = dataBlock.inputValue(ImageBlendNode.blend)
			input1Int = dataHandle1.asInt()
			input2Int = dataHandle2.asInt()
			blendInt  = dataHandle3.asFloat()
			
			#r0 = input1Int[0] + blendInt * (input2Int[0] - input1Int[0])
			#r1 = input1Int[1] + blendInt * (input2Int[1] - input1Int[1])
			#r2 = input1Int[2] + blendInt * (input2Int[2] - input1Int[2])
			
			result = input1Int + blendInt * (input2Int - input1Int)
			#result = input1Float + blendFloat * (input2Float - input1Float)
			#result = (r0,r1,r2)
			#result = math.sin( inputFloat ) * 10.0
			outputHandle = dataBlock.outputValue(ImageBlendNode.output)
			outputHandle.setFloat(result)
			dataBlock.setClean(plug)
		else:
			return OpenMaya.kUnknownParameter
		
def nodeCreator():
	nodePrt = OpenMayaMPx.asMPxPtr(ImageBlendNode())
	return nodePrt
	
	
def nodeInitializer():
	nAttr = OpenMaya.MFnNumericAttribute()
	ImageBlendNode.input1 = nAttr.create("input1", "in1", OpenMaya.MFnNumericData.kInt, 0)
	nAttr.setStorable(1)
	nAttr.setKeyable(1)
	nAttr.setWritable(1)
	nAttr.setReadable(1)
	

	ImageBlendNode.input2 = nAttr.create("input2", "in2", OpenMaya.MFnNumericData.kInt, 0)
	nAttr.setStorable(1)
	nAttr.setKeyable(1)
	nAttr.setWritable(1)
	nAttr.setReadable(1)	


	ImageBlendNode.blend = nAttr.create("blend", "bl", OpenMaya.MFnNumericData.kFloat, 0)
	nAttr.setStorable(1)
	nAttr.setKeyable(1)
	nAttr.setWritable(1)
	nAttr.setReadable(1)				

	ImageBlendNode.output = nAttr.create("outColor", "oc", OpenMaya.MFnNumericData.kInt, 0)


	ImageBlendNode.addAttribute(ImageBlendNode.input1)
	ImageBlendNode.addAttribute(ImageBlendNode.input2)
	ImageBlendNode.addAttribute(ImageBlendNode.blend)
	ImageBlendNode.addAttribute(ImageBlendNode.output)
	ImageBlendNode.attributeAffects(ImageBlendNode.input1, ImageBlendNode.output)
	ImageBlendNode.attributeAffects(ImageBlendNode.input2, ImageBlendNode.output)
	ImageBlendNode.attributeAffects(ImageBlendNode.blend, ImageBlendNode.output)

def initializePlugin(mobject):
	mplugin = OpenMayaMPx.MFnPlugin(mobject)
	try:
		mplugin.registerNode(nodeName, nodeId, nodeCreator, nodeInitializer)
	except:
		sys.stderr.write("Failed to register node: %s" % kPluginNodeTypeName)
		raise

# Uninitialize the script plug-in
def uninitializePlugin(mobject):
	mplugin = OpenMayaMPx.MFnPlugin(mobject)
	try:
		mplugin.deregisterNode(nodeId)
	except:
		sys.stderr.write("Failed to deregister node: %s" % kPluginNodeTypeName)
		raise
		
import maya.cmds as cmds
cmds.createNode("ImageBlender")
