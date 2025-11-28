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
from maya.mel import eval

nodeName = "RippleCollision"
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
    mObj_Matrix = OpenMaya.MObject()
    tolerance = OpenMaya.MObject()
    bulge = OpenMaya.MObject()
    bulgeWave = OpenMaya.MObject()
    backCulling = OpenMaya.MObject()
    
    splineCurve = OpenMaya.MRampAttribute()
    
    eval('''global proc AErpRampNodeTemplate( string $nodeName ){
        AEswatchDisplay  $nodeName;
        editorTemplate -beginScrollLayout;
            editorTemplate -beginLayout "RippleCollision Spline Ramp" -collapse 0;                 
                AEaddRampControl ($nodeName+".bulgeCurve");     
            editorTemplate -endLayout;             
            AEdependNodeTemplate $nodeName;     
        editorTemplate -addExtraControls;
        editorTemplate -endScrollLayout;}'''
        )

    def __init__(self):
        OpenMayaMPx.MPxDeformerNode.__init__(self)

    def deform(self,dataBlock,geoIterator,matrix,geometryIndex):    

        # 1. Grabbing values from datablock ---------------------------------------------------------
        input = OpenMayaMPx.cvar.MPxDeformerNode_input
        inputGeom = OpenMayaMPx.cvar.MPxDeformerNode_inputGeom
        
        dataHandleInputArray = dataBlock.inputArrayValue(input)
        dataHandleInputArray.jumpToElement(geometryIndex)
        dataHandleInputElement = dataHandleInputArray.inputValue()         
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
        dataHandlecollisionMesh = dataBlock.inputValue(RippleCollision.collisionMesh)
        collisionMesh = dataHandlecollisionMesh.asMesh()

        # Tolerance Attribute
        dataHandleToleranceValue = dataBlock.inputValue(RippleCollision.tolerance)
        toleranceValue = dataHandleToleranceValue.asFloat()
        
        # Bulge Attribute
        dataHandleBulgeValue = dataBlock.inputValue(RippleCollision.bulge)
        bulgeValue = dataHandleBulgeValue.asFloat()        

        # Bulge Wave Attribute
        dataHandleBulgeWaveValue = dataBlock.inputValue(RippleCollision.bulgeWave)
        bulgeWaveValue = dataHandleBulgeWaveValue.asFloat()    

        
        # BackCulling Attribute
        dataHandleBackCullingValue = dataBlock.inputValue(RippleCollision.backCulling)
        backCullingValue = dataHandleBackCullingValue.asBool()
               
        # Matrix Attribute
        dataHandleMatrixValue = dataBlock.inputValue(RippleCollision.mObj_Matrix)
        MatrixValue = dataHandleMatrixValue.asMatrix()
        
        '''
        Read translation-X value from the Matrix of the locator.
                 As locator Matrix is connected to mObj_Matrix, we can read mObj_Matrix 
                 to get translation,rotation and scale value of locator.
         - using MTransformationMatrix()
        '''
        mtransMatrix = OpenMaya.MTransformationMatrix(MatrixValue)
        translationValue = mtransMatrix.getTranslation(OpenMaya.MSpace.kObject)
        
        # Reading MRampAttribute
        dataHandleSplineCurve = dataBlock.inputValue(RippleCollision.splineCurve) 
        splineCurveValue = dataHandleSplineCurve.asInt()
        bulgeshapeHandle = OpenMaya.MRampAttribute(self.thisMObject(), RippleCollision.splineCurve)
        
        # ------------------------------------------------------------------------------------------        
        if collisionMesh.apiTypeStr() == "kInvalid":
            return OpenMaya.kUnknownParameter#"kInvalidParameter"


              
        mFnDeformingMesh = OpenMaya.MFnMesh(inMesh)
        mFnCollidingMesh = OpenMaya.MFnMesh(collisionMesh)
        
        # Reading vertex positions of deforming Mesh 
        mPointArray_deformingMesh = OpenMaya.MPointArray() 
        mFnDeformingMesh.getPoints(mPointArray_deformingMesh,OpenMaya.MSpace.kWorld) 
        
        # Reading normals of deforming Mesh 
        mFloatVectorArray_deformingMeshNormals = OpenMaya.MFloatVectorArray()
        mFnDeformingMesh.getVertexNormals( False, mFloatVectorArray_deformingMeshNormals, OpenMaya.MSpace.kObject )   
        
    
        # Create inclusive matrix for object to world space conversion.        
        mDagPath_deforming = mFnDeformingMesh.dagPath()
        mDagPath_colliding = mFnCollidingMesh.dagPath()       
        inclusiveMatrix_colliding = mDagPath_colliding.inclusiveMatrix()
        inclusiveMatrix_deforming = mDagPath_deforming.inclusiveMatrix()

        # Creating Mesh intersector : providing the inclusive matrix of colliding mesh is important here
        # otherwise closest point is not calculated correctly.
        mMeshIntersector_collidingMesh = OpenMaya.MMeshIntersector()
        mMeshIntersector_collidingMesh.create(collisionMesh,inclusiveMatrix_colliding)
        
        # Get World Bounding Box
        bBox = self.getWorldBoundingBox(inMesh)

        while( not geoIterator.isDone() ):

            pointNormal = OpenMaya.MVector()
            mFloatArray_temp = OpenMaya.MFloatArray()
            mFnDeformingMesh.getVertexNormal(geoIterator.index(), pointNormal , OpenMaya.MSpace.kWorld)
            
            # define an intersection ray from the mesh that should be deformed
            raySource = OpenMaya.MFloatPoint(mPointArray_deformingMesh[geoIterator.index()].x , mPointArray_deformingMesh[geoIterator.index()].y , mPointArray_deformingMesh[geoIterator.index()].z )
            rayDirection = OpenMaya.MFloatVector(pointNormal)

            # MeshFn.allIntersections variables
            maxParam = toleranceValue
            testBothDirs = backCullingValue    
    
            space = OpenMaya.MSpace.kWorld
            tolerance = 1e-9
            sortHits = True
            hitPoints = OpenMaya.MFloatPointArray()
            hitRayParams = OpenMaya.MFloatArray(mFloatArray_temp)        
            faceIds = None
            triIds = None
            idsSorted = True
            hitFaces = None
            hitTriangles = None
            hitBary1s = None
            hitBary2s = None
            accelParams = None

            gotHit = mFnCollidingMesh.allIntersections( raySource,rayDirection, faceIds, triIds, idsSorted, space, maxParam, testBothDirs, accelParams,sortHits, hitPoints, hitRayParams, hitFaces, hitTriangles, hitBary1s, hitBary2s )
            if (gotHit): 
                # If a vertex is hitting / colliding : then snap it to the vertices of 

                # 2. Find closest point on colliding mesh to a point in deforming mesh               
                mPointOnMesh_closestPoint_objSpace = OpenMaya.MPointOnMesh()         
                mMeshIntersector_collidingMesh.getClosestPoint(mPointArray_deformingMesh[geoIterator.index()],mPointOnMesh_closestPoint_objSpace)
                mPoint_closestPoint_objSpace = OpenMaya.MPoint(mPointOnMesh_closestPoint_objSpace.getPoint().x,mPointOnMesh_closestPoint_objSpace.getPoint().y,mPointOnMesh_closestPoint_objSpace.getPoint().z)                  
                      
                
                # 3. Closest point found is the object-space position of the colliding mesh
                # Now we will convert the object-space position of colliding mesh to the world-space position.
                #    so that when we move the colliding mesh in the space,accurate position can be found   
                
                # worldSpacePosition = objectSpacePosition * inclusiveMatrix               
                mPoint_closestPoint_worldSpace = mPoint_closestPoint_objSpace * inclusiveMatrix_colliding 
              
              
              
                # Clamp the closest point with in the limits of bounding box of deforming mesh
                #mPoint_closestPoint_worldSpace = self.clampPointInWorldBoundingBox(mPoint_closestPoint_worldSpace, bBox)
                
                
                
                # 4. Snap hit vertices to the closest point position in world space.
                if not self.isOutsideWorldBoundingBox(mPoint_closestPoint_worldSpace, bBox):
                    mPointArray_deformingMesh[geoIterator.index()].x = mPoint_closestPoint_worldSpace.x
                    mPointArray_deformingMesh[geoIterator.index()].y = mPoint_closestPoint_worldSpace.y
                    mPointArray_deformingMesh[geoIterator.index()].z = mPoint_closestPoint_worldSpace.z                    


                # 5. As we have the world space position of the closest point and geoIterator can not set world space position of a vertex
                # We will have to convert the world-space position to the object-space position of deforming mesh.
                # ( geoIterator can only set object space position of the vertex )
                
                
                # objectSpacePosition = worldSpacePosition * inverse(inclusiveMatrix)
                mTransformMatrix_deforming = OpenMaya.MTransformationMatrix(inclusiveMatrix_deforming)
                mTransformMatrix_inverse_deforming = mTransformMatrix_deforming.asMatrixInverse()
                
                objectSpacePoint = mPointArray_deformingMesh[geoIterator.index()] * mTransformMatrix_inverse_deforming
                mPointArray_deformingMesh[geoIterator.index()].x = objectSpacePoint.x
                mPointArray_deformingMesh[geoIterator.index()].y = objectSpacePoint.y
                mPointArray_deformingMesh[geoIterator.index()].z = objectSpacePoint.z

                geoIterator.setPosition(mPointArray_deformingMesh[geoIterator.index()]) 

            else:
                # If vertex is not hitting/colliding : then perform amplitude and displace calculation. 
                pointPosition = geoIterator.position()
                
                # Finding the distance between the current vertex and the center of the colliding mesh. 
                mPoint_position = OpenMaya.MPoint(pointPosition)
                #    - read the translation of the mesh : translation of the object is the center location of the object.
                centerPositionOfColldingMesh = OpenMaya.MTransformationMatrix(inclusiveMatrix_colliding).getTranslation(OpenMaya.MSpace.kWorld)
                mPoint_centerPositionOfColldingMesh = OpenMaya.MPoint(centerPositionOfColldingMesh)
                distance = mPoint_position.distanceTo(mPoint_centerPositionOfColldingMesh)                

                pointPosition.x = pointPosition.x + ( math.sin(geoIterator.index()+ translationValue[0] + displaceValue) * mFloatVectorArray_deformingMeshNormals[geoIterator.index()].x * amplitudeValue * envelopeValue)
                pointPosition.y = pointPosition.y + ( math.sin(geoIterator.index()+ translationValue[0] + displaceValue) * mFloatVectorArray_deformingMeshNormals[geoIterator.index()].y * amplitudeValue * envelopeValue)
                pointPosition.z = pointPosition.z + ( math.sin(geoIterator.index()+ translationValue[0] + displaceValue) * mFloatVectorArray_deformingMeshNormals[geoIterator.index()].z * amplitudeValue * envelopeValue)
                
                pointPosition.x = pointPosition.x + ( math.sin(distance + translationValue[0] + bulgeWaveValue) * mFloatVectorArray_deformingMeshNormals[geoIterator.index()].x * bulgeValue * envelopeValue)
                pointPosition.y = pointPosition.y + ( math.sin(distance + translationValue[0] + bulgeWaveValue) * mFloatVectorArray_deformingMeshNormals[geoIterator.index()].y * bulgeValue * envelopeValue)
                pointPosition.z = pointPosition.z + ( math.sin(distance + translationValue[0] + bulgeWaveValue) * mFloatVectorArray_deformingMeshNormals[geoIterator.index()].z * bulgeValue * envelopeValue)
                
                geoIterator.setPosition(pointPosition)
            geoIterator.next()
        #geoIterator.setAllPositions(mPointArray_deformingMesh ) 
        #mFnDeformingMesh.setPoints(mPointArray_deformingMesh,OpenMaya.MSpace.kWorld)


    def getWorldBoundingBox(self, inMesh):        
        # Create the bounding box object we will populate with the points of the mesh.
        worldBoundingBox = OpenMaya.MBoundingBox()
        mFn_inMesh = OpenMaya.MFnMesh( inMesh )
        mPointArray_inMesh = OpenMaya.MPointArray()
        
        # Get the points of the mesh in its local coordinate space.
        mFn_inMesh.getPoints( mPointArray_inMesh, OpenMaya.MSpace.kWorld )

        for i in range( 0, mPointArray_inMesh.length() ):
            point = mPointArray_inMesh[i]
            worldBoundingBox.expand( point )
        
        # Expand the bounding box according to the scaling factor.
        worldBoundingBox.expand( worldBoundingBox.min()  )
        worldBoundingBox.expand( worldBoundingBox.max() )
        return worldBoundingBox
    
    def clampPointInWorldBoundingBox(self, mPoint, worldBoundingBox):
        # Ensure that the given point is contained within the bounding box's min/max coordinates.
        
        # Define a quick clamping function for internal use within this method body.
        def clamp(pValue, pMin, pMax):
            return max( pMin, min( pValue, pMax ) ) 
        mPoint.x = clamp( mPoint.x, worldBoundingBox.min().x, worldBoundingBox.max().x )
        mPoint.y = clamp( mPoint.y, worldBoundingBox.min().y, worldBoundingBox.max().y )
        mPoint.z = clamp( mPoint.z, worldBoundingBox.min().z, worldBoundingBox.max().z )
        return mPoint
    
    def isOutsideWorldBoundingBox(self, mPoint, worldBoundingBox):
        outSide= False
        if mPoint.x > worldBoundingBox.max().x or mPoint.x < worldBoundingBox.min().x:
            outSide = True
        if mPoint.y > worldBoundingBox.max().y or mPoint.y < worldBoundingBox.min().y:
            outSide = True            
        if mPoint.z > worldBoundingBox.max().z or mPoint.z < worldBoundingBox.min().z:
            outSide = True 
        return outSide            

                                           
        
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
        mStatusConnect = dagModifier.connect(mObjLocator,mObj_WorldAttr,self.thisMObject(),RippleCollision.mObj_Matrix) 
        
        
        
        #OpenMaya.MGlobal.executeCommand("editorTemplate -beginScrollLayout;editorTemplate -beginLayout \"Spline Curve Attributes\" -collapse 0;")
        #OpenMaya.MGlobal.executeCommand("AEaddRampControl( "+ OpenMaya.MFnDependencyNode(self.thisMObject()).name() +" + \".curveRamp\" );")
        #OpenMaya.MGlobal.executeCommand("editorTemplate -endLayout;editorTemplate -addExtraControls;editorTemplate -endScrollLayout;")
        
        
        
        
        return mStatusConnect
   
    
    

    '''
    AccessoryAttribute() function which will return 
    the MObject handle of matrix attribute of deformer node to which "worldMatrix" attribute is attached.
    which in this case is : mObj_Matrix
  
    Matrix attribute's MObject to which Accessory-object's worldMatrix is connected 
    which in this case is : mObj_Matrix
   
    '''  
   
    def accessoryAttribute(self):
        return RippleCollision.mObj_Matrix
    
    
    
        
def deformerCreator():
    nodePtr = OpenMayaMPx.asMPxPtr(RippleCollision())
    return nodePtr

def nodeInitializer():
    mFnNumAttr = OpenMaya.MFnNumericAttribute()
    mFnTypedAttr = OpenMaya.MFnTypedAttribute()
    mFnMatrixAttr = OpenMaya.MFnMatrixAttribute()

    # Amplitude
    RippleCollision.amplitudeValue = mFnNumAttr.create("amplitudeValue", "amplitudeVal", OpenMaya.MFnNumericData.kFloat, 0.0)
    mFnNumAttr.setKeyable(1)
    mFnNumAttr.setMin(0.0) 
    mFnNumAttr.setMax(1.0)
    
    # Displace
    RippleCollision.displace = mFnNumAttr.create("displace", "disp", OpenMaya.MFnNumericData.kFloat, 0.0)
    mFnNumAttr.setKeyable(1)
    mFnNumAttr.setMin(0.0) 
    mFnNumAttr.setMax(10.0)

    # Tolerance
    RippleCollision.tolerance = mFnNumAttr.create("tolerance", "tol", OpenMaya.MFnNumericData.kFloat, 10.0)
    mFnNumAttr.setKeyable(1)
    mFnNumAttr.setMin(0.0) 
    mFnNumAttr.setMax(10.0)  

    # Bulge
    RippleCollision.bulge = mFnNumAttr.create("bulge", "bul", OpenMaya.MFnNumericData.kFloat, 1.0)
    mFnNumAttr.setKeyable(1)
    mFnNumAttr.setMin(0.0) 
    mFnNumAttr.setMax(10.0)   
    
    
    # BulgeWave
    RippleCollision.bulgeWave = mFnNumAttr.create("bulgeWave", "bulW", OpenMaya.MFnNumericData.kFloat, 1.0)
    mFnNumAttr.setKeyable(1)
    mFnNumAttr.setMin(0.0) 
    mFnNumAttr.setMax(10.0)     

    # Backculling
    RippleCollision.backCulling = mFnNumAttr.create("backCulling", "bCul", OpenMaya.MFnNumericData.kBoolean, False)
    mFnNumAttr.setKeyable(1)
    mFnNumAttr.setChannelBox(1)


    # Colliding Mesh
    RippleCollision.collisionMesh = mFnTypedAttr.create("collisionMesh","collMesh",OpenMaya.MFnData.kMesh)


    # Ramp Attribute
    mRampAttr = OpenMaya.MRampAttribute()
    RippleCollision.splineCurve = mRampAttr.createCurveRamp("bulgeCurve", "blgC")





    # Attribute to connect with accessory object
    RippleCollision.mObj_Matrix = mFnMatrixAttr.create("Matrix","mat")
    mFnMatrixAttr.setStorable(0)
    '''
    Making this connectable is very important as we will connecting this attribute with the "worldMatrix" attribute of Accessory Object
    '''
    mFnMatrixAttr.setConnectable(1)

    
    # Connecting the attribute
    RippleCollision.addAttribute(RippleCollision.amplitudeValue)
    RippleCollision.addAttribute(RippleCollision.displace)    
    RippleCollision.addAttribute(RippleCollision.collisionMesh)
    RippleCollision.addAttribute(RippleCollision.tolerance)
    RippleCollision.addAttribute(RippleCollision.bulge)
    RippleCollision.addAttribute(RippleCollision.bulgeWave)
    RippleCollision.addAttribute(RippleCollision.mObj_Matrix)
    RippleCollision.addAttribute(RippleCollision.backCulling) 
    RippleCollision.addAttribute(RippleCollision.splineCurve)   
        
    # Designing Circuitry
    outputGeom = OpenMayaMPx.cvar.MPxDeformerNode_outputGeom
    RippleCollision.attributeAffects(RippleCollision.amplitudeValue, outputGeom)  
    RippleCollision.attributeAffects(RippleCollision.displace, outputGeom)  
    RippleCollision.attributeAffects(RippleCollision.collisionMesh,outputGeom) 
    RippleCollision.attributeAffects(RippleCollision.tolerance,outputGeom)     
    RippleCollision.attributeAffects(RippleCollision.bulge,outputGeom)   
    RippleCollision.attributeAffects(RippleCollision.bulgeWave,outputGeom) 
    RippleCollision.attributeAffects(RippleCollision.mObj_Matrix, outputGeom)
    RippleCollision.attributeAffects(RippleCollision.backCulling, outputGeom)
    RippleCollision.attributeAffects(RippleCollision.splineCurve, outputGeom)    


def initializePlugin(mobject):
    mplugin = OpenMayaMPx.MFnPlugin(mobject,"Chayan Vinayak","1.0")
    print mplugin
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




