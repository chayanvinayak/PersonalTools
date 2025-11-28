import sys
import maya.OpenMaya as OpenMaya
import maya.OpenMayaMPx as OpenMayaMPx
import math
from maya.mel import eval

nodeName = "RampDeformer"
attrName = "bulgeCurve"
nodeId = OpenMaya.MTypeId(0x103fff)

class MRampTest(OpenMayaMPx.MPxDeformerNode):  
    splineCurve = OpenMaya.MRampAttribute()

    def __init__(self):
        OpenMayaMPx.MPxDeformerNode.__init__(self)
        
def deformerCreator():
    nodePtr = OpenMayaMPx.asMPxPtr(MRampTest())
    return nodePtr

def nodeInitializer():
    # Ramp Attribute
    mRampAttr = OpenMaya.MRampAttribute()
    MRampTest.splineCurve = mRampAttr.createCurveRamp(attrName, "blgC")
    MRampTest.addAttribute(MRampTest.splineCurve)
    

def initializePlugin(mobject):
    mplugin = OpenMayaMPx.MFnPlugin(mobject,"Chayan Vinayak","1.0")
    print mplugin
    try:
        mplugin.registerNode(nodeName, nodeId, deformerCreator, nodeInitializer,OpenMayaMPx.MPxNode.kDeformerNode)
        OpenMaya.MGlobal.executeCommand("global proc AE"+nodeName+"Template( string $name ){editorTemplate -beginScrollLayout;editorTemplate -beginLayout \"Ramp Deformer Attributes\" -collapse 0;editorTemplate -addControl \""+attrName+"\";editorTemplate -endLayout;editorTemplate -addExtraControls;editorTemplate -endScrollLayout;AEaddRampControl (\""+attrName+"\" );}") 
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