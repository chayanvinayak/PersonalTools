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
		if ( plug == ImageBlendNode.outputR or  plug == ImageBlendNode.outputG or plug == ImageBlendNode.outputB or plug == ImageBlendNode.output ):
			
			dataHandleR1 = dataBlock.inputValue(ImageBlendNode.inputR1)
			dataHandleG1 = dataBlock.inputValue(ImageBlendNode.inputG1)
			dataHandleB1 = dataBlock.inputValue(ImageBlendNode.inputB1)
			
			dataHandleR2 = dataBlock.inputValue(ImageBlendNode.inputR2)
			dataHandleG2 = dataBlock.inputValue(ImageBlendNode.inputG2)
			dataHandleB2 = dataBlock.inputValue(ImageBlendNode.inputB2)

			dataHandle3 = dataBlock.inputValue(ImageBlendNode.blend)
			
			dataHandleR = dataBlock.outputValue(ImageBlendNode.outputR)
			dataHandleG = dataBlock.outputValue(ImageBlendNode.outputG)
			dataHandleB = dataBlock.outputValue(ImageBlendNode.outputB)			
				
			inputR1 = dataHandleR1.asDouble()
			inputG1 = dataHandleG1.asDouble()
			inputB1 = dataHandleB1.asDouble()

			inputR2 = dataHandleR2.asDouble()
			inputG2 = dataHandleG2.asDouble()
			inputB2 = dataHandleB2.asDouble()

			blendFloat  = dataHandle3.asDouble()
		
			outputR = inputR1 + blendFloat * (inputR2 - inputR1)
			outputG = inputG1 + blendFloat * (inputG2 - inputG1)
			outputB = inputB1 + blendFloat * (inputB2 - inputB1)
			
			dataHandleR.setDouble(outputR)
			dataHandleG.setDouble(outputG)
			dataHandleB.setDouble(outputB)			
			
			
			#- Tell Maya the plug is now clean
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
	ImageBlendNode.inputR1 = nAttr.create("inputR1", "inR1", OpenMaya.MFnNumericData.kDouble, 0)
	nAttr.setStorable(1)
	
	ImageBlendNode.inputG1 = nAttr.create("inputG1", "in1G", OpenMaya.MFnNumericData.kDouble, 0)
	nAttr.setStorable(1)
	
	ImageBlendNode.inputB1 = nAttr.create("inputB1", "in1B", OpenMaya.MFnNumericData.kDouble, 0)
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
	ImageBlendNode.inputR2 = nAttr.create("inputR2", "inR2", OpenMaya.MFnNumericData.kDouble, 0)
	nAttr.setStorable(1)
	
	ImageBlendNode.inputG2 = nAttr.create("inputG2", "in2G", OpenMaya.MFnNumericData.kDouble, 0)
	nAttr.setStorable(1)
	
	ImageBlendNode.inputB2 = nAttr.create("inputB2", "in2B", OpenMaya.MFnNumericData.kDouble, 0)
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
	ImageBlendNode.blend = nAttr.create("blend", "bl", OpenMaya.MFnNumericData.kDouble, 0)
	nAttr.setStorable(1)
	nAttr.setKeyable(1)
	nAttr.setWritable(1)
	nAttr.setReadable(1)				

	
	# Output ----------------
	ImageBlendNode.outputR = nAttr.create("outputR", "outR", OpenMaya.MFnNumericData.kDouble, 0)
	nAttr.setStorable(1)
	
	ImageBlendNode.outputG = nAttr.create("outputG", "outG", OpenMaya.MFnNumericData.kDouble, 0)
	nAttr.setStorable(1)
	
	ImageBlendNode.outputB = nAttr.create("outputB", "outB", OpenMaya.MFnNumericData.kDouble, 0)
	nAttr.setStorable(1)
	
	comAttr = OpenMaya.MFnCompoundAttribute()
	ImageBlendNode.output = comAttr.create("output","out")
	comAttr.addChild(ImageBlendNode.outputR)
	comAttr.addChild(ImageBlendNode.outputG)
	comAttr.addChild(ImageBlendNode.outputB)
	
	comAttr.setStorable(1)
	#comAttr.setWritable(1)


	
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
