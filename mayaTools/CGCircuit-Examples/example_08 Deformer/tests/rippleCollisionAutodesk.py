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

nodeName = "Collision"
nodeId = OpenMaya.MTypeId(0x102fff)

class RippleCollision(OpenMayaMPx.MPxDeformerNode):  

    collisionMesh = OpenMaya.MObject()
    collideMatrix = OpenMaya.MObject()
    deformingBBox = OpenMaya.MObject()

    
    mMeshIntersector = OpenMaya.MMeshIntersector()

    def __init__(self):
        OpenMayaMPx.MPxDeformerNode.__init__(self)
  

    def deform(self,dataBlock,geoIterator,matrix,geometryIndex):    
        
        # Reaching to InputGeom.        
        input = OpenMayaMPx.cvar.MPxDeformerNode_input
        inputGeom = OpenMayaMPx.cvar.MPxDeformerNode_inputGeom
        
        dataHandleInputArray = dataBlock.inputArrayValue(input)
        dataHandleInputArray.jumpToElement(geometryIndex)
        dataHandleInputElement = dataHandleInputArray.inputValue()         
        dataHandleInputGeom = dataHandleInputElement.child(inputGeom)
        inMesh = dataHandleInputGeom.asMesh()
        

        # CollisionMesh Attribute
        dataHandlecollisionMesh = dataBlock.inputValue(RippleCollision.collisionMesh)
        collisionMesh = dataHandlecollisionMesh.asMesh()
        
        if collisionMesh.apiTypeStr() == "kInvalid":
            return "kInvalidParameter"
  
        # CollisionMatrix Attribute
        dataHandlecollisionMatrix = dataBlock.inputValue(RippleCollision.collideMatrix)
        #collisionMeshMatrix = OpenMaya.MMatrix(dataHandlecollisionMatrix.asMatrix())
        collisionMeshMatrix = floatMMatrixToMMatrix_(dataHandlecollisionMatrix.asFloatMatrix())
        
     
        # Get World Space Position of Points of Colliding and Deforming Mesh
        mFnDeformingMesh = OpenMaya.MFnMesh(inMesh)
        mFnCollidingMesh = OpenMaya.MFnMesh(collisionMesh)
        
        mPointArray_colliderMesh = OpenMaya.MPointArray() 
        mFnCollidingMesh.getPoints(mPointArray_colliderMesh,OpenMaya.MSpace.kWorld)     

        mPointArray_deformingMesh = OpenMaya.MPointArray() 
        mFnDeformingMesh.getPoints(mPointArray_deformingMesh,OpenMaya.MSpace.kWorld) 


        # Creating a Mesh Intersector
        mMeshIntersector_collidingMesh = OpenMaya.MMeshIntersector()
        mMeshIntersector_collidingMesh.create(collisionMesh,collisionMeshMatrix)
        
        OpenMaya.MObject(collisionMesh)
        
        newPosition = OpenMaya.MPointArray()
        while( not geoIterator.isDone() ):

            pointNormal = OpenMaya.MVector()
            mFloatArray_temp = OpenMaya.MFloatArray()
            mFnCollidingMesh.getVertexNormal(geoIterator.index(), pointNormal , OpenMaya.MSpace.kObject)
            
            # define an intersection ray from the mesh that should be deformed
            raySource = OpenMaya.MFloatPoint(mPointArray_deformingMesh[geoIterator.index()].x , mPointArray_deformingMesh[geoIterator.index()].y , mPointArray_deformingMesh[geoIterator.index()].z )
            mPoint_sourcePoint = OpenMaya.MPoint(mPointArray_deformingMesh[geoIterator.index()] )
            rayDirection = OpenMaya.MFloatVector(pointNormal)
            point = OpenMaya.MPoint(mPoint_sourcePoint)
            
            # MeshFn.allIntersections variables
            faceIds = None
            triIds = None
            idsSorted = True
            space = OpenMaya.MSpace.kWorld
            maxParam = 3
            tolerance = 1e-9
            testBothDirs = True
            accelParams = None
            sortHits = True
            hitPoints1 = OpenMaya.MFloatPointArray()
            hitRayParams = OpenMaya.MFloatArray(mFloatArray_temp)
            hitFaces = None
            hitTriangles = None
            hitBary1s = None
            hitBary2s = None
            gotHit = False
            gotHit = mFnCollidingMesh.allIntersections( raySource,rayDirection, faceIds, triIds, idsSorted, space, maxParam, testBothDirs, accelParams,sortHits, hitPoints1, hitRayParams, hitFaces, hitTriangles, hitBary1s, hitBary2s )
            #print gotHit
            newPosition = OpenMaya.MPoint()
            if (gotHit):
                #mPoint_sourcePoint = copy.copy(geoIterator.position() )                
                mPointOnMesh_closestPoint = OpenMaya.MPointOnMesh()          
                try:
                    mMeshIntersector_collidingMesh.getClosestPoint(geoIterator.position(),mPointOnMesh_closestPoint)
                    #mMeshIntersector_collidingMesh.getClosestPoint(mPointArray_deformingMesh[geoIterator.index()],mPointOnMesh_closestPoint)
                except:
                    print sys.exc_info()
                    return OpenMaya.kUnknownParameter
                mPoint_closestPoint = OpenMaya.MPoint(mPointOnMesh_closestPoint.getPoint().x,mPointOnMesh_closestPoint.getPoint().y,mPointOnMesh_closestPoint.getPoint().z)    

                worldPositionOfClosestPoint = mPoint_closestPoint * collisionMeshMatrix
                #mPointArray_deformingMesh[geoIterator.index()].x = mPointArray_deformingMesh[geoIterator.index()].x + (worldPositionOfClosestPoint.x - mPointArray_deformingMesh[geoIterator.index()].x )
                #mPointArray_deformingMesh[geoIterator.index()].y = mPointArray_deformingMesh[geoIterator.index()].y + (worldPositionOfClosestPoint.y - mPointArray_deformingMesh[geoIterator.index()].y )
                #mPointArray_deformingMesh[geoIterator.index()].z = mPointArray_deformingMesh[geoIterator.index()].z + (worldPositionOfClosestPoint.z - mPointArray_deformingMesh[geoIterator.index()].z )
                
                newPosition.x =  geoIterator.position().x + (worldPositionOfClosestPoint.x - geoIterator.position().x )
                newPosition.y =  geoIterator.position().y + (worldPositionOfClosestPoint.y - geoIterator.position().y )
                newPosition.z =  geoIterator.position().z + (worldPositionOfClosestPoint.z - geoIterator.position().z )

                
                geoIterator.setPosition( newPosition)
            geoIterator.next()
        #geoIterator.setAllPositions(mPointArray_deformingMesh) 
        #mFnDeformingMesh.setPoints(mPointArray_deformingMesh,OpenMaya.MSpace.kWorld)
                                                  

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

   
    RippleCollision.collideMatrix = mFnMatrixAttr.create("collideMatrix","collideMat",OpenMaya.MFnMatrixData.kMatrix)
    mFnMatrixAttr.setHidden(0)
    
    RippleCollision.collisionMesh = mFnTypedAttr.create("collisionMesh","collMesh",OpenMaya.MFnData.kMesh)
 
    ''' 
    RippleCollision.colliderBBoxX = mFnAttr.create( "colliderBBoxX", "cbbX", OpenMaya.MFnNumericData.kDouble, 0.0 )
    RippleCollision.colliderBBoxY = mFnAttr.create( "colliderBBoxY", "cbbY", OpenMaya.MFnNumericData.kDouble, 0.0 )
    RippleCollision.colliderBBoxZ = mFnAttr.create( "colliderBBoxZ", "cbbZ", OpenMaya.MFnNumericData.kDouble, 0.0 ) 
 
    cAttr = OpenMaya.MFnCompoundAttribute()
    RippleCollision.deformingBBox = cAttr.create( "colliderBBoxSize", "cbb")
    cAttr.addChild(RippleCollision.colliderBBoxX)
    cAttr.addChild(RippleCollision.colliderBBoxY)
    cAttr.addChild(RippleCollision.colliderBBoxZ)
    '''
    RippleCollision.addAttribute(RippleCollision.collideMatrix)
    RippleCollision.addAttribute(RippleCollision.collisionMesh)   
    #RippleCollision.addAttribute(RippleCollision.deformingBBox)   

    
    
    outputGeom = OpenMayaMPx.cvar.MPxDeformerNode_outputGeom
    RippleCollision.attributeAffects(RippleCollision.collideMatrix,outputGeom)  
    RippleCollision.attributeAffects(RippleCollision.collisionMesh,outputGeom)
    #RippleCollision.attributeAffects(RippleCollision.deformingBBox,outputGeom) 

    
    
    
     
    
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




