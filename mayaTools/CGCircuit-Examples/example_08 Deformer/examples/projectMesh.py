import sys
 
import maya.OpenMaya as OpenMaya
import maya.OpenMayaMPx as OpenMayaMPx
 
kPluginNodeTypeName = "projectMesh"
 
kPluginNodeId = OpenMaya.MTypeId( 0x80000 )
 
# Node definition
class projectMeshNode( OpenMayaMPx.MPxNode ) :
 
	# constructor
	def __init__( self ) :
 
		OpenMayaMPx.MPxNode.__init__( self )
 
 
	def compute( self, plug, data ) :

		if plug == self.outputMesh:

			# get the inputMeshTarget (return MDataHandle)
			inMeshSrcHandle = data.inputValue( self.inputMeshSrc )
			inMeshTargetHandle = data.inputValue( self.inputMeshTarget )
			
			#we check the API type we've got here (we need kMesh)
			if inMeshSrcHandle.type() == OpenMaya.MFnData.kMesh and inMeshTargetHandle.type() == OpenMaya.MFnData.kMesh :

				# return a MObject
				meshSrc = inMeshSrcHandle.asMesh()
				meshTarget = inMeshTargetHandle.asMesh()
				
				# get the MFnMesh of the twice attr
				mFnMeshSrc = OpenMaya.MFnMesh( meshSrc )
				mFnMeshTarget = OpenMaya.MFnMesh( meshTarget )
				
				outMeshMPointArray = OpenMaya.MPointArray()	# create an array of vertex wich will contain the outputMesh vertex
				mFnMeshSrc.getPoints(outMeshMPointArray)	# get the point in the space
				
				# get MDagPath of the MMesh to get the matrix and multiply vertex to it. If I don't do that, all combined mesh will go to the origin
				inMeshSrcMDagPath = mFnMeshSrc.dagPath()	# return MDagPath object
				inMeshSrcInclusiveMMatrix = inMeshSrcMDagPath.inclusiveMatrix()	# return MMatrix
				
				for i in range( outMeshMPointArray.length() ) :
					
					inMeshMPointTmp = outMeshMPointArray[i] * inMeshSrcInclusiveMMatrix	# the MPoint of the meshSrc in the worldspace
					
					raySource = OpenMaya.MFloatPoint( inMeshMPointTmp.x, inMeshMPointTmp.y, inMeshMPointTmp.z )
					
					rayDirection = OpenMaya.MVector()
					mFnMeshSrc.getVertexNormal( i, False, rayDirection)
					rayDirection *= inMeshSrcInclusiveMMatrix
					rayDirection = OpenMaya.MFloatVector(rayDirection.x, rayDirection.y, rayDirection.z)
					
					hitPoint = OpenMaya.MFloatPoint()
					
					# rest of the args
					hitFacePtr = OpenMaya.MScriptUtil().asIntPtr()
					idsSorted    = False
					testBothDirections = False
					faceIds      = None
					triIds       = None
					accelParams  = None
					hitRayParam  = None
					hitTriangle  = None
					hitBary1     = None
					hitBary2     = None
					maxParamPtr  = 99999999
					
					# http://zoomy.net/2009/07/31/fastidious-python-shrub/
					hit = mFnMeshTarget.closestIntersection(raySource,
										rayDirection,
										faceIds,
										triIds,
										idsSorted,
										OpenMaya.MSpace.kWorld,
										maxParamPtr,
										testBothDirections,
										accelParams,
										hitPoint,
										hitRayParam,
										hitFacePtr,
										hitTriangle,
										hitBary1,
										hitBary2)
										
					if hit :
						inMeshMPointTmp = OpenMaya.MPoint( hitPoint.x, hitPoint.y, hitPoint.z )
						
						outMeshMPointArray.set( inMeshMPointTmp, i )
						
				# create a mesh that we will feed!
				newDataCreator = OpenMaya.MFnMeshData()
				newOutputData = newDataCreator.create()	# Return MObject
				
				
				outMeshNumVtx = mFnMeshSrc.numVertices()	# outputMesh will have the same number of vtx and polygons
				outMeshNumPolygons = mFnMeshSrc.numPolygons()
				
				# create two array and feed them
				outMeshPolygonCountArray = OpenMaya.MIntArray()
				outMeshVtxArray = OpenMaya.MIntArray()
				mFnMeshSrc.getVertices(outMeshPolygonCountArray, outMeshVtxArray)
					
				meshFS = OpenMaya.MFnMesh()
				meshFS.create(outMeshNumVtx, outMeshNumPolygons, outMeshMPointArray, outMeshPolygonCountArray, outMeshVtxArray, newOutputData)
				
				# Store them on the output plugs
				outputMeshHandle = data.outputValue( self.outputMesh )
				outputMeshHandle.setMObject( newOutputData )
				
				# tell to the dependency graph the connection is clean
				data.setClean( plug )
			
			else:
				return OpenMaya.MStatus.kInvalidParameter
			
		else:
			return OpenMaya.MStatus.kUnknownParameter
			
		return OpenMaya.MStatus.kSuccess
 
 
# creator
def nodeCreator():
	return OpenMayaMPx.asMPxPtr( projectMeshNode() )
 
# initializer
def nodeInitializer() :
	typedAttr = OpenMaya.MFnTypedAttribute()
 
	# Setup the input attributes
	projectMeshNode.inputMeshSrc = typedAttr.create( "inputMeshSrc", "inMeshSrc", OpenMaya.MFnData.kMesh )
	typedAttr.setReadable(False)
 
	projectMeshNode.inputMeshTarget = typedAttr.create( "inputMeshTarget", "inMeshTrg", OpenMaya.MFnData.kMesh )
	typedAttr.setReadable(False)
 
	# Setup the output attributes
	projectMeshNode.outputMesh = typedAttr.create( "outputMesh", "outMesh", OpenMaya.MFnData.kMesh )
	typedAttr.setWritable(False)
	typedAttr.setStorable(False)
 
	# Add the attributes to the node
	projectMeshNode.addAttribute( projectMeshNode.inputMeshSrc )
	projectMeshNode.addAttribute( projectMeshNode.inputMeshTarget )
	projectMeshNode.addAttribute( projectMeshNode.outputMesh )
 
	# Set the attribute dependencies
	projectMeshNode.attributeAffects( projectMeshNode.inputMeshSrc, projectMeshNode.outputMesh )
	projectMeshNode.attributeAffects( projectMeshNode.inputMeshTarget, projectMeshNode.outputMesh )
 
 
 
# initialize the script plug-in
def initializePlugin( mobject ) :
	mplugin = OpenMayaMPx.MFnPlugin( mobject )
	try:
		mplugin.registerNode( kPluginNodeTypeName, kPluginNodeId, nodeCreator, nodeInitializer )
	except:
		sys.stderr.write( "Failed to register node: %s\n" % kPluginNodeTypeName )
		raise
 
 
# uninitialize the script plug-in
def uninitializePlugin( mobject ):
	mplugin = OpenMayaMPx.MFnPlugin( mobject )
	try:
		mplugin.deregisterNode( kPluginNodeId )
	except:
		sys.stderr.write( "Failed to unregister node: %s\n" % kPluginNodeTypeName )
		raise