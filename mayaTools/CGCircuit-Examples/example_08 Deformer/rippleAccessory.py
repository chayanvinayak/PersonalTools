'''
Accessory Nodes :
Accessory Nodes are the additional geometry objects that get created with Deformer node and are required by the deformer for controlling the deformation.
These are optional node , you dont have to have a accessory node with deformer.

Accessory Object should carry a property that if accessory Object is deleted Deformer Node should delete with it.
 - To enable that property we will have to connect worldMatrix of Accessory Object with a Matrix type Attribute of the Deformer.
 - And for making this connection we will have to create a Matrix type Attribute and attach it with the deformer Node.

For enabling Accessory Nodes, we will be writing 2 functions inside deformer class
 - accessoryNodeSetup()
     : accessoryNodeSetup() creates accessory object in the scene and to create this accessory object/node MDagModifier is passed to this function.
 - accesoryAttribute()
     : accessoryAttribute() is used to return the attribute which is connected to accessory Node

Goal : In this tutorial is to create a locator which will drive the displacement of the ripple wave of the deformer.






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
    # Add mObj_Matrix for Matrix attribute
    '''
    Step 2 : Add MObject for Matrix Attribute
    '''
    
    mObj_Matrix = OpenMaya.MObject()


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

        '''
        As we will be using this matrix information so we will have to extract this information from dataBlock.
        Step 5 : Attach DataHandle and extract value of Matrix Attribute
        '''
        
        # Matrix Attribute
        dataHandleMatrixValue = dataBlock.inputValue(Ripple.mObj_Matrix)
        MatrixValue = dataHandleMatrixValue.asMatrix()
        
        '''
        Step 8 : Read translation-X value from the Matrix of the locator.
                 As locator Matrix is connected to mObj_Matrix, we can read mObj_Matrix 
                 to get translation,rotation and scale value of locator.
         - using MTransformationMatrix()
        '''
        mtransMatrix = OpenMaya.MTransformationMatrix(MatrixValue)
        translationValue = mtransMatrix.getTranslation(OpenMaya.MSpace.kObject)
        #translationValue = OpenMaya.MVector(1,1,1)


        while( not geoIterator.isDone() ):  
            pointPosition = geoIterator.position()
            '''
            Step 9 : Add translation-X value in the calculation
            '''
            pointPosition.x = pointPosition.x + ( math.sin(geoIterator.index()+ translationValue[0] + displaceValue) * mFloatVectorArray_normals[geoIterator.index()].x * amplitudeValue * envelopeValue)
            pointPosition.y = pointPosition.y + ( math.sin(geoIterator.index()+ translationValue[0] + displaceValue) * mFloatVectorArray_normals[geoIterator.index()].y * amplitudeValue * envelopeValue)
            pointPosition.z = pointPosition.z + ( math.sin(geoIterator.index()+ translationValue[0] + displaceValue) * mFloatVectorArray_normals[geoIterator.index()].z * amplitudeValue * envelopeValue)
            geoIterator.setPosition(pointPosition)
            geoIterator.next()
        #geoIterator.setAllPositions(mPointArrayOutputMesh)

    '''
    Step 6 : 
    Override AccessoryNodeSetup() function    
    This function comes with deformer node and we will override this function only when we need an accessory object with deformer.
    As this function creates the object hence a dagModifier is passed to this function which creates that additional objects.
    
    We will do two things in this function :
    1. Create object.
    2. Connect "world matrix" attribute of the object with a matrix attribute of Deformer node.
    
    '''
            
       
    def accessoryNodeSetup(self,dagModifier):        
        #dagModifier = OpenMaya.MDagModifier()
        # 1. Create a locator
        mObjLocator = dagModifier.createNode("locator")#,OpenMaya.MObject.kNullObj
        # 2. Get "worldMatrix" Plug of the locator
        mFnDependLocator = OpenMaya.MFnDependencyNode(mObjLocator)
        
        mPlugWorld = OpenMaya.MPlug()
        mPlugWorld = mFnDependLocator.findPlug("worldMatrix",False)
        mObj_WorldAttr = mPlugWorld.attribute()
        
        #mObj_WorldAttr = mFnDependLocator.attribute("worldMatrix")
        
        # 3. Connect Locator's WorldMatrix  to  Ripple's Matrix Attribute
        #  locator.worldMatrix -------> Ripple.Matrix
        mStatusConnect = dagModifier.connect(mObjLocator,mObj_WorldAttr,self.thisMObject(),Ripple.mObj_Matrix) 
        return mStatusConnect

    '''
    Step 7 :
    AccessoryAttribute() function which will return 
    the MObject handle of matrix attribute of deformer node to which "worldMatrix" attribute is attached.
    which in this case is : mObj_Matrix
    
    
    
    Matrix attribute's MObject to which Accessory-object's worldMatrix is connected 
    which in this case is : mObj_Matrix
   
    '''
   
   
    def accessoryAttribute(self):
        return Ripple.mObj_Matrix
 

     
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
    
    '''
    Step 1 : Create an extra Matrix attribute : Matrix      
    
    '''
    
    mFnMatrixAttr = OpenMaya.MFnMatrixAttribute() 
    
    Ripple.mObj_Matrix = mFnMatrixAttr.create("Matrix","mat")
    mFnMatrixAttr.setStorable(0)
    '''
    Making this connectable is very important as we will connecting this attribute with the "worldMatrix" attribute of Accessory Object
    '''
    mFnMatrixAttr.setConnectable(1)
    
    
    
    
    
    '''

    -----------------------------------------------------------------------------------------
    '''
    Ripple.addAttribute(Ripple.mObj_Amplitude)
    Ripple.addAttribute(Ripple.mObj_Displace)    
    '''
    Step 3 :  Attach the Matrix attribute
    '''
    Ripple.addAttribute(Ripple.mObj_Matrix)
    
    
    outputGeom = OpenMayaMPx.cvar.MPxDeformerNode_outputGeom
    
    '''
    --------------------------------------------------------------------------------------------
    '''
    
    Ripple.attributeAffects(Ripple.mObj_Amplitude, outputGeom)  
    Ripple.attributeAffects(Ripple.mObj_Displace, outputGeom)  
    
    '''
    Step 4 : Design Circuitry    
    '''
    Ripple.attributeAffects(Ripple.mObj_Matrix, outputGeom)

    
def initializePlugin(mobject):
    mplugin = OpenMayaMPx.MFnPlugin(mobject,"Chayan Vinayak","1.08")
    try:
        mplugin.registerNode(nodeName, nodeId, deformerCreator, nodeInitializer,OpenMayaMPx.MPxNode.kDeformerNode)
        #OpenMaya.MGlobal.executeCommand( "makePaintable -attrType multiFloat -sm deformer "+nodeName+" weights;" );
        # API equivalent 
        #mDgMod = OpenMaya.MDGModifier()
        #mDgMod.commandToExecute("makePaintable -attrType multiFloat -sm deformer "+nodeName+" weights;" )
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




