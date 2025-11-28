import sys
import maya.OpenMaya as OpenMaya
import maya.OpenMayaMPx as OpenMayaMPx


nodeName = "ImageBlender"
nodeId = OpenMaya.MTypeId(0xEFE01)

class ImageBlendNode(OpenMayaMPx.MPxNode):

	aColor1 = OpenMaya.MObject()
	aColor2 = OpenMaya.MObject()
	blend = OpenMaya.MObject()
	aOutColor = OpenMaya.MObject()
	# 1. Constructor
	def __init__(self):
		OpenMayaMPx.MPxNode.__init__(self)

	def compute(self, plug, dataBlock):
		if ( plug == ImageBlendNode.aOutColor):

			dataHandle1 = dataBlock.inputValue(ImageBlendNode.aColor1)
			dataHandle2 = dataBlock.inputValue(ImageBlendNode.aColor2)
			dataHandle3 = dataBlock.inputValue(ImageBlendNode.blend)

			input1 = dataHandle1.asFloatVector()
			input2 = dataHandle2.asFloatVector()
			blendFloat  = dataHandle3.asDouble()


			
			outputx = input1+((input2 - input1)*blendFloat)
			dataHandleOut = dataBlock.outputValue(ImageBlendNode.aOutColor)
			dataHandleOut.setMFloatVector(outputx)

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
	ImageBlendNode.aColor1 = nAttr.createColor( "walkableColor", "w" )
	nAttr.setDefault(0.0, 0.0, 0.0)
	nAttr.setKeyable(1)
	nAttr.setStorable(1)
	#nAttr.setUsedAsColor(1)
	nAttr.setReadable(1)
	nAttr.setWritable(1)



	# Input2 ----------------

	ImageBlendNode.aColor2 = nAttr.createColor( "walkableColor2", "w2" )
	nAttr.setDefault(0.0, 0.0, 0.0)
	nAttr.setKeyable(1)
	nAttr.setStorable(1)
	#nAttr.setUsedAsColor(1)
	nAttr.setReadable(1)
	nAttr.setWritable(1)

	# Blend ----------------
	ImageBlendNode.blend = nAttr.create("blend", "bl", OpenMaya.MFnNumericData.kDouble, 0.0)
	nAttr.setStorable(1)
	nAttr.setKeyable(1)
	nAttr.setWritable(1)
	nAttr.setReadable(1)


	# Output ----------------

	ImageBlendNode.aOutColor  = nAttr.createColor( "outColor", "oc" )
	nAttr.setStorable(0)
	nAttr.setHidden(0)
	nAttr.setReadable(1)
	nAttr.setWritable(0)


	# 2. Add Attributes
	ImageBlendNode.addAttribute(ImageBlendNode.aColor1)
	ImageBlendNode.addAttribute(ImageBlendNode.aColor2)
	ImageBlendNode.addAttribute(ImageBlendNode.blend)
	ImageBlendNode.addAttribute(ImageBlendNode.aOutColor)


	# 3. Define Affects
	ImageBlendNode.attributeAffects(ImageBlendNode.aColor1, ImageBlendNode.aOutColor)
	ImageBlendNode.attributeAffects(ImageBlendNode.aColor2, ImageBlendNode.aOutColor)
	ImageBlendNode.attributeAffects(ImageBlendNode.blend, ImageBlendNode.aOutColor)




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


