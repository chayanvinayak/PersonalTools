'''
This script creates hit points/intersection points of a given mesh.
This script is better than bounding box as bounding box does not give exact 
intersection points.
Example use :
It is usefull where you have to place locators right on the mesh also called as
"hit locators" to place/attach hit effects on mesh.
checkSurroundingIntersectionPoints(meshName)

eg :
checkSurroundingIntersectionPoints("hydra_hq_03_msh")
'''
import maya.cmds as cmds
import maya.OpenMaya as OpenMaya

meshName = ""
checkSurroundingIntersectionPoints(meshName)



def rayIntersect(intersectingMesh, direction, source = None):
	'''
	This function returns the hit points of the raycast intersection with given 
	intersecting mesh.
	
	intersectingMesh = Name of mesh against which you want to test intersection points
	direction = direction in which ray will test intersection
	source = name of source which will cast ray. If none ray will start from center of world (0,400,0)	
	400 = 400 cm = standard height unit for game
	
	'''
	unit = cmds.currentUnit(query=True, linear=True)
	unitMul = 1
	if (unit == "m"):
		unitMul = 100
	mSel = OpenMaya.MSelectionList()
	mSel.add(intersectingMesh)
	mDagPath = OpenMaya.MDagPath()
	mSel.getDagPath(0, mDagPath)
	#mDagPath.extendToShape()
	mFnMesh = OpenMaya.MFnMesh(mDagPath)
	#print mFnMesh.name()
	mVec_source = OpenMaya.MVector(0.0, 4.0 * unitMul, 0.0)
	if not source == None:
		mSel.add(source)
		mDagPath_source = OpenMaya.MDagPath()
		mSel.getDagPath(1, mDagPath_source)
		mFnTrans_source = OpenMaya.MFnTransform()
		mFnTrans_source.setObject(mDagPath_source)
		mVec_source = mFnTrans_source.getTranslation(OpenMaya.MSpace.kWorld)
		#print ("Pos : " , mVec_source(0), mVec_source(1), mVec_source(2))
		mEulerRotation_source = OpenMaya.MEulerRotation()
		mFnTrans_source.getRotation(mEulerRotation_source) 
		
	raySource = OpenMaya.MFloatPoint(mVec_source(0), mVec_source(1), mVec_source(2))
	rayDir = OpenMaya.MFloatVector(direction[0], direction[1], direction[2])

	# MeshFn.allIntersections variables
	faceIds = None
	triIds = None
	idsSorted = True
	space = OpenMaya.MSpace.kWorld
	#maxParam = thresholdValue
	maxParam = 10000
	tolerance = 1e-9
	# testBothDirs = False
	testBothDirs = False
	#accelParams = self.mmAccelParams
	accelParams = None
	sortHits = True
	hitPoints1 = OpenMaya.MFloatPointArray()
	mFloatArray_temp = OpenMaya.MFloatArray()
	hitRayParams = OpenMaya.MFloatArray(mFloatArray_temp)
	hitFaces = None
	hitTriangles = None
	hitBary1s = None
	hitBary2s = None
	gotHit = mFnMesh.allIntersections(raySource, rayDir, faceIds, triIds, idsSorted, space, maxParam, testBothDirs, accelParams,sortHits, hitPoints1, hitRayParams, hitFaces, hitTriangles, hitBary1s, hitBary2s)
	if (gotHit):
		#print "Hit" 
		print hitPoints1.length()
		last = hitPoints1.length() - 1
		if last >= 0:
			return (hitPoints1[last](0),hitPoints1[last](1),hitPoints1[last](2))
		else : 
			return None
		
	else:
		return None

	
def checkSurroundingIntersectionPoints(meshName):
	intersectingPoints = []
	unit = cmds.currentUnit(query=True, linear=True)
	unitDiv = 1
	if (unit == "m"):
		unitDiv = 100
	
	point = rayIntersect(meshName, (1.0, 0.0, 0.0), None)
	if not point == None:
		intersectingPoints.append(point)
	point = rayIntersect(meshName, (-1.0, 0.0, 0.0), None)
	'''
	if not point == None:
		intersectingPoints.append(point)
	point = rayIntersect(meshName, (0.0, 1.0, 0.0), None)
	if not point == None:
		intersectingPoints.append(point)
	point = rayIntersect(meshName, (0.0, -1.0, 0.0), None)
	'''
	if not point == None:
		intersectingPoints.append(point)
	point = rayIntersect(meshName, (0.0, 0.0, 1.0), None)
	if not point == None:
		intersectingPoints.append(point)	
	point = rayIntersect(meshName, (0.0, 0.0, -1.0), None)
	if not point == None:
		intersectingPoints.append(point)	
		
	if not point == None:
		intersectingPoints.append(point)
	point = rayIntersect(meshName, (1.0, 0.0, 1.0), None)
	if not point == None:
		intersectingPoints.append(point)	
	point = rayIntersect(meshName, (-1.0, 0.0, -1.0), None)
	if not point == None:
		intersectingPoints.append(point)				
	if not point == None:
		intersectingPoints.append(point)
	point = rayIntersect(meshName, (-1.0, 0.0, 1.0), None)
	if not point == None:
		intersectingPoints.append(point)	
	point = rayIntersect(meshName, (1.0, 0.0, -1.0), None)
	if not point == None:
		intersectingPoints.append(point)		
			
	for i in xrange(len(intersectingPoints)):
		if not (intersectingPoints[i] == None):
			print intersectingPoints[i]
			point = intersectingPoints[i]
			cmds.spaceLocator(name = 'locator_hit'+str(i), absolute = True, position = (point[0] / unitDiv, point[1] / unitDiv, point[2] / unitDiv))


