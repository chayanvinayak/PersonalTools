import sys
import maya.OpenMaya as OpenMaya
import maya.OpenMayaMPx as OpenMayaMPx


nodeName= "Ripple"
nodeID = OpenMaya.MTypeId(0x102fff)



class Ripple(OpenMayaMPx.MPxDeformerNode):
	'''
	Commands ----> MPxCommand
	Custom   ----> MPxNode
	Deformer ----> MPxDeformerNode	
	'''
	mObj_Amplitude = OpenMaya.MObject()
	mObj_Displace = OpenMaya.MObject()
	
	def __init__(self):
		OpenMayaMPx.MPxDeformerNode.__init__(self)
	
	def deform(self,dataBlock,geoIterator,matrix,geometryIndex)	
		
		input = OpenMayaMPx.cvar.MPxDeformerNode_input
		# 1. Attach a handle to input Array Attribute.
		dataHandleInputArray = datablock.inputArrayValue(input)
		# 2. Jump to particular element
		dataHandleInputArray.jumpToElement(geometryIndex)
		# 3. Attach a handle to specific data block
		dataHandleInputElement = dataHandleInputArray.inputValue()
		# 4. Reach to the child - inputGeom		
		inputGeom = OpenMayaMPx.cvar.MPxDeformerNode_inputGeom
		dataHandleInputGeom = dataHandleInputElement.child(inputGeom)
		inMesh = dataHandleInputGeom.asMesh()
		
		
		
		
		
		
	
	
def deformerCreator():
	nodePtr = OPenMayaMPx.asMPxPtr(Ripple())
	return nodePtr


def nodeInitializer():	
	'''
	Create Attributes - check
	Attach Attributes - check
	Design Circuitry  - check 
	'''
	
	mFnAttr = OpenMaya.MFnNumericAttribute()
	Ripple.mObj_Amplitude = mFnAttr.create("AttributeValue","AttrVal",OpenMaya.MFnNumericData.kFloat,0.0)
	mFnAttr.keyable(1)
	mFnAttr.setMin(0.0)
	mFnAttr.setMax(1.0)
	
	Ripple.mObj_Displace = mFnAttr.create("DisplaceValue","DispVal",OpenMaya.MFnNumericData.kFloat,0.0)
	mFnAttr.keyable(1)
	mFnAttr.setMin(0.0)
	mFnAttr.setMax(10.0)
	
	Ripple.addAttribute(Ripple.mObj_Amplitude)
	Ripple.addAttribute(Ripple.mObj_Displace)
	
	
	
	'''
	SWIG - Simplified Wrapper Interface Generator 
	
	'''
	
	outputGeom = OpenMayaMPx.cvar.MPxDeformerNode_outputGeom 
	Ripple.attributeAffects(Ripple.mObj_Amplitude,outputGeom )
	Ripple.attributeAffects(Ripple.mObj_Displace,outputGeom  )
	

	
def initializePlugin(mobject):
    mplugin = OpenMayaMPx.MFnPlugin(mobject,"Chayan Vinayak","1.0")
    try:
        mplugin.registerNode(nodeName, nodeId, deformerCreator, nodeInitializer,OpenMayaMPx.MPxNode.kDeformerNode)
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


	