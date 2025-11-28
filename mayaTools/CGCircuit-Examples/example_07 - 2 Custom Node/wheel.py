import sys
import maya.OpenMaya as OpenMaya
import maya.OpenMayaMPx as OpenMayaMPx

nodeName = "WheelNode"
nodeId = OpenMaya.MTypeId(0x100fff)

class WheelNode(OpenMayaMPx.MPxNode):
    inRadius = OpenMaya.MObject()
    inTranslate = OpenMaya.MObject()
    outRotate = OpenMaya.MObject()

    def __init__(self):
		OpenMayaMPx.MPxNode.__init__(self)    

    def compute(self, plug, dataBlock):
        if plug == WheelNode.outRotate:
            dataHandleRadius = dataBlock.inputValue(WheelNode.inRadius)
            dataHandleTranslate = dataBlock.inputValue(WheelNode.inTranslate)
            inRadius = dataHandleRadius.asFloat()
            inTranslate = dataHandleTranslate.asFloat()
            outRotate = float(inTranslate) / float(2 * 3.14 * inRadius) * (-360)
            dataHandleRotation = dataBlock.outputValue(WheelNode.outRotate)
            dataHandleRotation.setFloat(outRotate)
            dataBlock.setClean(plug)
        else:
			return OpenMaya.kUnknownParameter          

def nodeCreator():
    nodePtr = OpenMayaMPx.asMPxPtr(WheelNode())
    return nodePtr

def nodeInitializer():
    mFnAttr = OpenMaya.MFnNumericAttribute()  
    WheelNode.inTranslate = mFnAttr.create("translate", "t", OpenMaya.MFnNumericData.kFloat, 0.0)
    mFnAttr.setReadable(1) 
    mFnAttr.setWritable(1)
    mFnAttr.setKeyable(1)
    mFnAttr.setStorable(1)
    
    
    
    WheelNode.inRadius = mFnAttr.create("radius", "r", OpenMaya.MFnNumericData.kFloat, 0.0)
    mFnAttr.setReadable(1)
    mFnAttr.setWritable(1)
    mFnAttr.setKeyable(1)
    mFnAttr.setStorable(1)
    
        
    WheelNode.outRotate = mFnAttr.create("rotation", "rot", OpenMaya.MFnNumericData.kFloat)
    mFnAttr.setReadable(1)
    mFnAttr.setWritable(0)
    mFnAttr.setKeyable(0)
    mFnAttr.setStorable(0)
    mFnAttr.setHidden(0)
    
    WheelNode.addAttribute(WheelNode.inTranslate)
    WheelNode.addAttribute(WheelNode.inRadius)
    WheelNode.addAttribute(WheelNode.outRotate)

    WheelNode.attributeAffects(WheelNode.inTranslate, WheelNode.outRotate) 
    WheelNode.attributeAffects(WheelNode.inRadius, WheelNode.outRotate) 
    
    
def initializePlugin(mobject):
    mplugin = OpenMayaMPx.MFnPlugin(mobject)
    try:
        mplugin.registerNode(nodeName, nodeId, nodeCreator, nodeInitializer)
    except:
        sys.stderr.write("Failed to register node: %s" % nodeName)
        raise

def uninitializePlugin(mobject):
    mplugin = OpenMayaMPx.MFnPlugin(mobject)
    try:
        mplugin.deregisterNode(nodeId)
    except:
        sys.stderr.write("Failed to deregister node: %s" % nodeName)
        raise




