import maya.OpenMaya as OpenMaya
import sys


def nameToMObjectName(name):
    selectionList = OpenMaya.MSelectionList()
    try:
        selectionList.add(name)
        node = OpenMaya.MObject()
        selectionList.getDependNode(0, node)
        return node
    except RuntimeError :
        return None

def mObjectNameToDagPath(mObjectName):
    ''' we used terminology MObjectName for MFnDagNode '''
    ''' MObjectName = MFnDagNode                       '''
    dagpath = OpenMaya.MDagPath()  
      
    OpenMaya.MFnDagNode(mObjectName).getPath(dagpath)
    ''' Use this class in conjunction with 
    1. the DAG Iterator (MItDag), 
    2. DAG Node Function Set (MFnDagNode) and 
    3. DAG Path Array class (MDagPathArray) 
    to query and edit the DAG.   '''

    return dagpath

    
def nameToNodePlug(attrName, nodeObject):
    depNodeFn = OpenMaya.MFnDependencyNode(nodeObject)
    attrObject = depNodeFn.attribute(attrName)
    plug = OpenMaya.MPlug(nodeObject, attrObject)
    return plug   

def rayIntersect(raySource, intersectingMesh, direction=(0.0, 1.0, 0.0)):
    #OM.MGlobal.selectByName(intersectingMesh)
    sList = OpenMaya.MSelectionList()
    sList.add(intersectingMesh)
    
    #Assign current selection to the selection list object
    #OM.MGlobal.getActiveSelectionList(sList)
    
    item = OpenMaya.MDagPath()
    sList.getDagPath(0, item)
    item.extendToShape()
    
    fnMesh = OpenMaya.MFnMesh(item)

    raySource = OpenMaya.MFloatPoint(raySource[0], raySource[1], raySource[2], 1.0)
    rayDir = OpenMaya.MFloatVector(direction[0], direction[1], direction[2])
    faceIds = None
    triIds = None
    idsSorted = False
    testBothDirections = False
    worldSpace = OpenMaya.MSpace.kWorld
    maxParam = 999999
    accelParams = None
    sortHits = True
    hitPoints = OpenMaya.MFloatPointArray()
    #hitRayParams = OM.MScriptUtil().asFloatPtr()
    hitRayParams = OpenMaya.MFloatArray()
    hitFaces = OpenMaya.MIntArray()
    hitTris = None
    hitBarys1 = None
    hitBarys2 = None
    tolerance = 0.0001


    #call the function with the parameters detailed above
    hit = fnMesh.allIntersections(raySource, rayDir, faceIds, triIds, idsSorted, worldSpace, maxParam, testBothDirections, accelParams, sortHits, hitPoints, hitRayParams, hitFaces, hitTris, hitBarys1, hitBarys2, tolerance)
    '''
    print "Hit :" + str(hit)
    print "HitPoints :"
    for i in range(0,hitPoints.length()):
        print str(hitPoints[i][0]) + "," + str(hitPoints[i][1]) + "," + str(hitPoints[i][1])
    '''
    #sys.stdout.write( "Hit Faces :" + str(hitFaces))
    return hitFaces,hitPoints,hitRayParams



def mapVertexTofaceandFaceVertex(objName):
	dagNode = nameToMObjectName(objName)
	dagPath = mObjectNameToDagPath(dagNode) 
	mFnMesh = OpenMaya.MFnMesh(dagPath)
	mFnDagNode = OpenMaya.MFnDagNode(dagNode)
	
	
	mColorArray = OpenMaya.MColorArray()
	mFnMesh.getVertexColors(mColorArray)
	

	validVertices = []
	for i in range(0, mColorArray.length()):
		bBox = mFnDagNode.boundingBox()
		if ( i % (bBox.width()+1)):
			validVertices.append(i-1)
	
	''' Find number of Faces in Mesh '''
	mFaceColorArray = OpenMaya.MColorArray()
	mFnMesh.getFaceVertexColors(mFaceColorArray)
	totalFaces = mFaceColorArray.length()/4
	
	faceVertexMap = []
	
	faceNumbers = []
	firstVertex = []
	firstFaceVertex = []
	
	faceVertexCounter = 0
	for i in range(0,totalFaces):
		faceVertexMap.append({"face":i,"firstVertex":validVertices[i],"faceVertex":faceVertexCounter})
		faceNumbers.append(i)
		firstVertex.append(validVertices[i])
		firstFaceVertex.append(faceVertexCounter)
		
		faceVertexCounter+=4
		#faceVertexMap.append(validVertices[i])
		
	return 	faceNumbers,firstVertex,firstFaceVertex



def transferColorMap(sourceMesh,destinationMesh):

	try:
		# SourceMesh 
		source_dagNode = nameToMObjectName(sourceMesh)
		source_dagPath = mObjectNameToDagPath(source_dagNode) 
		source_mFnMesh = OpenMaya.MFnMesh(source_dagPath)
		source_mFnDagNode = OpenMaya.MFnDagNode(source_dagNode)
	except:
		print("Source Mesh does not exist\n")
		print sys.exc_info()
		return "Error" + str(sys.exc_info())
		
	
	source_MPointArray = OpenMaya.MPointArray()
	source_MColorArray = OpenMaya.MColorArray()
	
	
	source_MFnMesh = OpenMaya.MFnMesh(source_dagPath)
	source_MFnMesh.getPoints(source_MPointArray, OpenMaya.MSpace.kWorld)
	source_MFnMesh.getVertexColors(source_MColorArray)
	
	
	source_MFaceColorArray = OpenMaya.MColorArray()
	source_MFnMesh.getFaceVertexColors(source_MFaceColorArray)
	
	
	try:
		# DestinationMesh 
	
		dest_dagNode = nameToMObjectName(destinationMesh)
		dest_dagPath = mObjectNameToDagPath(dest_dagNode) 
		dest_mFnMesh = OpenMaya.MFnMesh(dest_dagPath)
		dest_mFnDagNode = OpenMaya.MFnDagNode(dest_dagNode)
	
	
		dest_MPointArray = OpenMaya.MPointArray()
		dest_MColorArray = OpenMaya.MColorArray()
	
		dest_MFnMesh = OpenMaya.MFnMesh(dest_dagPath)
		dest_MFnMesh.getPoints(dest_MPointArray, OpenMaya.MSpace.kWorld)
		
		
		# clear old color map from destination Mesh
		'''
		dest_MFaceColorArray = OpenMaya.MColorArray()
		dest_MFnMesh.getFaceVertexColors(dest_MFaceColorArray)
		totalFaces = dest_MFaceColorArray.length()/4
		blankMColor = OpenMaya.MColor(0.0,0.0,0.0,1.0)
		for i in range(0,totalFaces):
			dest_MFnMesh.setFaceColor(blankMColor, i)
		'''
		#dest_MFnMesh.getVertexColors(dest_MColorArray)
	except:
		print("Destination Mesh does not exist\n")
		print sys.exc_info()
		return "Error" + str(sys.exc_info())
	
	faceNumbers,firstVertex,firstFaceVertex = mapVertexTofaceandFaceVertex(sourceMesh)
	
	# 1. : Find the Vertices which are hitting any face of the destination Mesh
	vertexAndHitFace =[]
	intersectionDetected = False
	counterJ=0
	for i in range(0, source_MPointArray.length()):
	    hitFaces,hitPoints,hitRayParams = rayIntersect(raySource=source_MPointArray[i], intersectingMesh=destinationMesh)
	    # 2. :  if the Vertex hits any Face 
	    #     2.a    find out the color of the Face which that vertex is part of.
	    #     2.b    assign that color to hitting Face
	    if hitFaces:
	    	intersectionDetected = True
	        vertexAndHitFace.append({'vertex':i,'hitFace':hitFaces})
	        
	        if (i in firstVertex) and ( r>0 or g>0 or b>0):
	        	#sys.stdout.write(i)
	        	#sys.stdout.write(" : HitFaces : " + str(hitFaces[0]))    
	        	#print "\n"
	        	#print firstFaceVertex[j]
	        	#print source_MFaceColorArray[firstFaceVertex[j]].r
	        	dest_MFnMesh.setFaceColor(source_MFaceColorArray[firstFaceVertex[counterJ]], hitFaces[0])
	        	counterJ+=1
	        	
	
	if not intersectionDetected :
		print("Source Mesh and Destination Mesh do not overlap\n Make sure Source mesh lies below Destination Mesh")
		print sys.exc_info()
		return "Error" + str(sys.exc_info())

	print("Finished Transfering")
	return "Finished Transfering"
	
print transferColorMap("sourceMesh","destinationMesh")
