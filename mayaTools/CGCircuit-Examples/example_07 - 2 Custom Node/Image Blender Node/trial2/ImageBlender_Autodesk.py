import maya.OpenMaya as OpenMaya
import maya.OpenMayaMPx as OpenMayaMPx


nodeName = "ImageBlender"
nodeId = OpenMaya.MTypeId(0x90001)

class ImageBlendNode(OpenMayaMPx.MPxNode):
	
	input1 = OpenMaya.MObject()
	input1 = OpenMaya.MObject()
	blend = OpenMaya.MObject()
	output = OpenMaya.MObject()
	# 1. Constructor
	def __init__(self):
		OpenMayaMPx.MPxNode.__init__(self)
		
	@staticmethod
	def nodeCreator(self):
		self.nodePrt = OpenMayaMPx.asMPxPtr( self )
		return nodePrt
	
	
	@staticmethod
	def nodeInitializer(self):
		nAttr = OpenMaya.MFnNumericAttribute()
		input1 = nAttr.create( "input1", "in1", OpenMaya.MFnNumericData.kFloat, 0.0 )
	 	nAttr.setStorable(1)
	 	nAttr.setKeyable(1)
		nAttr.setWritable(1)
		nAttr.setReadable(1)
		

		input2 = nAttr.create( "input2", "in2", OpenMaya.MFnNumericData.kFloat, 0.0 )
	 	nAttr.setStorable(1)
	 	nAttr.setKeyable(1)
		nAttr.setWritable(1)
		nAttr.setReadable(1)	


		blend = nAttr.create( "blend", "bl", OpenMaya.MFnNumericData.kFloat, 0.0 )
	 	nAttr.setStorable(1)
	 	nAttr.setKeyable(1)
		nAttr.setWritable(1)
		nAttr.setReadable(1)				

		output = nAttr.create( "output", "op", OpenMaya.MFnNumericData.kFloat, 0.0 )
	 	nAttr.setStorable(1)
	 	nAttr.setKeyable(1)
		nAttr.setWritable(1)
		nAttr.setReadable(1)	

		self.addAttribute(input1)
		self.addAttribute(input2)
		self.addAttribute(blend)
		self.addAttribute(output)
		self.nodePrt.addAttribute(input2)
		self.nodePrt.addAttribute(blend)
		self.nodePrt.addAttribute(output)
		
		#- Finally tell Maya how the information should flow through your node.
		#- This will also tell Maya how the dirty flag is propagated in your node
		#- and ultimatelly in the Maya DG. To do this, use the attributeAffects()
		#- method to link your node' attributes together.
	
		#- Set up a dependency between the input and the output. This will cause
		#- the output to be marked dirty when the input changes. The output will
		#- then be recomputed the next time the value of the output is requested.
		ImageBlendNode.attributeAffects(input1, output )


def initializePlugin(mobject):
	mplugin = OpenMayaMPx.MFnPlugin(mobject)
	try:
		mplugin.registerNode( nodeName, nodeId, ImageBlendNode.nodeCreator, ImageBlendNode.nodeInitializer )
	except:
		sys.stderr.write( "Failed to register node: %s" % kPluginNodeTypeName )
		raise

# Uninitialize the script plug-in
def uninitializePlugin(mobject):
	mplugin = OpenMayaMPx.MFnPlugin(mobject)
	try:
		mplugin.deregisterNode( ImageBlendNode )
	except:
		sys.stderr.write( "Failed to deregister node: %s" % kPluginNodeTypeName )
		raise
		
import maya.cmds as cmds
cmds.createNode("ImageBlender")