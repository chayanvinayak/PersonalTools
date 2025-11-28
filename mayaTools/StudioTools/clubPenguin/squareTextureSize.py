# As Apline engine combine all the textures into one and if the combined texture pixel size is greater than 2048 it increases the draw call.
# Following script goes through all the textures used in the scene and finds out :
# 1. IF total texture size is going to exceed 2048 
# 2. How big square texture(i**2) is needed to fit all the textures

import maya.OpenMaya as OpenMaya
import math
def texturePackSize():
	files = []
	mItDG = OpenMaya.MItDependencyNodes(OpenMaya.MFn.kFileTexture )
	while(not mItDG.isDone()):
		mObj = mItDG.item()
		mFnDependNode = OpenMaya.MFnDependencyNode(mObj)
		mPlugPath = mFnDependNode.findPlug("fileTextureName")
		mPlugPath.asString()
		
		mPlugWidth = mFnDependNode.findPlug("outSizeX")
		width =  mPlugWidth.asFloat()
		mPlugHeight = mFnDependNode.findPlug("outSizeY")
		height =  mPlugHeight.asFloat()
		
		files.append({"path":mPlugPath.asString(),"size":width*height})
		mItDG.next()
		
	totalSize = 0.0
	for index in xrange(len(files)):
		totalSize += files[index]['size']
	
	if math.sqrt(totalSize)> 2048:
		print "reduceTexture by: " + str( 2048.00 - math.sqrt(totalSize)) + "pixels"
	else:
		power = 0 	
		for i in xrange(0,12):
			if not(math.sqrt(totalSize) > 2**i):
				power = 2**i
				break
		print "Texures will fit in : "+str(power)+ " X " + str(power) + " texture"
	
texturePackSize()