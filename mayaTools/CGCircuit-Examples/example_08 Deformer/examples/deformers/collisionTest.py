import maya.OpenMaya as OpenMaya


mObj1 = OpenMaya.MObject()
mObj2 = OpenMaya.MObject()

mDagPath1 = OpenMaya.MDagPath()
mDagPath2 = OpenMaya.MDagPath()

mSelectionList = OpenMaya.MSelectionList()
mSelectionList.add("source1")
mSelectionList.add("destination1")

mSelectionList.getDagPath(0,mDagPath1)
mSelectionList.getDagPath(1,mDagPath2)

mSelectionList.getDependNode(0,mObj1)
mSelectionList.getDependNode(1,mObj2)

mFnMesh1 = OpenMaya.MFnMesh(mDagPath1)
mFnMesh2 = OpenMaya.MFnMesh(mDagPath2)

mPointArray_mesh1 = OpenMaya.MPointArray()
mFnMesh1.getPoints(mPointArray_mesh1)

mPointArray_mesh2 = OpenMaya.MPointArray()
mFnMesh1.getPoints(mPointArray_mesh2)


mDagPath1.extendToShape()
mMeshIntersector1 = OpenMaya.MMeshIntersector()
mMeshIntersector1.create(mDagPath1.node(),mDagPath1.inclusiveMatrix())
mPointOnMesh_closestPoint = OpenMaya.MPointOnMesh()
mMeshIntersector1.getClosestPoint(mPoint_sourcePoint,mPointOnMesh_closestPoint)
mPointOnMesh_closestPoint.getPoint()



for k in range(mPointArray_mesh1.length()):
	pointNormal = OpenMaya.MVector()
	mFloatArray_temp = OpenMaya.MFloatArray()
	mFnMesh1.getVertexNormal(k, pointNormal , OpenMaya.MSpace.kWorld)
	
	# define an intersection ray from the mesh that should be deformed
	raySource = OpenMaya.MFloatPoint(mPointArray_mesh1[k].x , mPointArray_mesh1[k].y , mPointArray_mesh1[k].z )
	mPoint_sourcePoint = OpenMaya.MPoint(mPointArray_mesh1[k].x , mPointArray_mesh1[k].y , mPointArray_mesh1[k].z )
	rayDirection = OpenMaya.MFloatVector(pointNormal)
	
	point = OpenMaya.MPoint(mPointArray_mesh1[k])
	
	# MeshFn.allIntersections variables
	faceIds = None
	triIds = None
	idsSorted = True
	space = OpenMaya.MSpace.kWorld
	#maxParam = thresholdValue
	#maxParam = None
	maxParam = 7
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

	try:
		gotHit = mFnMesh2.allIntersections( raySource,rayDirection, faceIds, triIds, idsSorted, space, maxParam, testBothDirs, accelParams,sortHits, hitPoints1, hitRayParams, hitFaces, hitTriangles, hitBary1s, hitBary2s )
	except:
		pass
		#break
		
	if gotHit == True:	
		print k
		
		
		
		
		
		
		
		
		
		