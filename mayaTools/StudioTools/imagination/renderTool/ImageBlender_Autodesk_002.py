import sys
import maya.OpenMaya as OpenMaya
import maya.OpenMayaMPx as OpenMayaMPx
import maya.standalone
maya.standalone.initialize()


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
			input1Float = dataHandle1.asFloat()
			input2Float = dataHandle2.asFloat()
			blendFloat = dataHandle3.asFloat()
			
			result = input1Float + blendFloat * (input2Float - input1Float)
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
	ImageBlendNode.input1 = nAttr.create("input1", "in1", OpenMaya.MFnNumericData.kFloat, 0.0)
	nAttr.setStorable(1)
	nAttr.setKeyable(1)
	nAttr.setWritable(1)
	nAttr.setReadable(1)
	

	ImageBlendNode.input2 = nAttr.create("input2", "in2", OpenMaya.MFnNumericData.kFloat, 0.0)
	nAttr.setStorable(1)
	nAttr.setKeyable(1)
	nAttr.setWritable(1)
	nAttr.setReadable(1)	


	ImageBlendNode.blend = nAttr.create("blend", "bl", OpenMaya.MFnNumericData.kFloat, 0.0)
	nAttr.setStorable(1)
	nAttr.setKeyable(1)
	nAttr.setWritable(1)
	nAttr.setReadable(1)				

	ImageBlendNode.output = nAttr.create("output", "op", OpenMaya.MFnNumericData.kFloat, 0.0)
	nAttr.setStorable(1)
	nAttr.setKeyable(1)
	nAttr.setWritable(1)
	nAttr.setReadable(1)	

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
