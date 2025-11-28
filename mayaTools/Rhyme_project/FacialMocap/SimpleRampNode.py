import sys
import maya.OpenMaya as OpenMaya
import maya.OpenMayaMPx as OpenMayaMPx

nodeName = "SimpleRampNode"
nodeId = OpenMaya.MTypeId(0x00137000)

class SimpleRampNode(OpenMayaMPx.MPxNode):
    kAuthor = "Test Author"
    kVersion = '1.0'

    # Attributes
    inputCurve = OpenMaya.MObject()
    inputValue = OpenMaya.MObject()
    outputValue = OpenMaya.MObject()
    
    def __init__(self):
        OpenMayaMPx.MPxNode.__init__(self)

    def compute(self, plug, dataBlock):
        if plug != SimpleRampNode.outputValue:
            return OpenMaya.kUnknownParameter

        # Get input value (0-1 range to sample the curve)
        inputVal = dataBlock.inputValue(SimpleRampNode.inputValue).asFloat()
        
        # Clamp input to 0-1 range
        inputVal = max(0.0, min(1.0, inputVal))
        
        # Get the ramp attribute
        rampAttr = OpenMaya.MRampAttribute(self.thisMObject(), SimpleRampNode.inputCurve)
        
        # Sample the ramp curve at the input position
        util = OpenMaya.MScriptUtil()
        util.createFromDouble(0.0)
        valuePtr = util.asFloatPtr()
        
        rampAttr.getValueAtPosition(inputVal, valuePtr)
        curveValue = util.getFloat(valuePtr)
        
        # Set the output value
        outputHandle = dataBlock.outputValue(SimpleRampNode.outputValue)
        outputHandle.setFloat(curveValue)
        
        dataBlock.setClean(plug)

def nodeCreator():
    return OpenMayaMPx.asMPxPtr(SimpleRampNode())

def nodeInitializer():
    nAttr = OpenMaya.MFnNumericAttribute()
    rampAttr = OpenMaya.MRampAttribute()
    
    # Create input value attribute (0-1 to sample the curve)
    SimpleRampNode.inputValue = nAttr.create("inputValue", "inVal", OpenMaya.MFnNumericData.kFloat, 0.5)
    nAttr.setStorable(True)
    nAttr.setKeyable(True)
    nAttr.setWritable(True)
    nAttr.setReadable(True)
    nAttr.setMin(0.0)
    nAttr.setMax(1.0)
    
    # Create ramp curve attribute
    SimpleRampNode.inputCurve = rampAttr.createCurveRamp("inputCurve", "inCrv")
    rampAttrFn = OpenMaya.MFnAttribute(SimpleRampNode.inputCurve)
    rampAttrFn.setWritable(True)
    rampAttrFn.setStorable(True)
    rampAttrFn.setReadable(True)
    rampAttrFn.setKeyable(True)
    rampAttrFn.setCached(True)
    rampAttrFn.setHidden(False)
    
    # Create output value attribute
    SimpleRampNode.outputValue = nAttr.create("outputValue", "outVal", OpenMaya.MFnNumericData.kFloat, 0.0)
    nAttr.setStorable(False)
    nAttr.setKeyable(False)
    nAttr.setWritable(False)
    nAttr.setReadable(True)
    
    # Add attributes to node
    SimpleRampNode.addAttribute(SimpleRampNode.inputValue)
    SimpleRampNode.addAttribute(SimpleRampNode.inputCurve)
    SimpleRampNode.addAttribute(SimpleRampNode.outputValue)
    
    # Set up attribute affects relationships
    SimpleRampNode.attributeAffects(SimpleRampNode.inputValue, SimpleRampNode.outputValue)
    SimpleRampNode.attributeAffects(SimpleRampNode.inputCurve, SimpleRampNode.outputValue)

def initializePlugin(mobject):
    mplugin = OpenMayaMPx.MFnPlugin(mobject, SimpleRampNode.kAuthor, SimpleRampNode.kVersion, '2018')
    try:
        mplugin.registerNode(nodeName, nodeId, nodeCreator, nodeInitializer)
        print("Successfully registered node: %s" % nodeName)
    except:
        sys.stderr.write("Failed to register node: %s" % nodeName)
        raise

def uninitializePlugin(mobject):
    mplugin = OpenMayaMPx.MFnPlugin(mobject)
    try:
        mplugin.deregisterNode(nodeId)
        print("Successfully deregistered node: %s" % nodeName)
    except:
        sys.stderr.write("Failed to deregister node: %s" % nodeName)
        raise