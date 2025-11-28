import maya.OpenMaya as OpenMaya
from maya.cmds import curve
import math
import sys
import shutil
def findSceneElements():
	mIt = OpenMaya.MItDag(OpenMaya.MItDag.kDepthFirst)
	sceneElements_mObj = []
	while(not mIt.isDone()):
		if mIt.depth()==1:
			mObj = mIt.currentItem()
			mDependNode = OpenMaya.MFnDependencyNode(mObj)
			try:
				mDependNode.findPlug("SDR_type")
				mIt.reset(mObj)
				while(not mIt.isDone()):
					if mIt.depth()==1:
						mObj = mIt.currentItem()
						#print OpenMaya.MFnDagNode(mObj).typeId().id()
						mDependNode = OpenMaya.MFnDependencyNode(mObj)
						#print mObj.apiTypeStr()
						
						mDagPath = OpenMaya.MDagPath()						
						mFnDagNode = OpenMaya.MFnDagNode(mObj)
						mFnDagNode.getPath(mDagPath)
						# if current node has shape node inside it
						# then it not group
						# ( group node and transform node are both transform node)
						try:
							mDagPath.extendToShape()
							mFnDagNode.setObject(mDagPath)
							#print mFnDagNode.typeId().id()
						except:
							sceneElements_mObj.append(mObj)
							#print mDependNode.name()
					mIt.next()
			except:
				pass
		mIt.next()
	return sceneElements_mObj

def findAllSceneElements():
	'''
	This function returns and array of mObjects of all the elements inside scene and 
	the mObject of scene as a last element of array itself
	'''
	mIt = OpenMaya.MItDag(OpenMaya.MItDag.kDepthFirst)
	sceneElements_mObj = []
	scene_mObj = OpenMaya.MObject()
	while(not mIt.isDone()):
		if mIt.depth()==1:
			mObj = mIt.currentItem()
			mDependNode = OpenMaya.MFnDependencyNode(mObj)
			try:
				mDependNode.findPlug("SDR_type")
				scene_mObj = mObj
				mIt.reset(mObj)
				while(not mIt.isDone()):
					if mIt.depth()==1:
						mObj = mIt.currentItem()
						mDependNode = OpenMaya.MFnDependencyNode(mObj)
						mDagPath = OpenMaya.MDagPath()						
						mFnDagNode = OpenMaya.MFnDagNode(mObj)
						mFnDagNode.getPath(mDagPath)
						sceneElements_mObj.append(mObj)
					mIt.next()
			except:
				pass
		mIt.next()
	sceneElements_mObj.append(scene_mObj)
	return sceneElements_mObj

# Sort Scene Groups 
def getMeshBoundingBox(mDagPath,MeshScale=1):
	#def getMeshBoundingBox(self, mObj,pBoundingBoxScale):
    # Calculate a bounding box around the mesh's vertices.

    # Create the bounding box object we will populate with the points of the mesh.
    boundingBox = OpenMaya.MBoundingBox()
    meshFn = OpenMaya.MFnMesh(mDagPath)
    pointArray = OpenMaya.MPointArray()
    # Get the points of the mesh in its local coordinate space.
    meshFn.getPoints( pointArray, OpenMaya.MSpace.kWorld )

    for i in range( 0, pointArray.length() ):
        point = pointArray[i]
        boundingBox.expand( point )
    # Expand the bounding box according to the scaling factor.
    #newMinPoint = boundingBox.min() * MeshScale
    #newMaxPoint = boundingBox.max() * MeshScale
    #boundingBox.expand( newMinPoint )
    #boundingBox.expand( newMaxPoint )
    return boundingBox
   
def getGroupBoundingBox(sceneElements_mObj,sorted=1,createBBCurve=0):
	'''
	This function finds out the bounding box of a group of mesh/meshes
	sceneElements_mObj: it is an array of mObjects of the groups of which we want to find out the BB.
	sorted: if sorted is 1, then boundingBox objects are sorted based on z axis 
	createBBCurve: if createBBCurve is 1, then curve showing bounding box is created in the scene.
	'''
	mObjAndmBB_array = []
	for i in xrange(len(sceneElements_mObj)):
		meshesInsideGroup = []
		groupBB = OpenMaya.MBoundingBox()
		mIt = OpenMaya.MItDag(OpenMaya.MItDag.kDepthFirst)
		mIt.reset(sceneElements_mObj[i])
		mDagPath_mesh = OpenMaya.MDagPath()
		while(not mIt.isDone()):
			mObj = mIt.currentItem()
			#print OpenMaya.MFnDependencyNode(mObj).name()
			if mObj.apiTypeStr()=="kMesh":			
				OpenMaya.MFnDagNode(mObj).getPath(mDagPath_mesh)
				meshesInsideGroup.append(mDagPath_mesh)
			mIt.next()
		# 3. Calculate bounding box of each mesh inside group
		#    and based on each bounding box create a bounding box for group
		for j in xrange(len(meshesInsideGroup)):
			groupBB = OpenMaya.MBoundingBox()
			groupBB = getMeshBoundingBox(meshesInsideGroup[j])
			'''
			# pop : to come back to transform node from shape node
			mDagPath_mesh.pop()
			mFnTransform_mesh = OpenMaya.MFnTransform(meshesInsideGroup[j])
			
			mScriptUtil = OpenMaya.MScriptUtil()
			mScriptUtil.createFromDouble(0.0,0.0,0.0)
			mDouble = mScriptUtil.asDoublePtr()
			mFnTransform_mesh.getScale(mDouble)
			scale = [OpenMaya.MScriptUtil.getDoubleArrayItem( mDouble, 0 ), OpenMaya.MScriptUtil.getDoubleArrayItem( mDouble, 1 ), OpenMaya.MScriptUtil.getDoubleArrayItem( mDouble, 2 ) ] 
			scale = [OpenMaya.MScriptUtil.getDoubleArrayItem( mDouble, 0 ), OpenMaya.MScriptUtil.getDoubleArrayItem( mDouble, 1 ), OpenMaya.MScriptUtil.getDoubleArrayItem( mDouble, 2 ) ] 
			
			translation = mFnTransform_mesh.getTranslation(OpenMaya.MSpace.kWorld)
			#translation = [OpenMaya.MScriptUtil.getDoubleArrayItem( mDouble, 0 ), OpenMaya.MScriptUtil.getDoubleArrayItem( mDouble, 1 ), OpenMaya.MScriptUtil.getDoubleArrayItem( mDouble, 2 ) ] 
			
			rotation = mFnTransform_mesh.getRotation(OpenMaya.MEulerRotation())
			#rotation = [OpenMaya.MScriptUtil.getDoubleArrayItem( mDouble, 0 ), OpenMaya.MScriptUtil.getDoubleArrayItem( mDouble, 1 ), OpenMaya.MScriptUtil.getDoubleArrayItem( mDouble, 2 ) ] 
	
			scaleFactor = scale[0]
			for k in xrange(len(scale)):
				if scale[k]>scaleFactor:
					scaleFactor=scale[k]
			print "Scale : " + str(scale)
			print "Scale Factor : " + str(scaleFactor)
			groupBB.expand(groupBB.min() * scaleFactor)
			groupBB.expand(groupBB.max() * scaleFactor)
			
			print "Max : " + str(groupBB.max().x) + " : "+ str(groupBB.max().y) + " : "+ str(groupBB.max().z)
			print "Min : " + str(groupBB.min().x) + " : "+ str(groupBB.min().y) + " : "+ str(groupBB.min().z)
			'''
		mObjAndmBB_array.append([sceneElements_mObj[i],groupBB])
		if createBBCurve:
			bbox = [ groupBB.min().x/100.0,groupBB.min().y/100.0,groupBB.min().z/100.0,groupBB.max().x/100.0,groupBB.max().y/100.0,groupBB.max().z/100.0]
			boundingBox = curve(d=1, p=[(bbox[0], bbox[4], bbox[5]), (bbox[3], bbox[4], bbox[5]), (bbox[3], bbox[4], bbox[2]), (bbox[0], bbox[4], bbox[2]), (bbox[0], bbox[1], bbox[5]), (bbox[3], bbox[1], bbox[5]), (bbox[3], bbox[1], bbox[2]), (bbox[0], bbox[1], bbox[2])])
			cmds.select(boundingBox)
			cmds.rename(OpenMaya.MFnDependencyNode(sceneElements_mObj[i]).name()+"_bb")
		if sorted:
			# 4. Sort Bounding Box based on max Z value		
			mObjAndmBB_array = sortBoundingBox(mObjAndmBB_array)
	return mObjAndmBB_array

def sortBoundingBox(mObjAndmBB_array):
	'''
	This function sorts the provided bounding box based on the max value of z axis
	eg. sortBoundingBox(mObjAndmBB_array)
	this will sort the mObjAndmBB_array objects boundingBox in max z order.
	'''
	for i in xrange(len(mObjAndmBB_array)):
		swap_test = False
		for j in xrange(len(mObjAndmBB_array)-i-1):
			
			lower_z_a = mObjAndmBB_array[j][1].max().z
			if mObjAndmBB_array[j][1].min().z < mObjAndmBB_array[j][1].max().z:
				lower_z_a = mObjAndmBB_array[j][1].min().z
			lower_z_b = mObjAndmBB_array[j+1][1].max().z
			#if mObjAndmBB_array[j+1][1].min().z < mObjAndmBB_array[j+1][1].max().z:
				#lower_z_b = mObjAndmBB_array[j+1][1].min().z
			if (lower_z_a > lower_z_b):
				mObjAndmBB_array[j],mObjAndmBB_array[j+1] = mObjAndmBB_array[j+1],mObjAndmBB_array[j]
			swap_test = True
		if swap_test == False:
			break
	return mObjAndmBB_array

def sortObjects():
    # 1. Find Scene Elements
    sceneElements_mObj = findAllSceneElements()
    # 2. Find all the meshes in each group inside Scene
    mObj_mBB_array = getGroupBoundingBox(sceneElements_mObj,sorted=1,createBBCurve=0)
    for i in xrange(len(mObj_mBB_array)):
        print str(i)+ " : " + OpenMaya.MFnDependencyNode(mObj_mBB_array[i][0]).name() + " : " + str(mObj_mBB_array[i][1].max().z) + " : " + str(mObj_mBB_array[i][1].min().z)

#------------ Setting SDR Properties of the Scene -----------------------
# Another approach of setting properties of all the elements inside scene node
def refinedName(name,sceneName):
	name = name.lower().replace(sceneName,"")
	name = name.lower().replace("reference_","")
	name = name.strip("_")
	refinedName = sceneName+"_"+name
	return refinedName

def setSDRProperties():
	'''
	This function returns and array of mObjects of all the elements inside scene and 
	the mObject of scene as a last element of array itself
	'''
	mIt = OpenMaya.MItDag(OpenMaya.MItDag.kDepthFirst)
	scene_mObj = OpenMaya.MObject()
	log = ""
	while(not mIt.isDone()):
		if mIt.depth()==1:
			mObj = mIt.currentItem()
			mDependNode = OpenMaya.MFnDependencyNode(mObj)
			print mDependNode.name()
			try:
				mDependNode.findPlug("SDR_type")
				sceneName = mDependNode.name()
				sceneName = sceneName.lower().replace("_scene","").replace("reference_","")
				scene_mObj = mObj
				mIt.reset(mObj)
				while(not mIt.isDone()):
					mObj = mIt.currentItem()
					mFnDependNode = OpenMaya.MFnDependencyNode(mObj)
					try:
						mPlug = mFnDependNode.findPlug("sdr_model_name")
						name = refinedName(mFnDependNode.name(),sceneName)
						mPlug.setString(name+ "_model")
						log+=(mFnDependNode.name() + " is set for property : "+ "sdr_model_name\n")
						try:
							mPlug = mFnDependNode.findPlug("preview_model_name")
							name = refinedName(mFnDependNode.name(),sceneName)
							mPlug.setString(name+ "_model")
							log+=(mFnDependNode.name() + " is set for property : "+ "preview_model_name\n")
						except:
							pass
				
					except:
						pass
					try:
						mPlug = mFnDependNode.findPlug("sdr_anim_name")
						name = refinedName(mFnDependNode.name(),sceneName)
						mPlug.setString(name+ "_anim")
						log+=(mFnDependNode.name() + " is set for property : "+ "sdr_anim_name\n")
						try:
							mPlug = mFnDependNode.findPlug("sdr_model_default_anim")
							name = refinedName(mFnDependNode.name(),sceneName)
							mPlug.setString(name+ "_anim.anim")
							log+=(mFnDependNode.name() + " is set for property : "+ "sdr_model_default_anim\n")
						except:
							pass
					except:
						pass
					try:
						mPlug = mFnDependNode.findPlug("SDR_scene_name")
						mPlug.setString(sceneName+"_"+ "scene")
						log+=(mFnDependNode.name() + " is set for property : "+ "SDR_scene_name\n")
						try:
							mPlug = mFnDependNode.findPlug("sdr_anim_name")
							mPlug.setString("")
							log+=(mFnDependNode.name() + " is set for property : "+ "sdr_anim_name\n")
						except:
							pass
					except:
						pass
					try:
						mPlug = mFnDependNode.findPlug("SDR_tag")
						name = refinedName(mFnDependNode.name(),sceneName)
						mPlug.setString(name)
						log+=(mFnDependNode.name() + " is set for property : "+ "SDR_tag\n")
					except:
						pass
					mIt.next()
			except:
				print mDependNode.name() 
				print (sys.exc_info())
		mIt.next()
	print log


# Grouping Objects based on materials
def groupBasedOnMaterials():
	'''
	This method is used to group meshes under one group based on the shader applied on them.
	If there are three shaders in the scene and three meshes having their unique shaders, this 
	function will create three groups based on the names of shaders and it will place the mesh 
	inside each group based on shader applied on mesh.  
	'''
	mItDependNode = OpenMaya.MItDependencyNodes(OpenMaya.MFn.kShadingEngine)
	mFnDependNode = OpenMaya.MFnDependencyNode()
	while(not mItDependNode.isDone()):
		mObj = mItDependNode.item()
		mFnDependNode.setObject(mObj)
		mPlug = mFnDependNode.findPlug("dagSetMembers")
		numElements =  mPlug.numElements()
		unused_shadingEngines = []
		if numElements>=1:
			#print "Plug name :"+ mPlug.name()
			connectedObjects = []
			shaderName = mFnDependNode.name()
			print "Shader : " + shaderName
			for i in xrange(numElements):
				elementPlug =  mPlug.elementByPhysicalIndex(i)
				mPlugArray = OpenMaya.MPlugArray()
				elementPlug.connectedTo(mPlugArray,True,False)
				mObj_connectedObject = mPlugArray[0].node()
				# get parent of shape node
				mDagPath_connectedObjectShapeNode = OpenMaya.MDagPath()
				OpenMaya.MFnDagNode(mObj_connectedObject).getPath(mDagPath_connectedObjectShapeNode)
				mDagPath_connectedObjectShapeNode.pop()
				mDagPath_connectedObjectTransNode = mDagPath_connectedObjectShapeNode
				connectedObjects.append(mDagPath_connectedObjectTransNode)
				print OpenMaya.MFnDependencyNode(mObj_connectedObject).name()
			print "----------------"
			
			# 1. create an empty group
			mFnDagNode = OpenMaya.MFnDagNode()
			groupNode = mFnDagNode.create(OpenMaya.MTypeId(1481003597),shaderName.replace("SG",""))
			mObj_parent = groupNode
			# 2. adding connected meshes into the group
			for i in xrange(len(connectedObjects)):
				mDagPath_child = connectedObjects[i]
				
				mSel = OpenMaya.MSelectionList()
				mObj_child = OpenMaya.MObject()
				
				mSel.add(OpenMaya.MFnDagNode(mDagPath_child).name())
				mSel.getDependNode(0,mObj_child)
				
				mFnDagNode_parent = OpenMaya.MFnDagNode(mObj_parent)
				mFnDagNode_child = OpenMaya.MFnDagNode(mObj_child)
				# Set child
				mFnDagNode_parent.addChild(mObj_child)
			
		else:
			unused_shadingEngines.append(mObj)
		mItDependNode.next()

# Repathing Textures
def changeTexturePath(destDir):
	destDir = destDir.replace("\\","/")
	mItDependNode = OpenMaya.MItDependencyNodes(OpenMaya.MFn.kTexture2d)
	mFnDependNode = OpenMaya.MFnDependencyNode()
	while(not mItDependNode.isDone()):
		mObj = mItDependNode.item()
		mFnDependNode.setObject(mObj)
		if not ("template" in mFnDependNode.name()):
			mPlug = mFnDependNode.findPlug("fileTextureName")
			path =  mPlug.asString()
			fileName = path.split("/")[-1]
			newPath = destDir+"/"+fileName
			mPlug.setString(newPath)
			print mPlug.asString()
			print mFnDependNode.name()
		mItDependNode.next()

# Copy Used textures to folder
def copyUsedTexturesTo(destDir):
	destDir = destDir.replace("\\","/")
	mItDependNode = OpenMaya.MItDependencyNodes(OpenMaya.MFn.kTexture2d)
	mFnDependNode = OpenMaya.MFnDependencyNode()
	while(not mItDependNode.isDone()):
		mObj = mItDependNode.item()
		mFnDependNode.setObject(mObj)
		mPlug = mFnDependNode.findPlug("fileTextureName")
		path =  mPlug.asString()
		fileName = path.split("/")[-1]
		print fileName
		newPath = destDir+"/"+fileName
		try:
			shutil.copy2(path, newPath)
		except:
			print "Could not find : " + path
		mItDependNode.next()

def exportModelAndAnim():
	from maya.cmds import ls,listRelatives,select,sdrModel,sdrAnimation,rename
	objects = ls(sl=True)
	parent = objects[0]
	child = listRelatives(parent,fullPath=True)[0]
	select(child)
	newModel= rename("model")
	select(parent)
	try:
		sdrModel(mat=True)
	except:
		print "no model"
	try:
		sdrAnimation()
	except:
		print "no animation"
	select(newModel)
	rename(child.split('|')[-1])
	select(parent)

def cameraProperty(name):
    mSel = OpenMaya.MSelectionList()
    mSel.add('starpg_yavinForest_camera')
    mObj = OpenMaya.MObject()
    mSel.getDependNode(0,mObj)
    mDagPath = OpenMaya.MDagPath()
    mSel.getDagPath(0,mDagPath)

    mFnCamera = OpenMaya.MFnCamera()
    mFnCamera.setObject(mDagPath)

    width = 0
    height = 0

    horizontalFOVUtil = OpenMaya.MScriptUtil(0.0)
    horizontalFOVPtr = horizontalFOVUtil.asDoublePtr()
    verticalFOVUtil = OpenMaya.MScriptUtil()
    verticalFOVPtr = verticalFOVUtil.asDoublePtr()
    mFnCamera.getPortFieldOfView(width,height,horizontalFOVPtr,verticalFOVPtr)
    distanceUtil = OpenMaya.MScriptUtil(0.0)
    distance = distanceUtil.asDouble()
    hSizeUtil = OpenMaya.MScriptUtil()
    hSizePtr = hSizeUtil.asDoublePtr()
    vSizeUtil = OpenMaya.MScriptUtil()
    vSizePtr = vSizeUtil.asDoublePtr()
    hOffsetUtil = OpenMaya.MScriptUtil()
    hOffsetPtr = hOffsetUtil.asDoublePtr()
    vOffsetUtil = OpenMaya.MScriptUtil()
    vOffsetPtr = vOffsetUtil.asDoublePtr()
    applyPanZoom = False
    mFnCamera.getFilmFrustum(distance, hSizePtr, vSizePtr, hOffsetPtr, vOffsetPtr, applyPanZoom)

    print "Horizontal FOV : "+ str(math.degrees( OpenMaya.MScriptUtil(horizontalFOVPtr).asDouble()))
    print "Vertical FOV : "+ str(math.degrees( verticalFOVUtil.getDouble(verticalFOVPtr)))

    print "Distance     : " + str(OpenMaya.MScriptUtil(distance).asDouble())
    print "horizontal Size  : " + str(OpenMaya.MScriptUtil(hSizePtr).asDouble())
    print "horizontal Size  : " + str(OpenMaya.MScriptUtil(vSizePtr).asDouble())
    print "horizontal Offset: " + str(OpenMaya.MScriptUtil(hOffsetPtr).asDouble())
    print "vertical Offset  : " + str(OpenMaya.MScriptUtil(vOffsetPtr).asDouble())
    print "Apply PanZoom    : " + str(OpenMaya.MScriptUtil(applyPanZoom).asDouble())




sortObjects()
exportModelAndAnim()
setSDRProperties()
groupBasedOnMaterials()
path = r'c:/users/cgoswami/sdr20/mdisney/living_mobile/iphone/sdr/tests/sdrtestapp/ressrc/materials/'
changeTexturePath(destDir=path)
copyUsedTexturesTo(destDir=path)
cameraProperty()


