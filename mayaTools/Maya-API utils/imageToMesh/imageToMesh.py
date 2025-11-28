from PIL import Image
import maya.OpenMaya as OpenMaya
currentState = False
def stateChange(pixel):
	global currentState
	if pixel==currentState:
		return False
	else:
		currentState=pixel
		return True

def dividePointsToLeftRight(points):
	leftPoints = "["
	rightPoints = "["
	for i in xrange(0,len(points),2):
		leftPoints = leftPoints + ("("+ str(points[i]) +"),")
		rightPoints = rightPoints + ("("+ str(points[i+1]) +"),")
	leftPoints = leftPoints.rstrip(",")+"]"
	rightPoints = rightPoints.rstrip(",")+"]"
	return leftPoints,rightPoints


def fixVertexArrayToLeftRight(vertexArray):
	arrangedVertexArray = OpenMaya.MFloatPointArray()
	leftPoints = OpenMaya.MFloatPointArray()
	rightPoints = OpenMaya.MFloatPointArray()
	for i in xrange(0,vertexArray.length(),2):
		if vertexArray[i]:
			leftPoints.append(vertexArray[i] )
		if vertexArray[i+1].x:
			print vertexArray[i+1].x
			rightPoints.append(vertexArray[i+1])
	print leftPoints.length()
	print rightPoints.length()
	for i in xrange(leftPoints.length()):
		arrangedVertexArray.append(leftPoints[i])
	for i in xrange(rightPoints.length()):
		arrangedVertexArray.append(rightPoints[i])	
	return arrangedVertexArray


    
def polygonCounts(totalVertices,vertInFace):
	# number = number of vertices in a face
	# totalVertices = number of vertices in a mesh
	polygonCounts = OpenMaya.MIntArray()
	for i in xrange(totalVertices/vertInFace):
		polygonCounts.append(vertInFace)
	return polygonCounts
	
def polygonConnects(totalVertices,vertInFace):
	# number = number of vertices in a face
	# totalVertices = number of vertices in a mesh
	polygonConnects = OpenMaya.MIntArray()
	for i in xrange(0,totalVertices-2,1):
		polygonConnects.append(i)
		polygonConnects.append(i+1)
		polygonConnects.append(i+2)
		'''
		polygonConnects.append(i)
		polygonConnects.append(i+3)
		polygonConnects.append(i+2)
		'''
		'''
		polygonConnects.append(i+3)
		polygonConnects.append(i+4)
		polygonConnects.append(i+5)		
		
		polygonConnects.append(i+2)
		polygonConnects.append(i+3)
		polygonConnects.append(i+4)	
		'''				
		'''
		polygonConnects.append(i+3)
		polygonConnects.append(i+2)
		polygonConnects.append(i+4)		
		
		polygonConnects.append(i+3)
		polygonConnects.append(i+4)
		polygonConnects.append(i+5)	
		'''	

	return polygonConnects

def createCurve(imagePath,resolution):
	#imagePath = "D:/image/test_edge4.png"
	im = Image.open(imagePath)
	r,g,b,a = im.split()
	width,height = a.size
	step = resolution
	currentState= False
	points ="["
	vertexArray = OpenMaya.MFloatPointArray()
	totalVertices= 0
	for y in xrange(0,height,step):
		num=0
		for x in xrange(0,width,step):		
			pixel = a.getpixel((x,y))
			if stateChange(pixel):
				num+=1
				totalVertices+=1
				#print str(x)+":"+str(y) 
				points = points + ("("+str(x)+","+ str(y) +",0),")
				#points.append((x,y,0))
	points = points.rstrip(",")+"]"
	from maya.cmds import curve
	curve = curve(p=eval(points))
	return curve


def generateMesh(imagePath,resolution,tris=False):
	#imagePath = "D:/image/test_edge4.png"
	im = Image.open(imagePath)
	im.load()
	r,g,b,a = im.split()
	width,height = a.size
	step = 5#resolution
	currentState= False
	points =[]
	vertInFace = 4
	if tris == True:
		vertInFace = 3
	vertexArray = OpenMaya.MFloatPointArray()
	totalVertices= 0
	for y in xrange(0,height,step):
		num=0
		for x in xrange(0,width,step):		
			pixel = a.getpixel((x,y))
			if stateChange(pixel):
				num+=1
				totalVertices+=1		
				#print str(x)+":"+str(y) 
				vertexArray.append(OpenMaya.MFloatPoint(x,y,0))
				points.append((x,y,0))
		if num>0:
			print " : num = " + str(num)
	fixedVertexArray = fixVertexArrayToLeftRight(vertexArray)
	fixedVertexArray = vertexArray
	#print vertexArray.length()
	#print fixedVertexArray.length()
	#leftPoints,rightPoints = dividePointsToLeftRight(points)
	mFnMesh = OpenMaya.MFnMesh()
	#MObject create (int numVertices,   int numPolygons,         MPointArray vertexArray, MIntArray polygonCounts, MIntArray polygonConnects,MObject parentOrOwner,MStatus ReturnStatus) 	
	mesh = mFnMesh.create(totalVertices,totalVertices/vertInFace,fixedVertexArray,polygonCounts(totalVertices,vertInFace),polygonConnects(totalVertices,vertInFace))
	return mesh 


    

#----------------------------------------------------------------------------------------------------
#Version - 2 
import maya.OpenMaya as OpenMaya
import maya.cmds as cmds
import sys
sys.path.append(r'D:\DropBox\ZbrushFile\Git\PythonLibs\compiled\PIL117_py27_64')
from PIL import Image


currentState = False
def stateChange(pixel):
	global currentState
	if pixel==currentState:
		return False
	else:
		currentState=pixel
		return True
		
def alterPoints(points):
	newPoints= copy.deepcopy(points)
	for i in xrange(len(newPoints)-1):
		if i%4==0:
			newPoints[i],newPoints[i+1] = newPoints[i+1],newPoints[i]
	return newPoints

def createCurveFromPoints(points):
	curvePoints = "["
	for i in xrange(len(points)):
		curvePoints = curvePoints + ("("+str(points[i][0])+","+ str(points[i][1]) +",0),")
	curvePoints = curvePoints.rstrip(",")+"]"
	return cmds.curve(degree=1,p=eval(curvePoints))
    
	
	
def allLeftAndRight(points):
	left = []
	right = []
	arrangedPoints = []
	for i in xrange(len(points)-1):
		if i%2==0:
			left.append(points[i])
			right.append(points[i+1])
	
	for i in xrange(len(left)):
		arrangedPoints.append(left[i])
	right.reverse()
	for i in xrange(len(right)):
		arrangedPoints.append(right[i])
	return arrangedPoints
    
    
def generatePoints(imagePath,resolution,tris=False):
	im = Image.open(imagePath)
	im.load()
	im.getbbox()
	im.size
	r,g,b,a = im.split()
	width,height = a.size
	step = resolution
	currentState= False
	left,top,right,bottom = a.getbbox()
	scaleU = (right-left)/(im.size[0]*1.0)
	scaleV = (bottom-top)/(im.size[1]*1.0)
	points =[]
	vertInFace = 4
	innerPoints = []
	if tris == True:
		vertInFace = 3
	vertexArray = OpenMaya.MFloatPointArray()
	totalVertices= 0
	for y in xrange(0,height,step):
		num=0
		firstPixel=None
		lastPixel=None
		eachLine = []
		for x in xrange(0,width,step):
			pixel = a.getpixel((x,y))
			if stateChange(pixel):
				if firstPixel==None:
					firstPixel=(x,y,0)
				else:
					eachLine.append((x,y,0))
					lastPixel=(x,y,0)
				num+=1
				totalVertices+=1
		if not firstPixel==None:
			points.append(firstPixel)
		if not lastPixel==None:
			points.append(lastPixel)
		innerPoints.append(eachLine)
	return points,scaleU,scaleV,[left,top,right,bottom],im.size

    
def createLamberShader(name,texturePath,meshToApply=None):
	mFnLambert = OpenMaya.MFnLambertShader()
	mObj_lambert = mFnLambert.create()
	mFnLambert.setObject(mObj_lambert)
	mFnLambert.setName(name)
	
	
	
	mFnDependNode = OpenMaya.MFnDependencyNode()
	texNode = mFnDependNode.create(OpenMaya.MTypeId(1381254740),mFnLambert.name()+"_tex")
	texNode2d = mFnDependNode.create(OpenMaya.MTypeId(1380994098),mFnLambert.name()+"_tex2d")
	     
	mFnDependNode_texNode2d = OpenMaya.MFnDependencyNode(texNode2d)
	mFnDependNode_texNode = OpenMaya.MFnDependencyNode(texNode)
	mDGMod = OpenMaya.MDGModifier()   
	
	connections = [['coverage'],['translateFrame'],['rotateFrame'],['mirrorU'],['mirrorV'],['stagger'],['wrapU'],['wrapV'],['repeatUV'],['offset'],['rotateUV'],['noiseUV'],['vertexUvOne'],['vertexUvTwo'],['vertexUvThree'],['vertexCameraOne'],['outUV','uvCoord'],['outUvFilterSize','uvFilterSize']]
	
	for i in xrange(len(connections)):
		source=""
		destination=""
		try:
			source,destination = connections[i]
		except:
			source = connections[i][0]
			destination = connections[i][0]
		mPlug_texNode2d = mFnDependNode_texNode2d.findPlug(source)
		mPlug_texNode = mFnDependNode_texNode.findPlug(destination)
		mDGMod.connect(mPlug_texNode2d,mPlug_texNode)
		try:
			mDGMod.doIt()
		except:
			print i


	mPlug_material = mFnLambert.findPlug("color")
	mPlug_texNode = mFnDependNode_texNode.findPlug("outColor")
	mDGMod.connect(mPlug_texNode,mPlug_material)
	mDGMod.doIt()
	mPlug_material = mFnLambert.findPlug("transparency")
	mPlug_texNode = mFnDependNode_texNode.findPlug("outTransparency")
	mDGMod.connect(mPlug_texNode,mPlug_material)
	mDGMod.doIt()
    
	
	mPlug_texNode = mFnDependNode_texNode.findPlug("fileTextureName")
	mPlug_texNode.setString(texturePath)
	
	if not (meshToApply==None):
		mSel = OpenMaya.MSelectionList()
		try:
			mSel.add(meshToApply)
			OpenMaya.MGlobal.setActiveSelectionList(mSel)
			OpenMaya.MGlobal.executeCommand("sets -renderable true -noSurfaceShader true -empty -name "+mFnLambert.name()+"SG"+";")
			OpenMaya.MGlobal.executeCommand("connectAttr -f "+mFnLambert.name()+".outColor "+mFnLambert.name()+"SG"+".surfaceShader;")
			OpenMaya.MGlobal.executeCommand("sets -e -forceElement "+mFnLambert.name()+"SG;")	
		except:
			print sys.exc_info()
            
            
def generateMesh(imagePath,resolution,tris,makeShader=True):
	points,scaleU,scaleV,bBox,size = generatePoints(imagePath,resolution=resolution,tris=tris)
	left,top,right,bottom = bBox
	curve = createCurveFromPoints(allLeftAndRight(points))
	#cmds.OpenCloseCurve()
	OpenMaya.MGlobal_executeCommand("closeCurve -ch 1 -ps 1 -rpo 1 -bb 0.5 -bki 0 -p 0.1 \""+curve+"\";")
	mesh = cmds.planarSrf(curve,name="tree",ch=True,tol=0,po=1)
	# set UV's
	cmds.select(mesh[0]+".map[*]") 
	cmds.polyEditUV(su=scaleU,sv=-scaleV)
	cmds.polyEditUV(v=1-(top/(size[0]*1.0)))
	cmds.polyEditUV(u=(left/(size[1]*1.0)))
	cmds.select(mesh[0])
	if makeShader==True:
		createLamberShader(mesh[0]+"_mat",imagePath,mesh[0])
	return mesh
    
    
    
    
    
def normalizedPoints(points,size):
	normalized_points = []
	for i in xrange(len(points)):
		x,y,z = points[i]
		normalized_points.append([x/(size[0]*1.00),y/(size[1]*1.00),0])
	return normalized_points
    
def uvSet():
	left,top,right,bottom = a.getbbox()
	scaleU = (right-left)/(width*1.0)
	scaleV = (bottom-top)/(height*1.0)    
    


imagePath = "D:/image/tree.png"
generateMesh(imagePath,resolution=10,tris=True)





