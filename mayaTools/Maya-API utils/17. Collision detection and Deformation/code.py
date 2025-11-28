import maya.OpenMaya as OpenMaya


mObj1 = OpenMaya.MObject()
mObj2 = OpenMaya.MObject()

mDagPath1 = OpenMaya.MDagPath()
mDagPath2 = OpenMaya.MDagPath()

mSelectionList = OpenMaya.MSelectionList()
mSelectionList.add("pSphere1")
mSelectionList.add("pSphere2")

mSelectionList.getDagPath(0,mDagPath1)
mSelectionList.getDagPath(1,mDagPath2)

mSelectionList.getDependNode(0,mObj1)
mSelectionList.getDependNode(1,mObj2)

mFnMesh1 = OpenMaya.MFnMesh(mDagPath1)
mFnMesh2 = OpenMaya.MFnMesh(mDagPath2)
'''
mPointArray_mesh1 = OpenMaya.MPointArray()
mFnMesh1.getPoints(mPointArray_mesh1,OpenMaya.MSpace.kWorld)
'''
mPointArray_mesh2 = OpenMaya.MPointArray()
mFnMesh2.getPoints(mPointArray_mesh2,OpenMaya.MSpace.kWorld)

mDagPath1.extendToShape()
mDagPath1.fullPathName()

mMeshIntersector1 = OpenMaya.MMeshIntersector()
mMeshIntersector1.create(mDagPath1.node(),mDagPath1.inclusiveMatrix())

mItGeo = OpenMaya.MItGeometry(mDagPath2)
'''
if there is a collision between two meshes 

'''

while( not mItGeo.isDone() ):  
	#mPoint_sourcePoint = mItGeo.position()
	mPoint_sourcePoint = mPointArray_mesh2[mItGeo.index()]
	
	mPointOnMesh_closestPoint = OpenMaya.MPointOnMesh()
	mMeshIntersector1.getClosestPoint(mPoint_sourcePoint,mPointOnMesh_closestPoint)
	mPoint_closestPoint_objSpace = OpenMaya.MPoint(mPointOnMesh_closestPoint.getPoint().x,mPointOnMesh_closestPoint.getPoint().y,mPointOnMesh_closestPoint.getPoint().z)	
	
	# Convert Object space to world space
	mPoint_closestPoint_worldSpace = mPoint_closestPoint_objSpace  * mDagPath1.inclusiveMatrix()

	pointNormal = OpenMaya.MVector()
	mFloatArray_temp = OpenMaya.MFloatArray()
	mFnMesh2.getVertexNormal(mItGeo.index(), pointNormal , OpenMaya.MSpace.kObject)
	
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
	gotHit = mFnMesh1.allIntersections( raySource,rayDirection, faceIds, triIds, idsSorted, space, maxParam, testBothDirs, accelParams,sortHits, hitPoints1, hitRayParams, hitFaces, hitTriangles, hitBary1s, hitBary2s )
	if (gotHit):
		
		mItGeo.setPosition(mPoint_closestPoint_worldSpace ,OpenMaya.MSpace.kWorld)
	else:
		pass	
		#mItGeo.setPosition(mPointArray_mesh2[mItGeo.index()])
	mItGeo.next()