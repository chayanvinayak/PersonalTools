import math, sys, array, copy
import maya.OpenMaya as OpenMaya
import maya.OpenMayaAnim as OpenMayaAnim
import maya.OpenMayaMPx as OpenMayaMPx
from maya.mel import eval as meval

kPluginNodeTypeName = "jlCollisionDeformer"

jlCollisionDeformerId = OpenMaya.MTypeId(0x0010A52B)

# Node definition
class jlCollisionDeformer(OpenMayaMPx.MPxDeformerNode):
    # class variables
    mmAccelParams = OpenMaya.MMeshIsectAccelParams()
    intersector = OpenMaya.MMeshIntersector()
    newpoints = OpenMaya.MFloatPointArray()
    firsttime = 1
    maxdist = 0
    baseColliderPoints = OpenMaya.MFloatPointArray()
    
    def __init__(self):
        OpenMayaMPx.MPxDeformerNode.__init__(self)
    
    def compute(self,plug,dataBlock):
        # variable definitions
        vector = OpenMaya.MVector()
        normvector = OpenMaya.MVector()
        point = OpenMaya.MPoint()
        
        pointNormal = OpenMaya.MVector()
        colliderPointNormal = OpenMaya.MVector()
        distanceVector = OpenMaya.MVector()
        deformedPoints = OpenMaya.MFloatPointArray()
        deformedPointsIndices = []
        
        pointInfo = OpenMaya.MPointOnMesh() 
        
        emptyFloatArray = OpenMaya.MFloatArray()
        
        inMeshNormal = OpenMaya.MVector()
        connectedPnts = []
        maxDistance = 0
        worldPoint = OpenMaya.MFloatPoint()
        
        previndex = OpenMaya.MScriptUtil().asIntPtr()
        indirPointInfo = OpenMaya.MPointOnMesh() 
        
        # Handles
        
        # deformer handle
        multiIndex = plug.logicalIndex()
        thisNode = self.thisMObject()
        
        nodeFn = OpenMaya.MFnDependencyNode(thisNode)
        
        envelope = OpenMayaMPx.cvar.MPxDeformerNode_envelope
        envelopeHandle = dataBlock.inputValue( envelope )
        envelopeValue = envelopeHandle.asFloat()
        
        offsetHandle = dataBlock.inputValue( self.offset )
        offsetValue = offsetHandle.asDouble()
        
        bulgeExtendHandle = dataBlock.inputValue( self.bulgeextend )
        bulgeExtendValue = bulgeExtendHandle.asDouble()
        
        # get bulge handle
        bulgeHandle = dataBlock.inputValue( self.bulge )
        bulgeValue = bulgeHandle.asDouble()
        
        bulgeshapeValueUtil = OpenMaya.MScriptUtil()
        bulgeshapeValue = bulgeshapeValueUtil.asFloatPtr()
        
        bulgeshapeHandle = OpenMaya.MRampAttribute(thisNode, self.bulgeshape)
        
        if self.firsttime == 1:
            a1 = OpenMaya.MFloatArray()
            b1 = OpenMaya.MFloatArray()
            c1 = OpenMaya.MIntArray()
            
            a1.append(float(0.0))
            a1.append(float(0.2))
            a1.append(float(1.0))
            
            b1.append(float(0.0))
            b1.append(float(1.0))
            b1.append(float(0.0))
            
            c1.append(OpenMaya.MRampAttribute.kSpline)
            c1.append(OpenMaya.MRampAttribute.kSpline)
            c1.append(OpenMaya.MRampAttribute.kSpline)
            
            bulgeshapeHandle.addEntries(a1,b1,c1)
            
            self.firsttime = 0
        
        sculptHandle = dataBlock.inputValue( self.sculptmode )
        sculptValue = sculptHandle.asShort()
        
        backfaceHandle = dataBlock.inputValue( self.backface )
        backfaceValue = backfaceHandle.asShort()
        
        
        # intput geometry data
        input = OpenMayaMPx.cvar.MPxDeformerNode_input
        hInput = dataBlock.inputArrayValue(input)
        hInput.jumpToArrayElement(multiIndex)
        
        inputGeom = OpenMayaMPx.cvar.MPxDeformerNode_inputGeom
        groupId = OpenMayaMPx.cvar.MPxDeformerNode_groupId
        
        hInputElement = hInput.inputValue()
        hInputGeom = hInputElement.child(inputGeom)
        
        inMesh = hInputGeom.asMesh()
        inMeshFn = OpenMaya.MFnMesh(inMesh)
        
        inPoints = OpenMaya.MFloatPointArray()
        colliderPoints = OpenMaya.MFloatPointArray()
        inMeshFn.getPoints(inPoints, OpenMaya.MSpace.kWorld)
        
        # output geometry data
        hOutput = dataBlock.outputValue(plug)
        hOutput.copy(hInputGeom)
        
        outMesh = hInputGeom.asMesh()
        outMeshFn = OpenMaya.MFnMesh(outMesh)
        
        # collider vertexlists
        pcounts = OpenMaya.MIntArray()
        pconnect = OpenMaya.MIntArray()
        
        # collider handles
        colliderHandle = dataBlock.inputValue( self.collider )
        try:
            colliderObject = colliderHandle.asMesh()
            colliderFn = OpenMaya.MFnMesh(colliderObject)
            colliderIter = OpenMaya.MItMeshVertex ( colliderHandle.asMesh() )
            polycount = colliderFn.numPolygons()
            colliderFn.getVertices(pcounts, pconnect)
            colliderFn.getPoints(colliderPoints, OpenMaya.MSpace.kObject)
        except:
            #print "can't get collidermesh. check connection to deformer node!"
            pass
        
        vertexcount = inPoints.length()
        
        dataCreator = OpenMaya.MFnMeshData() 
        newColliderData = OpenMaya.MObject(dataCreator.create())
        
        colliderMatrixHandle = dataBlock.inputValue( self.colliderMatrix )
        colliderMatrixValue = floatMMatrixToMMatrix_(colliderMatrixHandle.asFloatMatrix())
        
        # get collider boundingbox for threshold
        colliderBBSizeHandle = dataBlock.inputValue( self.colliderBBoxSize )
        colliderBBSizeValue = colliderBBSizeHandle.asDouble3()
        colliderBBVector = OpenMaya.MVector(colliderBBSizeValue[0], colliderBBSizeValue[1], colliderBBSizeValue[2])
        colliderBBSize = colliderBBVector.length()
        thresholdValue = colliderBBSize*2
        
        newColliderPoints = OpenMaya.MFloatPointArray()
        
        
        # do the deformation
        if envelopeValue != 0:
            
            # check the offset value
            if offsetValue != 0:
                baseColliderPoints = copy.copy(colliderPoints) 
                
                newColliderPoints.clear()
                for i in range(colliderPoints.length()):
                    
                    colliderFn.getVertexNormal(i, colliderPointNormal , OpenMaya.MSpace.kObject)
                    # newColliderPoint = OpenMaya.MFloatPoint(self.baseColliderPoints[i].x+colliderPointNormal.x*offsetValue, self.baseColliderPoints[i].y+colliderPointNormal.y*offsetValue, self.baseColliderPoints[i].z+colliderPointNormal.z*offsetValue)
                    newColliderPoint = OpenMaya.MFloatPoint(colliderPoints[i].x+colliderPointNormal.x*offsetValue, colliderPoints[i].y+colliderPointNormal.y*offsetValue, colliderPoints[i].z+colliderPointNormal.z*offsetValue)
                    newColliderPoints.append(newColliderPoint)
                
                
                try:
                    colliderFn.createInPlace(colliderPoints.length(), polycount,newColliderPoints,pcounts,pconnect)
                except:
                    #print "Can't create offset copy"
                    pass
            
            # create a MMeshintersector instance and define neccessary variables
            try:
                self.intersector.create( colliderObject, colliderMatrixValue)
                self.mmAccelParams = colliderFn.autoUniformGridParams()
            except:
                #print "Can't create intersector"
                pass
            

            checkCollision = 0
            maxDeformation = 0.0
            
            # get deformer weights
            
            
            # direct collision deformation:
            for k in range(inPoints.length()):
                inMeshFn.getVertexNormal(k, pointNormal , OpenMaya.MSpace.kWorld)
                
                # define an intersection ray from the mesh that should be deformed
                raySource = OpenMaya.MFloatPoint(inPoints[k].x , inPoints[k].y , inPoints[k].z )
                rayDirection = OpenMaya.MFloatVector(pointNormal)
                
                point = OpenMaya.MPoint(inPoints[k])
                
                # MeshFn.allIntersections variables
                faceIds = None
                triIds = None
                idsSorted = True
                space = OpenMaya.MSpace.kWorld
                maxParam = thresholdValue
                tolerance = 1e-9
                
                # testBothDirs = False
                testBothDirs = True
                accelParams = self.mmAccelParams
                sortHits = True
                hitPoints1 = OpenMaya.MFloatPointArray()
                hitRayParams = OpenMaya.MFloatArray(emptyFloatArray)
                hitFaces = None
                hitTriangles = None
                hitBary1s = None
                hitBary2s = None
                
                try:
                    gotHit = colliderFn.allIntersections( raySource,rayDirection, faceIds, triIds, idsSorted, space, maxParam, testBothDirs, accelParams,sortHits, hitPoints1, hitRayParams, hitFaces, hitTriangles, hitBary1s, hitBary2s )
                except:
                    break
                
                if gotHit == True:                       
                    checkCollision = checkCollision+1
                    self.intersector.getClosestPoint( point, pointInfo)
                    
                    closePoint = OpenMaya.MPoint( pointInfo.getPoint() )
                    closePointNormal = OpenMaya.MFloatVector( pointInfo.getNormal() )                    
                    offsetVector = OpenMaya.MVector(closePointNormal.x,closePointNormal.y,closePointNormal.z)
                    
                    worldPoint = closePoint
                    worldPoint = worldPoint * colliderMatrixValue
                    
                    weight = self.weightValue( dataBlock, multiIndex,k)
                    
                    inPoints[k].x += (worldPoint.x - inPoints[k].x ) *envelopeValue*weight
                    inPoints[k].y += (worldPoint.y - inPoints[k].y ) *envelopeValue*weight
                    inPoints[k].z += (worldPoint.z - inPoints[k].z ) *envelopeValue*weight
           
            inMeshFn.setPoints(inPoints, OpenMaya.MSpace.kWorld)
            dataBlock.setClean(self.outputGeom)
            
            
def floatMMatrixToMMatrix_(fm):
    mat = OpenMaya.MMatrix()
    OpenMaya.MScriptUtil.createMatrixFromList ([
        fm(0,0),fm(0, 1),fm(0, 2),fm(0, 3),
        fm(1,0),fm(1, 1),fm(1, 2),fm(1, 3),
        fm(2,0),fm(2, 1),fm(2, 2),fm(2, 3),
        fm(3,0),fm(3, 1),fm(3, 2),fm(3, 3)], mat)
    return mat

def nodeCreator():
    return OpenMayaMPx.asMPxPtr( jlCollisionDeformer() )

# initializer
def nodeInitializer():
    gAttr = OpenMaya.MFnGenericAttribute()
    
    jlCollisionDeformer.collider = gAttr.create( "collider", "coll")
    gAttr.addDataAccept( OpenMaya.MFnData.kMesh )
    gAttr.setHidden(True)
    
    
    nAttr = OpenMaya.MFnNumericAttribute()
    
    jlCollisionDeformer.bulgeextend = nAttr.create( "bulgeextend", "bex", OpenMaya.MFnNumericData.kDouble, 0.0)
    nAttr.setKeyable(True)
    nAttr.setStorable(True)
    nAttr.setSoftMin(0)
    nAttr.setSoftMax(10)
    
    jlCollisionDeformer.bulge = nAttr.create( "bulge", "blg", OpenMaya.MFnNumericData.kDouble, 1.0)
    nAttr.setKeyable(True)
    nAttr.setStorable(True)
    nAttr.setSoftMin(0)
    nAttr.setSoftMax(10)
    
    jlCollisionDeformer.offset = nAttr.create( "offset", "off", OpenMaya.MFnNumericData.kDouble, 0.0)
    nAttr.setKeyable(True)
    nAttr.setStorable(True)
    nAttr.setSoftMin(0)
    nAttr.setSoftMax(1)
    
    jlCollisionDeformer.colliderBBoxX = nAttr.create( "colliderBBoxX", "cbbX", OpenMaya.MFnNumericData.kDouble, 0.0 )
    jlCollisionDeformer.colliderBBoxY = nAttr.create( "colliderBBoxY", "cbbY", OpenMaya.MFnNumericData.kDouble, 0.0 )
    jlCollisionDeformer.colliderBBoxZ = nAttr.create( "colliderBBoxZ", "cbbZ", OpenMaya.MFnNumericData.kDouble, 0.0 )
    
    cAttr = OpenMaya.MFnCompoundAttribute()
    jlCollisionDeformer.colliderBBoxSize = cAttr.create( "colliderBBoxSize", "cbb")
    
    cAttr.addChild(jlCollisionDeformer.colliderBBoxX)
    cAttr.addChild(jlCollisionDeformer.colliderBBoxY)
    cAttr.addChild(jlCollisionDeformer.colliderBBoxZ)
    
    mAttr = OpenMaya.MFnMatrixAttribute()
    
    jlCollisionDeformer.colliderMatrix = mAttr.create("colliderMatrix", "collMatr", OpenMaya.MFnNumericData.kFloat )
    mAttr.setHidden(True)
    
    rAttr = OpenMaya.MRampAttribute()
    
    jlCollisionDeformer.bulgeshape = rAttr.createCurveRamp("bulgeshape", "blgshp")
    
    eAttr = OpenMaya.MFnEnumAttribute()
    
    jlCollisionDeformer.backface = eAttr.create("backface_culling", "bkcul", 0)
    eAttr.addField("off", 0);
    eAttr.addField("on", 1);
    eAttr.setHidden(False);
    eAttr.setKeyable(True);
    eAttr.setStorable(True); 
    
    jlCollisionDeformer.sculptmode = eAttr.create("sculpt_mode", "snmd", 0)
    eAttr.addField("off", 0);
    eAttr.addField("on", 1);
    eAttr.setHidden(False);
    eAttr.setKeyable(True);
    eAttr.setStorable(True); 
    
    
    # add attribute
    try:
        jlCollisionDeformer.addAttribute( jlCollisionDeformer.collider )
        jlCollisionDeformer.addAttribute( jlCollisionDeformer.bulge )
        jlCollisionDeformer.addAttribute( jlCollisionDeformer.bulgeextend )
        jlCollisionDeformer.addAttribute( jlCollisionDeformer.colliderMatrix )
        jlCollisionDeformer.addAttribute( jlCollisionDeformer.backface )
        jlCollisionDeformer.addAttribute( jlCollisionDeformer.sculptmode )
        jlCollisionDeformer.addAttribute( jlCollisionDeformer.bulgeshape )
        jlCollisionDeformer.addAttribute( jlCollisionDeformer.offset )
        jlCollisionDeformer.addAttribute( jlCollisionDeformer.colliderBBoxSize )
        outputGeom = OpenMayaMPx.cvar.MPxDeformerNode_outputGeom
        jlCollisionDeformer.attributeAffects( jlCollisionDeformer.collider, outputGeom )
        jlCollisionDeformer.attributeAffects( jlCollisionDeformer.offset, outputGeom )
        jlCollisionDeformer.attributeAffects( jlCollisionDeformer.colliderBBoxSize, outputGeom )
        jlCollisionDeformer.attributeAffects( jlCollisionDeformer.bulge, outputGeom )
        jlCollisionDeformer.attributeAffects( jlCollisionDeformer.bulgeextend, outputGeom )
        jlCollisionDeformer.attributeAffects( jlCollisionDeformer.colliderMatrix, outputGeom )
        jlCollisionDeformer.attributeAffects( jlCollisionDeformer.backface, outputGeom  )
        jlCollisionDeformer.attributeAffects( jlCollisionDeformer.sculptmode, outputGeom  )
        jlCollisionDeformer.attributeAffects( jlCollisionDeformer.bulgeshape, outputGeom  )
    except:
        sys.stderr.write( "Failed to create attributes of %s node\n" % kPluginNodeTypeName )
    

# initialize the script plug-in
def initializePlugin(mobject):
    mplugin = OpenMayaMPx.MFnPlugin(mobject, "Jan Lachauer", "0.9.4.0")
    try:
        mplugin.registerNode( kPluginNodeTypeName, jlCollisionDeformerId, nodeCreator, nodeInitializer, OpenMayaMPx.MPxNode.kDeformerNode )
    except:
        sys.stderr.write( "Failed to register node: %s\n" % kPluginNodeTypeName )

# uninitialize the script plug-in
def uninitializePlugin(mobject):
    mplugin = OpenMayaMPx.MFnPlugin(mobject)
    try:
        mplugin.deregisterNode( jlCollisionDeformerId )
    except:
        sys.stderr.write( "Failed to unregister node: %s\n" % kPluginNodeTypeName )



mel = '''
global proc jlCollisionDeformer()
{
    string $sel[] = `ls -sl -tr`;
    if (size($sel)==2)
    {
        string $collider = $sel[0];
        string $target = $sel[1];
        string $collidershape[] = `listRelatives -s $collider`;
        string $collisiondeformer[] = `deformer -typ "jlCollisionDeformer" -n "collisionDeformer" $target`;
        connectAttr -f ($collidershape[0]+".worldMesh[0]") ($collisiondeformer[0]+".collider");
        connectAttr -f ($collider+".matrix") ($collisiondeformer[0]+".colliderMatrix");
        connectAttr -f ($collider+".boundingBox.boundingBoxSize") ($collisiondeformer[0]+".colliderBBoxSize");
    }
    else
    {
        error "please select two meshes: first the collider mesh then the mesh that should be deformed.";
    }
}


    global proc AEjlCollisionDeformerNew( string $attributeName1, string $attributeName2) {
        checkBoxGrp -numberOfCheckBoxes 1 -label "Backface Culling" culling;
        checkBoxGrp -numberOfCheckBoxes 1 -label "Sculpt Mode" sculpt;
        
        connectControl -index 2 culling ($attributeName1);
        connectControl -index 2 sculpt ($attributeName2);
    }

    global proc AEjlCollisionDeformerReplace( string $attributeName1, string $attributeName2) {
        connectControl -index 2 culling ($attributeName1);
        connectControl -index 2 sculpt ($attributeName2);
    }

    global proc AEjlCollisionDeformerTemplate( string $nodeName )
    {
        // the following controls will be in a scrollable layout
        editorTemplate -beginScrollLayout;

            // add a bunch of common properties
            editorTemplate -beginLayout "Collision Deformer Attributes" -collapse 0;
                editorTemplate -callCustom "AEjlCollisionDeformerNew" "AEjlCollisionDeformerReplace" "backface_culling" "sculpt_mode";
                editorTemplate -addSeparator;
                editorTemplate -addControl  "bulge" ;
                editorTemplate -addControl  "bulgeextend" ;
                editorTemplate -addControl  "offset" ;
                editorTemplate -addControl  "envelope" ;
                AEaddRampControl "bulgeshape" ;
                
            editorTemplate -endLayout;

            // include/call base class/node attributes
            AEdependNodeTemplate $nodeName;

            // add any extra attributes that have been added
            editorTemplate -addExtraControls;

        editorTemplate -endScrollLayout;
    }
'''
meval( mel )
