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

nodeName = "JRippleCollision"
nodeId = OpenMaya.MTypeId(0x102fff)


class RippleCollision(OpenMayaMPx.MPxDeformerNode):  
    '''
    Like we inherited MPxCommand Class for creating MEL Commands
                      MPxNode Class for creating Custom/ DG Node
    We are inheriting MPxDeformerNode form creating Deformer

    '''  
    amplitudeValue = OpenMaya.MObject()
    displace = OpenMaya.MObject()
    collisionMesh = OpenMaya.MObject()
    collideMatrix = OpenMaya.MObject()
    mMeshIntersector = OpenMaya.MMeshIntersector()

    def __init__(self):
        OpenMayaMPx.MPxDeformerNode.__init__(self)
  
    
    def deform(self,dataBlock,geoIterator,matrix,geometryIndex):    
        
        input = OpenMayaMPx.cvar.MPxDeformerNode_input
        inputGeom = OpenMayaMPx.cvar.MPxDeformerNode_inputGeom
        
        dataHandleInputArray = dataBlock.inputArrayValue(input)
        dataHandleInputArray.jumpToElement(geometryIndex)
        dataHandleInputElement = dataHandleInputArray.outputValue()         
        dataHandleInputGeom = dataHandleInputElement.child(inputGeom)
        inMesh = dataHandleInputGeom.asMesh()
        
 



        # CollisionMesh Attribute
        dataHandlecollisionMesh = dataBlock.inputValue(self.collisionMesh)
        collisionMesh = dataHandlecollisionMesh.asMesh()
        
        if collisionMesh.apiTypeStr() == "kInvalid":
            return "kInvalidParameter"
        #mFnMesh_collsionMesh = OpenMaya.MFnMesh(collisionMesh)
        
        # CollisionMatrix Attribute
        dataHandlecollisionMatrix = dataBlock.inputValue(self.collideMatrix)
        #collisionMeshMatrix = dataHandlecollisionMesh.asMatrix()
        collisionMeshMatrix = floatMMatrixToMMatrix_(dataHandlecollisionMatrix.asFloatMatrix())       
        
        mPointArrayAttachedMesh = OpenMaya.MPointArray()
        mFnMesh = OpenMaya.MFnMesh(inMesh)
        mFnMesh.getPoints(mPointArrayAttachedMesh)
        
 
        mMeshIntersector_collidingMesh = OpenMaya.MMeshIntersector()
        mMeshIntersector_collidingMesh.create(collisionMesh,collisionMeshMatrix)

        while( not geoIterator.isDone() ):        
            mPointOnMesh_closestPoint = OpenMaya.MPointOnMesh()
            try:
                mMeshIntersector_collidingMesh.getClosestPoint(geoIterator.position(),mPointOnMesh_closestPoint)
            except:
                print sys.exc_info()
                return OpenMaya.kUnknownParameter
            geoIterator.next()    

    def accessoryNodeSetup(self,dagModifier):       
        mObjLocator = dagModifier.createNode("locator")
        mFnDependLocator = OpenMaya.MFnDependencyNode(mObjLocator)
        mPlugWorld = OpenMaya.MPlug()
        mPlugWorld = mFnDependLocator.findPlug("worldMatrix",False)
        
        #dagModifier.doIt()

    def accessoryAttribute(self):
        return RippleCollision.collideMatrix


def floatMMatrixToMMatrix_(fm):
    mat = OpenMaya.MMatrix()
    OpenMaya.MScriptUtil.createMatrixFromList ([
        fm(0,0),fm(0, 1),fm(0, 2),fm(0, 3),
        fm(1,0),fm(1, 1),fm(1, 2),fm(1, 3),
        fm(2,0),fm(2, 1),fm(2, 2),fm(2, 3),
        fm(3,0),fm(3, 1),fm(3, 2),fm(3, 3)], mat)
    return mat
        
def deformerCreator():
    nodePtr = OpenMayaMPx.asMPxPtr(RippleCollision())
    return nodePtr

def nodeInitializer():
    mFnAttr = OpenMaya.MFnNumericAttribute()
    mFnTypedAttr = OpenMaya.MFnTypedAttribute()
    mFnMatrixAttr = OpenMaya.MFnMatrixAttribute()
    RippleCollision.amplitudeValue = mFnAttr.create("amplitudeValue", "amplitudeVal", OpenMaya.MFnNumericData.kFloat, 0.0)
    mFnAttr.setKeyable(1)
    mFnAttr.setMin(0.0) 
    mFnAttr.setMax(1.0)

    RippleCollision.displace = mFnAttr.create("displace", "disp", OpenMaya.MFnNumericData.kFloat, 0.0)
    mFnAttr.setKeyable(1)
    mFnAttr.setMin(0.0) 
    mFnAttr.setMax(10.0)
    
    RippleCollision.collideMatrix = mFnMatrixAttr.create("collideMatrix","collideMat",OpenMaya.MFnMatrixData.kMatrix)
    mFnAttr.setHidden(0)
    
    RippleCollision.collisionMesh = mFnTypedAttr.create("collisionMesh","collMesh",OpenMaya.MFnData.kMesh)
    
    

    RippleCollision.addAttribute(RippleCollision.amplitudeValue)
    RippleCollision.addAttribute(RippleCollision.displace)    
    RippleCollision.addAttribute(RippleCollision.collideMatrix)
    RippleCollision.addAttribute(RippleCollision.collisionMesh)
    
    
    outputGeom = OpenMayaMPx.cvar.MPxDeformerNode_outputGeom
    RippleCollision.attributeAffects(RippleCollision.amplitudeValue, outputGeom)  
    RippleCollision.attributeAffects(RippleCollision.displace, outputGeom)  
    RippleCollision.attributeAffects(RippleCollision.collideMatrix,outputGeom)  
    RippleCollision.attributeAffects(RippleCollision.collisionMesh,outputGeom) 
    
def initializePlugin(mobject):
    mplugin = OpenMayaMPx.MFnPlugin(mobject,"Chayan Vinayak","1.0")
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




