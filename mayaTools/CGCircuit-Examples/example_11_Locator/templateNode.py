import sys
import maya.OpenMaya as OpenMaya
import maya.OpenMayaMPx as OpenMayaMPx

nodeName = "CustomNode"
nodeId = OpenMaya.MTypeId(0x100fff)

class CustomNode(OpenMayaMPx.MPxNode):
	inPut = OpenMaya.MObject()
	outPut = OpenMaya.MObject()

	def __init__(self):
		OpenMayaMPx.MPxNode.__init__(self)    

	def compute(self, plug, dataBlock):
		if plug == CustomNode.outPut:
			dataHandle_inPut = dataBlock.inputValue(CustomNode.inPut)
			inPut = dataHandle_inPut.asFloat()

			outPut = inPut # float(2 * 3.14 * inPut)
			dataHandle_outPut = dataBlock.outputValue(CustomNode.outPut)
			dataHandle_outPut.setFloat(outPut)
			dataBlock.setClean(plug)
		else:
			return OpenMaya.kUnknownParameter


	

def nodeCreator():
	nodePtr = OpenMayaMPx.asMPxPtr(CustomNode())
	return nodePtr

def nodeInitializer():
	mFnAttr = OpenMaya.MFnNumericAttribute()    
	CustomNode.inPut = mFnAttr.create("input", "in", OpenMaya.MFnNumericData.kFloat, 0.0)
	mFnAttr.setReadable(1)
	mFnAttr.setWritable(1)
	mFnAttr.setKeyable(1)
	mFnAttr.setStorable(1)
	mFnAttr.setHidden(0)

	CustomNode.outPut = mFnAttr.create("output", "out", OpenMaya.MFnNumericData.kFloat)
	mFnAttr.setReadable(1)
	mFnAttr.setWritable(0)
	mFnAttr.setKeyable(0)
	mFnAttr.setStorable(0)
	mFnAttr.setHidden(0)
	
	CustomNode.addAttribute(CustomNode.inPut)
	CustomNode.addAttribute(CustomNode.outPut)
	
	CustomNode.attributeAffects(CustomNode.inPut, CustomNode.outPut) 
    
    
def initializePlugin(mobject):
    mplugin = OpenMayaMPx.MFnPlugin(mobject)
    try:
        mplugin.registerNode(nodeName, nodeId, nodeCreator, nodeInitializer)
    except:
        sys.stderr.write("Failed to register node: %s" % CustomNode)
        raise

def uninitializePlugin(mobject):
    mplugin = OpenMayaMPx.MFnPlugin(mobject)
    try:
        mplugin.deregisterNode(nodeId)
    except:
        sys.stderr.write("Failed to deregister node: %s" % CustomNode)
        raise




