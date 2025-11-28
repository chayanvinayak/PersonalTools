import maya.OpenMaya as OpenMaya
import maya.OpenMayaFX as OpenMayaFX

name = 'particle1'

mFnParticle = OpenMayaFX.MFnParticleSystem()
mSel = OpenMaya.MSelectionList()
mSel.add(name)
mObj = OpenMaya.MObject()
mDagPath = OpenMaya.MDagPath()
mSel.getDependNode(0,mObj)
mSel.getDagPath(0,mDagPath)
mDagPath.extendToShape()
mObj_particleShape = mDagPath.node()

# Create Particle System
mFnParticle = OpenMayaFX.MFnParticleSystem(mObj_particleShape)
mFnParticle.count()


mVectorArray_positions = OpenMaya.MVectorArray()
mFnParticle.position(mVectorArray_positions)


# single curve
'''
curveData = []
frameRange = (0,1)
for i in xrange(frameRange[0],frameRange[1]):
	curveData.append(OpenMaya.MPointArray())
	for j in xrange(mVectorArray_positions.length()):
		curveData[i].append(OpenMaya.MPoint(mVectorArray_positions[j].x, mVectorArray_positions[j].y, mVectorArray_positions[j].z ))

knots = OpenMaya.MDoubleArray()
deg=1
for i in range(curveData[0].length()):
        knots.append(i)
		
mObj_null = OpenMaya.MObject()
curveFn = OpenMaya.MFnNurbsCurve()
mObj_curve = curveFn.create(curveData[0], knots, deg, OpenMaya.MFnNurbsCurve.kOpen, False, False, mObj_null)
'''

# individual curves
curveLength = 2
curvesPointLocations = []
counter=0
for i in xrange(0,mVectorArray_positions.length() ,curveLength):
	curvesPointLocations.append(OpenMaya.MPointArray())
	for j in xrange(curveLength):
		print str(counter) + " : " + str(i+j)
		curvesPointLocations[counter].append(OpenMaya.MPoint(mVectorArray_positions[i+j]))
	counter+=1

curvesMObjects = []
mFnDag = OpenMaya.MFnDagNode()
node = mFnDagNode.create(OpenMaya.MTypeId(1481003597),"curvesContainer")

for i in xrange(len(curvesPointLocations)):
	knots = OpenMaya.MDoubleArray()
	deg=1
	for j in range(curvesPointLocations[j].length()):
	        knots.append(j)	
	mObj_null = OpenMaya.MObject()
	curveFn = OpenMaya.MFnNurbsCurve()
	mObj_curve = curveFn.create(curvesPointLocations[i], knots, deg, OpenMaya.MFnNurbsCurve.kOpen, False, False, node)
	curvesMObjects.append(mObj_curve)
	
	
OpenMaya.MGlobal.viewFrame(110)

# animate curves
mVectorArray_positions = OpenMaya.MVectorArray()
mFnParticle.position(mVectorArray_positions)
# individual curves
curveLength = 2
curvesPointLocations = []
counter=0
for i in xrange(0,mVectorArray_positions.length() ,curveLength):
	curvesPointLocations.append(OpenMaya.MPointArray())
	for j in xrange(curveLength):
		print str(counter) + " : " + str(i+j)	
		curveFn = OpenMaya.MFnNurbsCurve(curvesMObjects[counter])
		mPoint = OpenMaya.MPoint(mVectorArray_positions[i+j].x+100,mVectorArray_positions[i+j].y,mVectorArray_positions[i+j].z)
		curveFn.setCV(j,mPoint)	
		#addKeyFrame(curveFn.cv(0))
		curveFn.updateCurve()
		#curvesPointLocations[counter].append(OpenMaya.MPoint(mVectorArray_positions[i+j]))
	counter+=1