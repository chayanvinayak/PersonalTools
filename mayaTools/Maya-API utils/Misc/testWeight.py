import sys
import maya.OpenMaya as OpenMaya
import maya.OpenMayaMPx as OpenMayaMPx
import math

nodeName= "RDeformer"
nodeId = OpenMaya.MTypeId(0x111fff)

class Test(OpenMayaMPx.MPxDeformerNode):
	mObj_Amplitude = OpenMaya.MObject()
	mObj_Displace = OpenMaya.MObject()
	
	def __init__(self):
		OpenMayaMPx.MPxDeformerNode.__init__(self)
	
	def deform(self,dataBlock,geoIterator,matrix,geometryIndex):	
		input = OpenMayaMPx.cvar.MPxDeformerNode_input
		dataHandleInputArray = dataBlock.outputArrayValue(input)
		dataHandleInputArray.jumpToElement(geometryIndex)
		dataHandleInputElement = dataHandleInputArray.outputValue()
		inputGeom = OpenMayaMPx.cvar.MPxDeformerNode_inputGeom
		dataHandleInputGeom = dataHandleInputElement.child(inputGeom)
		inMesh = dataHandleInputGeom.asMesh()
		
		envelope = OpenMayaMPx.cvar.MPxDeformerNode_envelope
		dataHandleEnvelope = dataBlock.inputValue(envelope)
		envelopeValue = dataHandleEnvelope.asFloat()
		
		dataHandleAmplitude = dataBlock.inputValue(Test.mObj_Amplitude)
		amplitudeValue = dataHandleAmplitude.asFloat()
		
		dataHandleDisplace = dataBlock.inputValue(Test.mObj_Displace)
		displaceValue = dataHandleDisplace.asFloat()
		
		mFloatVectorArray_normal = OpenMaya.MFloatVectorArray()
		mFnMesh = OpenMaya.MFnMesh(inMesh)
		mFnMesh.getVertexNormals(False,mFloatVectorArray_normal,OpenMaya.MSpace.kObject)
		
		mPointArray_meshVert = OpenMaya.MPointArray()
		while( not geoIterator.isDone()):
			pointPosition = geoIterator.position()
			weight = self.weightValue(dataBlock,geometryIndex,geoIterator.index())	
			pointPosition.x  = pointPosition.x + math.sin( geoIterator.index() + displaceValue ) * amplitudeValue * mFloatVectorArray_normal[geoIterator.index()].x * weight * envelopeValue
			pointPosition.y  = pointPosition.y + math.sin( geoIterator.index() + displaceValue ) * amplitudeValue * mFloatVectorArray_normal[geoIterator.index()].y * weight * envelopeValue
			pointPosition.z  = pointPosition.z + math.sin( geoIterator.index() + displaceValue ) * amplitudeValue * mFloatVectorArray_normal[geoIterator.index()].z * weight * envelopeValue
			mPointArray_meshVert.append(pointPosition)
	
			geoIterator.next()
		geoIterator.setAllPositions(mPointArray_meshVert)
		
def deformerCreator():
	nodePtr = OpenMayaMPx.asMPxPtr(Test())
	return nodePtr


def nodeInitializer():	
	mFnAttr = OpenMaya.MFnNumericAttribute()
	Test.mObj_Amplitude = mFnAttr.create("AmplitudeValue","AmplitudeVal",OpenMaya.MFnNumericData.kFloat,0.0)
	mFnAttr.setKeyable(1)
	mFnAttr.setMin(0.0)
	mFnAttr.setMax(1.0)
	
	Test.mObj_Displace = mFnAttr.create("DisplaceValue","DispVal",OpenMaya.MFnNumericData.kFloat,0.0)
	mFnAttr.setKeyable(1)
	mFnAttr.setMin(0.0)
	mFnAttr.setMax(10.0)
	
	Test.addAttribute(Test.mObj_Amplitude)
	Test.addAttribute(Test.mObj_Displace)
	weights = OpenMayaMPx.cvar.MPxDeformerNode_weights 
	outputGeom = OpenMayaMPx.cvar.MPxDeformerNode_outputGeom 
	Test.attributeAffects(Test.mObj_Amplitude,outputGeom )
	Test.attributeAffects(Test.mObj_Displace,outputGeom  )
	

	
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


	