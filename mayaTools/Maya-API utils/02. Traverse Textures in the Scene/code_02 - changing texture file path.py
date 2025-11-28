############################################
#  Author : Chayan Vinayak Goswami
#  Date of Creation : 01/16/2013
#
###########################################

"""
This code finds out all the textures in the scene
And it checks if the texture file is not of size 512 x 256
 - then it resizes the texture file and save it in a new location 
 - and replace the path of texture file with newly created texture file.
"""

import maya.OpenMaya as OpenMaya
import os,sys
from PIL import Image

# Dependency Node iterator with 2d Texture filter
mItDependNode = OpenMaya.MItDependencyNodes(OpenMaya.MFn.kTexture2d)
mFnDependNode = OpenMaya.MFnDependencyNode()

textureFiles = []

while(not mItDependNode.isDone()):

	# 1. Finding Texture Node.
	currentObject = mItDependNode.item()
	mFnDependNode.setObject(currentObject)
	type = currentObject.apiTypeStr()
	name = mFnDependNode.name()
	sys.stdout.write(name + " : ")
	
	# 2. Finding "fileTextureName" attribute/plug of the Node.
	mPlug_textName = mFnDependNode.findPlug("fileTextureName")	
	
	# 3. Reading the fileTextureName Path.
	filePath = mPlug_textName.asString()
	sys.stdout.write(filePath)
	
	if filePath != "":
		textureFiles.append(str(filePath))
		imageFile = Image.open(filePath)
		width,height = imageFile.size
		
		# 4. If required texture file size is not found. 
		#    then:   
		#     -  resize the texture 
		#     -  set the Texture File Path of resized texture file at "fileTexturePath" attribute/plug
	
		if width!=512 or height!=256:
			newImage = imageFile.resize((512,256),Image.ANTIALIAS)
			directoryPath,fileName = filePath.rsplit('/', 1 )
			newDirectoryPath = directoryPath+"_temp"
			if not os.path.exists(newDirectoryPath):
				os.mkdir(newDirectoryPath)
			newFilePath = os.path.join(newDirectoryPath.replace("/","\\"),fileName)
			newImage.save(newFilePath)
			mPlug_textName.setString(newFilePath)
			sys.stdout.write(" : replaced with -> " + newFilePath)
	print "\n"
	
	mItDependNode.next()