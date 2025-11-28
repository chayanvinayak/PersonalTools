'''
What is a deformer node 
 


What makes Deformer node different from a Custom DG node ?
 - Deformer node unlike Custom DG-node comes with some already existing attributes.
 - and some already existing functions.

'''
import sys
import maya.OpenMaya as OpenMaya
import maya.OpenMayaMPx as OpenMayaMPx
import inspect


nodeName = "BlendShapeDeformer"
nodeId = OpenMaya.MTypeId(0x101fff)

class BlendShapeDeformer(OpenMayaMPx.MPxDeformerNode):    
    sourceMesh = OpenMaya.MObject()
    blendValue = OpenMaya.MObject()


    def __init__(self):
        OpenMayaMPx.MPxDeformerNode.__init__(self)

  
    def deform(self,dataBlock,geoIterator,matrix,multiIndex):

        input = OpenMayaMPx.cvar.MPxDeformerNode_input
        inputGeom = OpenMayaMPx.cvar.MPxDeformerNode_inputGeom
        
        dataHandleInputArray = dataBlock.inputArrayValue(input)
        dataHandleInputArray.jumpToElement(multiIndex)
        dataHandleInputElement = dataHandleInputArray.outputValue()         
        dataHandleInputGeom = dataHandleInputElement.child(inputGeom)
        inMesh = dataHandleInputGeom.asMesh()
        
        
        dataHandleBlendShape = dataBlock.inputValue(BlendShapeDeformer.sourceMesh)
        blendShape = dataHandleBlendShape.asMesh() 
               
        if blendShape.apiTypeStr() != "kMeshData":
            return OpenMaya.kUnknownParameter 
        
        dataHandleBlendValue = dataBlock.inputValue(BlendShapeDeformer.blendValue)
        blendValue = dataHandleBlendValue.asFloat()
        #envelope = dataHandleEnvelope.asFloat()
        
        envelope = OpenMayaMPx.cvar.MPxDeformerNode_envelope
        dataHandleEnvelope = dataBlock.inputValue(envelope)
        envelopeValue = dataHandleEnvelope.asFloat()        
        print envelopeValue
        
        mPointArrayAttachedMesh = OpenMaya.MPointArray()
        mFnMesh = OpenMaya.MFnMesh(inMesh)
        mFnMesh.getPoints(mPointArrayAttachedMesh)
        
        mPointArraySourceMesh = OpenMaya.MPointArray()
        mFnMesh = OpenMaya.MFnMesh(blendShape)
        mFnMesh.getPoints(mPointArraySourceMesh)
                
        '''
        if not inMesh:
            return OpenMaya.kUnknownParameter  
        '''
        while( not geoIterator.isDone() ):  
            '''
            iterator is working on outPut Mesh          
            '''
            pointPosition = geoIterator.position()
            ''' following command returns MVector'''
            #outMeshPoint = mPointArraySourceMesh[geoIterator.index()] - outMeshPoint
            pointPosition.x = pointPosition.x + (( mPointArraySourceMesh[geoIterator.index()].x - pointPosition.x) * blendValue)  * envelopeValue
            pointPosition.y = pointPosition.y + (( mPointArraySourceMesh[geoIterator.index()].y - pointPosition.y) * blendValue)  * envelopeValue
            pointPosition.z = pointPosition.z + (( mPointArraySourceMesh[geoIterator.index()].z - pointPosition.z) * blendValue)  * envelopeValue
            
            geoIterator.setPosition(pointPosition)
            geoIterator.next()
        #geoIterator.setAllPositions(mPointArrayOutputMesh)
        
        '''
        if inMesh != None:
            pass
        else:
			return OpenMaya.kUnknownParameter  
		'''        
                 
def deformerCreator():
    nodePtr = OpenMayaMPx.asMPxPtr(BlendShapeDeformer())
    return nodePtr

def nodeInitializer():
    mFnAttr = OpenMaya.MFnNumericAttribute()
    mFnTypedAttr = OpenMaya.MFnTypedAttribute()
    
    BlendShapeDeformer.sourceMesh = mFnTypedAttr.create("blendShape", "blendShape", OpenMaya.MFnData.kMesh)

    BlendShapeDeformer.blendValue = mFnAttr.create("blendValue", "blendVal", OpenMaya.MFnNumericData.kFloat, 0.0)
    mFnAttr.setKeyable(1)
    mFnAttr.setMin(0.0) 
    mFnAttr.setMax(1.0)


    BlendShapeDeformer.addAttribute(BlendShapeDeformer.sourceMesh)
    BlendShapeDeformer.addAttribute(BlendShapeDeformer.blendValue)
    outputGeom = OpenMayaMPx.cvar.MPxDeformerNode_outputGeom
    BlendShapeDeformer.attributeAffects(BlendShapeDeformer.sourceMesh, outputGeom) 
    BlendShapeDeformer.attributeAffects(BlendShapeDeformer.blendValue, outputGeom)    
   
    
def initializePlugin(mobject):
    mplugin = OpenMayaMPx.MFnPlugin(mobject)
    try:
        mplugin.registerNode(nodeName, nodeId, deformerCreator, nodeInitializer,OpenMayaMPx.MPxNode.kDeformerNode)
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




