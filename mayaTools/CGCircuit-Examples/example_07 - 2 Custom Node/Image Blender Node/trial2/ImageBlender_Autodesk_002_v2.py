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
	
	
	# 1. Define inputs and outputs 
	# Input1 ----------------
	ImageBlendNode.inputR1 = nAttr.create("inputR1", "inR1", OpenMaya.MFnNumericData.kInt, 0)
	nAttr.setStorable(1)
	
	ImageBlendNode.inputG1 = nAttr.create("inputG1", "in1G", OpenMaya.MFnNumericData.kInt, 0)
	nAttr.setStorable(1)
	
	ImageBlendNode.inputB1 = nAttr.create("inputB1", "in1B", OpenMaya.MFnNumericData.kInt, 0)
	nAttr.setStorable(1)
	
	comAttr1 = OpenMaya.MFnCompoundAttribute()
	ImageBlendNode.input1 = comAttr1.create("input1","in1")
	comAttr1.addChild(ImageBlendNode.inputR1)
	comAttr1.addChild(ImageBlendNode.inputG1)
	comAttr1.addChild(ImageBlendNode.inputB1)
	
	comAttr1.setStorable(1)
	comAttr1.setKeyable(1)
	comAttr1.setWritable(1)
	comAttr1.setReadable(1)	
	
	
	# Input2 ----------------	
	ImageBlendNode.inputR2 = nAttr.create("inputR2", "inR2", OpenMaya.MFnNumericData.kInt, 0)
	nAttr.setStorable(1)
	
	ImageBlendNode.inputG2 = nAttr.create("inputG2", "in2G", OpenMaya.MFnNumericData.kInt, 0)
	nAttr.setStorable(1)
	
	ImageBlendNode.inputB2 = nAttr.create("inputB2", "in2B", OpenMaya.MFnNumericData.kInt, 0)
	nAttr.setStorable(1)	
	
	comAttr2 = OpenMaya.MFnCompoundAttribute()
	ImageBlendNode.input2 = comAttr2.create("input2","in2")
	comAttr2.addChild(ImageBlendNode.inputR2)
	comAttr2.addChild(ImageBlendNode.inputG2)
	comAttr2.addChild(ImageBlendNode.inputB2)
	
	comAttr2.setStorable(1)
	comAttr2.setKeyable(1)
	comAttr2.setWritable(1)
	comAttr2.setReadable(1)		
	
	#nAttr.setKeyable(1)
	#nAttr.setWritable(1)
	#nAttr.setReadable(1)


	# Blend ----------------
	ImageBlendNode.blend = nAttr.create("blend", "bl", OpenMaya.MFnNumericData.kFloat, 0)
	nAttr.setStorable(1)
	nAttr.setKeyable(1)
	nAttr.setWritable(1)
	nAttr.setReadable(1)				

	
	# Output ----------------
	ImageBlendNode.outputR = nAttr.create("outputR", "outR", OpenMaya.MFnNumericData.kInt, 0)
	nAttr.setStorable(1)
	
	ImageBlendNode.outputG = nAttr.create("outputG", "outG", OpenMaya.MFnNumericData.kInt, 0)
	nAttr.setStorable(1)
	
	ImageBlendNode.outputB = nAttr.create("outputB", "outB", OpenMaya.MFnNumericData.kInt, 0)
	nAttr.setStorable(1)
	
	comAttr = OpenMaya.MFnCompoundAttribute()
	ImageBlendNode.output = comAttr.create("output","out")
	comAttr.addChild(ImageBlendNode.outputR)
	comAttr.addChild(ImageBlendNode.outputG)
	comAttr.addChild(ImageBlendNode.outputB)
	
	comAttr.setStorable(1)
	comAttr.setKeyable(1)
	comAttr.setWritable(1)
	comAttr.setReadable(1)	

	
	# 2. Add Attributes
	ImageBlendNode.addAttribute(ImageBlendNode.input1)
	ImageBlendNode.addAttribute(ImageBlendNode.input2)
	ImageBlendNode.addAttribute(ImageBlendNode.blend)
	ImageBlendNode.addAttribute(ImageBlendNode.output)
	
	
	# 3. Define Affects
	
	ImageBlendNode.attributeAffects(ImageBlendNode.inputR1, ImageBlendNode.outputR)
	ImageBlendNode.attributeAffects(ImageBlendNode.inputG1, ImageBlendNode.outputG)
	ImageBlendNode.attributeAffects(ImageBlendNode.inputB1, ImageBlendNode.outputB)
	ImageBlendNode.attributeAffects(ImageBlendNode.inputR2, ImageBlendNode.outputR)
	ImageBlendNode.attributeAffects(ImageBlendNode.inputG2, ImageBlendNode.outputG)
	ImageBlendNode.attributeAffects(ImageBlendNode.inputB2, ImageBlendNode.outputB)	
	ImageBlendNode.attributeAffects(ImageBlendNode.blend, ImageBlendNode.outputR)
	ImageBlendNode.attributeAffects(ImageBlendNode.blend, ImageBlendNode.outputG)
	ImageBlendNode.attributeAffects(ImageBlendNode.blend, ImageBlendNode.outputB)	
	
	
	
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
