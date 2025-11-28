'''
What is a deformer node 
 
A DG node that takes one or more than one geometry as an input and apply a deformation algorithm on the input information 
and outputs the result of the algorithm .
The result might be in the form of change of vertex positions, CVs or normals etc.

What makes Deformer node different from a Custom DG node ?

 - Deformer node unlike Custom DG-node comes with some already existing attributes.
     - Input (Array of Inputs )
       which contains InputGeometry 
     - outputgeometry ( Array of Inputs )
     - weightList ( Array of Inputs )
     - envelope

 - and some already existing functions 
     - compute() 
     - and empty deform() 

'''
import sys
import maya.OpenMaya as OpenMaya
import maya.OpenMayaMPx as OpenMayaMPx
import math

nodeName = "RippleDeformer"
nodeId = OpenMaya.MTypeId(0x101fff)


class Ripple(OpenMayaMPx.MPxDeformerNode):  
    mObj_Amplitude = OpenMaya.MObject()
    mObj_Displace = OpenMaya.MObject()


    def __init__(self):
        OpenMayaMPx.MPxDeformerNode.__init__(self)
  
    def deform(self,dataBlock,geoIterator,matrix,geometryIndex):
        input = OpenMayaMPx.cvar.MPxDeformerNode_input
        dataHandleInputArray = dataBlock.inputArrayValue(input)
        dataHandleInputArray.jumpToElement(geometryIndex)
        dataHandleInputElement = dataHandleInputArray.inputValue()
        
        inputGeom = OpenMayaMPx.cvar.MPxDeformerNode_inputGeom        
        dataHandleInputGeom = dataHandleInputElement.child(inputGeom)
        inMesh = dataHandleInputGeom.asMesh()
        if inMesh.isNull():
            return OpenMaya.kSuccess;

        
        # Envelope Attribute
        envelope = OpenMayaMPx.cvar.MPxDeformerNode_envelope
        dataHandleEnvelope = dataBlock.inputValue(envelope)
        envelopeValue = dataHandleEnvelope.asFloat()        

        # Amplitude Attribute 
        dataHandleAmplitudeValue = dataBlock.inputValue(Ripple.mObj_Amplitude)
        amplitudeValue = dataHandleAmplitudeValue.asFloat()
        
        # Displace Attribute
        dataHandleDisplaceValue = dataBlock.inputValue(Ripple.mObj_Displace)
        displaceValue = dataHandleDisplaceValue.asFloat()
        
        mFloatVectorArray_normals = OpenMaya.MFloatVectorArray()
        mFnMesh = OpenMaya.MFnMesh(inMesh)
        #mFnMesh.getPoints(mPointArrayAttachedMesh)
        mFnMesh.getVertexNormals( False, mFloatVectorArray_normals, OpenMaya.MSpace.kObject )     
        

        while( not geoIterator.isDone() ):  
            pointPosition = geoIterator.position()
            # To find out the weight value of each vertex, we will use a function 
            # weightValue() which comes with a deformer node.
            # This function takes 3 arguments : 
            #  -  dataBlock in which the information is coming
            #  -  geometry index which is the index value of the geometry which is effected.
            #  -  component index which in this case is index of the vertex. 
            #
            
            weight = self.weightValue(dataBlock,geometryIndex,geoIterator.index())
            pointPosition.x = pointPosition.x + ( math.sin(geoIterator.index()+displaceValue) * mFloatVectorArray_normals[geoIterator.index()].x * amplitudeValue * weight * envelopeValue)
            pointPosition.y = pointPosition.y + ( math.sin(geoIterator.index()+displaceValue) * mFloatVectorArray_normals[geoIterator.index()].y * amplitudeValue * weight * envelopeValue)
            pointPosition.z = pointPosition.z + ( math.sin(geoIterator.index()+displaceValue) * mFloatVectorArray_normals[geoIterator.index()].z * amplitudeValue * weight * envelopeValue)
            geoIterator.setPosition(pointPosition)
            geoIterator.next()
        #geoIterator.setAllPositions(mPointArrayOutputMesh)
        

     
def deformerCreator():
    nodePtr = OpenMayaMPx.asMPxPtr(Ripple())
    return nodePtr

def nodeInitializer():
    
    mFnAttr = OpenMaya.MFnNumericAttribute()
    Ripple.mObj_Amplitude = mFnAttr.create("AmplitudeValue", "AmplitudeVal", OpenMaya.MFnNumericData.kFloat, 0.0)
    mFnAttr.setKeyable(1)
    mFnAttr.setMin(0.0) 
    mFnAttr.setMax(1.0)


    Ripple.mObj_Displace = mFnAttr.create("displace", "disp", OpenMaya.MFnNumericData.kFloat, 0.0)
    mFnAttr.setKeyable(1)
    mFnAttr.setMin(0.0) 
    mFnAttr.setMax(10.0)

    Ripple.addAttribute(Ripple.mObj_Amplitude)
    Ripple.addAttribute(Ripple.mObj_Displace)    

    outputGeom = OpenMayaMPx.cvar.MPxDeformerNode_outputGeom

    Ripple.attributeAffects(Ripple.mObj_Amplitude, outputGeom)  
    Ripple.attributeAffects(Ripple.mObj_Displace, outputGeom)  

    
def initializePlugin(mobject):
    mplugin = OpenMayaMPx.MFnPlugin(mobject,"Chayan Vinayak","1.08")
    try:
		mplugin.registerNode(nodeName, nodeId, deformerCreator, nodeInitializer,OpenMayaMPx.MPxNode.kDeformerNode)
		#OpenMaya.MGlobal.executeCommand( "makePaintable -attrType multiFloat -sm deformer "+nodeName+" weights;" );
		# API equivalent 

		# There is a command in MEL for making an attribute of a node paintable.
		# which is makePaintable
		# and this command executes several other commands and there is no api command for this.
		# so in this case we will use API equivalent of the MEL command
		
		# We will use a MDGModifier for this.
		# Usually MDGModifier is a dependency Graph modifier which is used to :
		# 1. Adding nodes
		# 2. making new connections.
		# 3. Removing COnnections
		# and this also provides us a method of executing MEL command inside API code.
		#mDgMod = OpenMaya.MDGModifier()
		#mDgMod.commandToExecute("makePaintable -attrType multiFloat -shapeMode deformer "+nodeName+" weights;" )
		#mDgMod.commandToExecute("makePaintable -attrType \"multiFloat\" -shapeMode \"deformer\" \""+nodeName+"\" \"weights\";" )
		#makePaintable -attrType "multiFloat" -sm "deformer" "weightGeometryFilter" "weights";
		#mDgMod.doIt()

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




