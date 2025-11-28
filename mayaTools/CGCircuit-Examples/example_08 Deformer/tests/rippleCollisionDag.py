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
        
        '''
        Inputs needed : 
        
        1. Colliding-mesh (mesh2) vertex info : 
        
        inMesh :------------------------------
        2. Deforming-mesh : vertex info
        3. Deforming-mesh : matrix info

        '''
        input = OpenMayaMPx.cvar.MPxDeformerNode_input
        inputGeom = OpenMayaMPx.cvar.MPxDeformerNode_inputGeom
        
        dataHandleInputArray = dataBlock.inputArrayValue(input)
        dataHandleInputArray.jumpToElement(geometryIndex)
        dataHandleInputElement = dataHandleInputArray.outputValue()         
        dataHandleInputGeom = dataHandleInputElement.child(inputGeom)
        inMesh = dataHandleInputGeom.asMesh()
        
        envelope = OpenMayaMPx.cvar.MPxDeformerNode_envelope
        dataHandleEnvelope = dataBlock.inputValue(envelope)
        envelopeValue = dataHandleEnvelope.asFloat()        

        # Amplitude Attribute
        dataHandleAmplitudeValue = dataBlock.inputValue(RippleCollision.amplitudeValue)
        amplitudeValue = dataHandleAmplitudeValue.asFloat()
        
        # Displace Attribute
        dataHandleDisplaceValue = dataBlock.inputValue(RippleCollision.displace)
        displaceValue = dataHandleDisplaceValue.asFloat()
        
        # CollisionMesh Attribute
        dataHandlecollisionMesh = dataBlock.inputValue(self.collisionMesh)
        collisionMesh = dataHandlecollisionMesh.asMesh()

        
        if collisionMesh.apiTypeStr() == "kInvalid":
            return "kInvalidParameter"
        #mFnMesh_collsionMesh = OpenMaya.MFnMesh(collisionMesh)
        
        # CollisionMatrix Attribute
        dataHandlecollisionMatrix = dataBlock.inputValue(RippleCollision.collideMatrix)
        #collisionMeshMatrix = dataHandlecollisionMatrix.asMatrix()
        
        #collisionTransMatrix = OpenMayaMPx.MPxTransformationMatrix(collisionMeshMatrix)
        collisionMeshMatrix = floatMMatrixToMMatrix_(dataHandlecollisionMatrix.asFloatMatrix())
              
        mPointArrayAttachedMesh = OpenMaya.MPointArray()
        mFnMesh = OpenMaya.MFnMesh(inMesh)
        mFnMesh.getPoints(mPointArrayAttachedMesh)
        
        mFnDeformingMesh = OpenMaya.MFnMesh(inMesh)
        mFnCollidingMesh = OpenMaya.MFnMesh(collisionMesh)
        
        mPointArray_colliderMesh = OpenMaya.MPointArray() 
        mFnCollidingMesh.getPoints(mPointArray_colliderMesh,OpenMaya.MSpace.kWorld)     

        '''
        inMesh
        collisionMesh
        collisionMeshMatrix
        
        mDagPath1.extendToShape()
        mDagPath1.fullPathName()
        '''
        
        mMeshIntersector_collidingMesh = OpenMaya.MMeshIntersector()
        '''
        print collisionMesh
        print collisionMesh.apiTypeStr()
        print collisionMeshMatrix
        '''
        

        mMeshIntersector_collidingMesh.create(collisionMesh,collisionMeshMatrix)
        #mMeshIntersector_collidingMesh.create(collisionMesh,collisionTransMatrix.asMatrix())
        import copy
        newMeshPoints = OpenMaya.MPointArray()
        while( not geoIterator.isDone() ):
            #mPoint_sourcePoint = geoIterator.position()
            #mPoint_sourcePoint = copy.copy(mPointArray_colliderMesh[geoIterator.index()]   )  
            mPoint_sourcePoint = copy.copy(geoIterator.position())                
            mPointOnMesh_closestPoint = OpenMaya.MPointOnMesh()
            
            try:
                mMeshIntersector_collidingMesh.getClosestPoint(OpenMaya.MPoint(geoIterator.position()),mPointOnMesh_closestPoint)
                #mMeshIntersector_collidingMesh.getClosestPoint(OpenMaya.MPoint(mPoint_sourcePoint),mPointOnMesh_closestPoint,OpenMaya.MSpace.kWorld)
            except:
                print sys.exc_info()
                return OpenMaya.kUnknownParameter
            mPoint_closestPoint = OpenMaya.MPoint(mPointOnMesh_closestPoint.getPoint().x,mPointOnMesh_closestPoint.getPoint().y,mPointOnMesh_closestPoint.getPoint().z)    
        
            pointNormal = OpenMaya.MVector()
            mFloatArray_temp = OpenMaya.MFloatArray()
            mFnCollidingMesh.getVertexNormal(geoIterator.index(), pointNormal , OpenMaya.MSpace.kObject)
            
            # define an intersection ray from the mesh that should be deformed
            raySource = OpenMaya.MFloatPoint(mPoint_sourcePoint.x , mPoint_sourcePoint.y , mPoint_sourcePoint.z )
            mPoint_sourcePoint = OpenMaya.MPoint(mPoint_sourcePoint.x , mPoint_sourcePoint.y , mPoint_sourcePoint.z )
            rayDirection = OpenMaya.MFloatVector(pointNormal)
            point = OpenMaya.MPoint(mPoint_sourcePoint)
            
            # MeshFn.allIntersections variables
            faceIds = None
            triIds = None
            idsSorted = True
            space = OpenMaya.MSpace.kWorld
            #maxParam = thresholdValue
            #maxParam = None
            maxParam = 4
            tolerance = 1e-9
            # testBothDirs = False
            testBothDirs = True
            #accelParams = self.mmAccelParams
            accelParams = None
            sortHits = True
            hitPoints1 = OpenMaya.MFloatPointArray()
            hitRayParams = OpenMaya.MFloatArray(mFloatArray_temp)
            hitFaces = None
            hitTriangles = None
            hitBary1s = None
            hitBary2s = None
            gotHit = False
            gotHit = mFnDeformingMesh.allIntersections( raySource,rayDirection, faceIds, triIds, idsSorted, space, maxParam, testBothDirs, accelParams,sortHits, hitPoints1, hitRayParams, hitFaces, hitTriangles, hitBary1s, hitBary2s )
            if (gotHit):
                #geoIterator.setPosition(mPoint_closestPoint * collisionMeshMatrix,OpenMaya.MSpace.kWorld)
                #geoIterator.setPosition(mPoint_closestPoint * collisionMeshMatrix)
                #geoIterator.setPosition(mPoint_closestPoint)
                newMeshPoints.append(mPoint_closestPoint)
            else:
                #geoIterator.setPosition(mPointArray_colliderMesh[geoIterator.index()])
                newMeshPoints.append(geoIterator.position())
            geoIterator.next()
        mFnDeformingMesh.setPoints(newMeshPoints, OpenMaya.MSpace.kObject)
            
            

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




