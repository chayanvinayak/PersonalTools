'''
cpComplexAnimationExport.py
	a tool for generating/updating special animation data
	and exporting alpine .mmas and prop .mmf
	Logan Bender <Logan.X.Bender.-ND@email.disney.com> 
	9.11.2012
	assumes the presence fo an avatar reference and an item, either referenced or imported.
	assumes correct item naming of object in the format
	"item_<charType>_<slotName>_<id#>_<itemName>"
	does not chain aniamtions
'''
#import avatarTool
import os
import maya.cmds as cmds
import maya.mel as mel
import AlienbrainMaya
import json
import re
import cpGetAS3Folder
import cpBindPose

avatarDir="3d/avatars"
publishRoot='z:/pim/build'
publishDataPath='%s/3d/data'%publishRoot
scenePath= (cmds.file(query=True, sn=True))
mmfExportOptions=("-exportSkeleton=false;"
                "-exportSkinningData=true;"
                "-jointPrefix=def_;"
                "-hardpointPrefix=hpj_;"
                "-skeletonSegment=;"
                "-exportLODs=false;"
                "-exportBlendShapes=false;"
                "-onlySkinnedGeometry=false;"
                "-mergeMeshes=false;"
                "-genBumpSpec=false;"
                "-useDebugTextures=false;"
                "-mergeBlendShapeTargets=false;"
                "-exportNormals=true;"
                "-exportTangents=false;"
                "-exportBinormals=false;"
                "-exportColors=false;"
                "-encodeNormals=2;"
                "-encodeTangents=2;"
                "-encodeBinormals=2;"
                "-encodeUVs=2;"
                "-encodeColors=2;"
                "-encodeWeights=2;"
                "-tolerance=0.001;"
                "-tempDirectory=C:/Temp/;"
                "-png2atfPath=Z:/Art_Tools/bin/png2atf.exe;"
                "-frameSkip=1;"
                "-startFrame=-1;"
                "-endFrame=-1;"
                "-exportingScale=2;"
                "-textureCompression=1;")

mmaExportOptions=("-exportSkeleton=true;"
                     "-exportSkinningData=true;"
                     "-jointPrefix=def_;"
                     "-hardpointPrefix=hpj_;"
                     "-skeletonSegment=;"
                     "-exportLODs=true;"
                     "-exportBlendShapes=true;"
                     "-onlySkinnedGeometry=true;"
                     "-mergeMeshes=true;"
                     "-genBumpSpec=false;"
                     "-useDebugTextures=false;"
                     "-mergeBlendShapeTargets=true;"
                     "-exportNormals=true;"
                     "-exportTangents=false;"
                     "-exportBinormals=false;"
                     "-exportColors=false;"
                     "-encodeNormals=2;"
                     "-encodeTangents=2;"
                     "-encodeBinormals=2;"
                     "-encodeUVs=2;"
                     "-encodeColors=2;"
                     "-encodeWeights=2;"
                     "-tolerance=0.001;"
                     "-tempDirectory=C:/Temp/;"
                     "-png2atfPath=Z:/Art_Tools/bin/png2atf.exe;"
                     "-frameSkip=0;"
                     "-startFrame=-1;"
                     "-endFrame=-1;"
                     "-exportingScale=2;"
                     "-textureCompression=1;")

baseNameKey='undefined'
baseNameKey='undefined'
item='undefined'
propJsonString='undefined'
rigsInScene='undefined'
rigJsonObjs='undefined'
complexAnimDataJsonString='undefined'

itemDataAnimationItemFile='%s/itemDataAnimationItem.json'%publishDataPath
itemDataPenguinFile='%s/itemDataPenguin.json'%publishDataPath
itemDataPuffleFile='%s/itemDataPuffle.json'%publishDataPath

complexAnimDataFile='%s/animDataComplex.json'%publishDataPath
penguinAnimDataFile='%s/animDataPenguin.json'%publishDataPath
puffleAnimDataFile='%s/animDataPuffle.json'%publishDataPath
heroPropAnimDataFile='%s/animDataAnimationItem.json'%publishDataPath
#init animation sets
penguinSet='undefined'
puffleSet='undefined'
propSet='undefined'
#init Json stuff
animDataPenguinString='undefined'
animDataPuffleString='undefined'
animDataHeroPropString='undefined'
slotsToShow='undefined'
slotsToHide='undefined'
itemId='undefined'


def alert(string):
	cmds.confirmDialog(message=string, button=['Ok'] )

abCheckoutComment="Automated check-out from cpComplexAnimationExport Tool"
def defaultNameKey():
	##build a default NameKey from the Scene Name 
	pathName = cmds.file(query=True, sn=True)
	if pathName == '':
		return  
	# print ('splitting: %s'%pathName)
	sceneName = (os.path.basename(pathName).split('.')[0]) 
	nameSplit = sceneName.split('_')
	if len(nameSplit)== 5:
		nameKey = nameSplit[1] + nameSplit[2] + nameSplit[4]
	elif len(nameSplit)== 6:
		nameKey = nameSplit[1] + nameSplit[2] + nameSplit[4] + nameSplit[5]
	else:
		print "This scene file is not named correctly."
		sys.exit()
	# cmds.textField('animNameField', edit=True, text=nameKey)
	
	return nameKey

def stripNamespace(itemWithNamespace):
	if ':' in itemWithNamespace:
		return itemWithNamespace.split(':')[1]
	else:
		return itemWithNamespace

def durationMath():
	##work out the anim length in milliseconds  
	#startFrame = cmds.intField('animStart', query = True, value=True)
	#endFrame = cmds.intField('animEnd', query = True, value=True) 
	frameRange = (endFrame - startFrame)
	fps = cmds.currentUnit(query=True, time=True)
	if fps == 'ntsc':
		duration = (frameRange * 33.3)
	elif fps == 'film':
		duration = (frameRange * 41.708)
	else:
		print "Frame rate must be 24 or 30fps."
		sys.exit()
	return str(duration)

def getJsonData(jsonFile):

    try:
        AlienbrainMaya.getLatest(jsonFile)
    except:
        print '#ERROR: %s does not exist'%jsonFile
    json_data=open(jsonFile)
    data = json.load(json_data)
    json_data.close()
    return data

def exportJsonObj(jsonObjString,jsonFile):
	jsonObject=json.loads(jsonObjString)
	jsonData=getJsonData(jsonFile)
	nameKey=jsonObject.keys()[0]#assuming jsonObjString contians only one key:value pair
	if nameKey in jsonData:
		print'found entry for %s in %s, updating...'%(nameKey,jsonFile)
	else:
		print 'no entry for %s in %s, adding...'%(nameKey,jsonFile)
	jsonData[nameKey]={}
	for each in jsonObject[nameKey]:
		jsonData[nameKey][each]=jsonObject[nameKey][each]
	AlienbrainMaya.checkOutFile(jsonFile,comment=abCheckoutComment)
	write_file = open(jsonFile, "w")
	json.dump(jsonData,write_file)
	write_file.close()
	AlienbrainMaya.checkInFile(jsonFile)

def findItem():
	items=cmds.ls('*item_*', recursive=True)
	if len(items)<1:
		alert('This file contains no prop whose name starts "item_..."')
		return
	if len(items)>1:
		alert("WARNING!!!\n more than one object named 'item_...'\n using %s , ignoring others" %item)
	print('found SA item:%s'%items[0])
	return(items[0])

def findRigsInScene():
	global penguinSet,puffleSet,propSet
	rigsInScene=[]
	rigs=cmds.ls('*Skeleton_Selection','*:*Skeleton_Selection',type='objectSet')
	for rig in rigs:
		rigsInScene+=[rig]
		print 'found rig: %s'%rig
		if ('Penguin_') in rig:
			penguinSet=rig
		if ('Puffle_') in rig:
			puffleSet=rig
		if ('SA')in rig:
			propSet=rig
	if len(rigsInScene)==0:
		raise Warning('WARNING: no "<actor>_Skeleton_Selection" sets found.')
	return rigsInScene

def generateItemJson(item):
	global slotsToShow,itemId,slotToHide,slotsToHide
	item=stripNamespace(item)
	print 'generateItemJson(%s)'%item
	itemSlot=item.split('_')[2]
	if not itemSlot.startswith('SA'):
		raise Warning('This file contians a prop item whose slot does not begin with "SA"')
	itemId=item.split('_')[3]
	if not itemId.startswith('SA'):
		if not itemSlot==('SAitem'):
			print('This file contains a %s item whose ID number does not begin with "SA", this ID may duplicate an inventory item.'%itemSlot)
	#build prop item JSON
	meshName=item+'.mmf'
	#if prop item slot is NOT 'SA item', then set slotToHide
	slotToHide =itemSlot.lstrip('SA')
	if slotToHide=='item':
		textureName=item+'.png'
		slotToHide=''
		slotsToHide='{}'
	else:
		textureName=item.replace('SA','')
		slotsToHide='{"slotName":"%s","frameNumber":1}'%slotToHide
	slotsToShow='{"slotName":"animationItem","frameNumber":1}'
	propJsonString=('{"%s":{"colorTexture":"%s","mesh":"%s","slotName":"animationItem"}}' %(itemId,textureName,meshName))
	return (propJsonString)

def generateRigJsonObjs(rigsInScene):
	print'generateRigJsonObjs()...'
	global animDataHeroPropString,animDataPuffleString,animDataPenguinString,scenePath
	rigJsonObjs=[]
	for rig in rigsInScene:
		if(':') in rig:
			rig=rig.split(':')[1]#strip namespace
		charType=rig.split('_')[0].lower()
		sceneName=os.path.basename(scenePath)
		nameSplit = sceneName.split('_')
		if len(nameSplit)== 5:
			nameKey = nameSplit[1] + nameSplit[2] + nameSplit[4]
		elif len(nameSplit)== 6:
			nameKey = nameSplit[1] + nameSplit[2] + nameSplit[4] + nameSplit[5]
		else:
			raise Warning( "This scene file is not named correctly.")
		animName=sceneName.replace('.ma','')
		animName=animName.replace((animName.split('_')[0]),charType)#match charType in animName to rig
		if charType.lower()=='puffle':
			mmaExportDir=cpGetAS3Folder.getPuffleAnimationFolder()
		else:
			mmaExportDir=cpGetAS3Folder.getAnimationFolder()
		#logic for heroProp name
		animationURL=mmaExportDir+animName+'.mma'
		# baseNameKey=defaultNameKey()
		# rigNameKey=charType+baseNameKey
		rigNameKey=defaultNameKey()
		pathName = cmds.file(query=True, sn=True)
		faceDegreesAtStart=0
		startFrame = cmds.playbackOptions(query= True, min=True)
		endFrame = cmds.playbackOptions(query=True, max=True)
		frameRange = (endFrame - startFrame)
		fps = cmds.currentUnit(query=True, time=True)
		if fps == 'ntsc':
			duration = (frameRange * 33.3)
		elif fps == 'film':
			duration = (frameRange * 41.708)
		animationMode=0
		frameSkip=1
		rigJsonObj=('{"%s":{"sceneName":"%s","faceDegreesAtStart": "%s","startFrame": "%s","duration": "%s","animationURL": "%s","animationMode": "%s","frameSkip": "%s","endFrame": "%s"}}'%(rigNameKey,scenePath,faceDegreesAtStart,startFrame,duration,animationURL,animationMode,frameSkip,endFrame))
		if charType=='penguin':
			animDataPenguinString=rigJsonObj
		if charType=='puffle':
			animDataPuffleString=rigJsonObj
		if charType=='item':
			animDataHeroPropString=rigJsonObj
		rigJsonObjs+=[rigJsonObj]
	return rigJsonObjs

def generateComplexAnimDataJson():
	print 'generateComplexAnimDataJson()...'
	extraAnims=''
	SANameKey=defaultNameKey()
	title=SANameKey
	item=findItem()
	print'item:%s'%item
	itemId=item.split('_')[3]
	#prompt user for sync? chain?
	sync=1
	chain=0
	animationItem=itemId
	slotsToShowJson='[%s]'%slotsToShow
	slotsToHideJson='[%s]'%slotsToHide
	extraAnimsJson='[%s]' %extraAnims
	complexAnimDataJsonString=('{"%s":{"sceneName":"%s","title":"%s","chain":%i,"animationItem":"%s","slotsToShow":%s,"slotsToHide":%s,"extraAnims":%s}}'%(SANameKey,scenePath,title,chain,itemId,slotsToShowJson,slotsToHideJson,extraAnimsJson))
	return(complexAnimDataJsonString)

def exportMmf(item):
	cmds.currentTime(1, edit=True)
	controls=cmds.ls('*Controls_Selecti0on','*:*Controls_Selection',type='objectSet')
	cmds.select(controls)
	cmds.setKeyframe(controls)
	itemName=stripNamespace(item)
	charType=item.split('_')[1]
	mmfPath=('%s/%s/%s/mesh/animationItem/%s.mmf'%(publishRoot,avatarDir,charType,itemName))
	print('exporting %s'%mmfPath)
	#if it exists, check it out
	if os.path.exists(mmfPath):
		print('founf %s , checkign out...'%mmfPath)
		AlienbrainMaya.checkOutFile(mmfPath,comment=abCheckoutComment)
	cmds.select(item)
	#bindpose this mf
	currentFrame = cmds.currentTime(query=True)
	cmds.currentTime(-5, edit=True)
	cpBindPose.setPenguinBind()
	#export mmf
	try:
		cmds.file(mmfPath, force=True, options=mmfExportOptions, typ="Alpine Model", pr=True, es=True)
	except:
		print('ERROR exporting %s'%mmfPath)
	AlienbrainMaya.checkInFile(mmfPath)	 
	# back to current frame
	cmds.currentTime(currentFrame, edit=True)

def exportMma(rig):
	sceneName=os.path.basename(scenePath)
	sceneNameCharType=sceneName.split('_')[0]
	rigBaseName=stripNamespace(rig)
	charType=rigBaseName.split('_')[0]
	animName=sceneName.replace('.ma','')
	animName=animName.replace((animName.split('_')[0]),charType)#match charType in animName to rig
	mmaPath='%s/%s/%s/animation/%s.mma'%(publishRoot,avatarDir,charType,animName)
	print('export: %s from %s'%(mmaPath,sceneName))
	if os.path.exists(mmaPath):
		print('found %s , checkign out...'%mmaPath)
		AlienbrainMaya.checkOutFile(mmaPath,comment=abCheckoutComment)
	cmds.select(rig)
	try:
		cmds.file(mmaPath, force=True, options=mmaExportOptions, typ="Alpine Animation", pr=True, es=True)
		print('exportMma:%s...'%rig)
	except:
		print('ERROR exporting %s'%mmaPath)
	AlienbrainMaya.checkInFile(mmaPath)

#############################################################################
#MAIN
# export item mmf
# export each rigs mma
# generate the json
def exportComplexAnimation():
	baseNameKey=defaultNameKey()
	item=findItem()
	propJsonString=generateItemJson(item)
	rigsInScene=findRigsInScene()
	rigJsonObjs=generateRigJsonObjs(rigsInScene)
	complexAnimDataJsonString=generateComplexAnimDataJson()
	print'--------complex animtion export--------'
	#export the json
	if itemId!='undefined':
		if cmds.confirmDialog(m='export prop?', b=['OK','No'])=='OK':
			exportMmf(item)
			exportJsonObj(propJsonString,itemDataAnimationItemFile)

	if animDataPenguinString !='undefined':
		exportMma(penguinSet)
		#print'export%s'%animDataPenguinString
		exportJsonObj(animDataPenguinString,penguinAnimDataFile)

	if animDataPuffleString !='undefined':
		exportMma(puffleSet)
		#print'export%s'%animDataPuffleString
		exportJsonObj(animDataPuffleString,puffleAnimDataFile)

	if animDataHeroPropString !='undefined':
		exportMma(propSet)
		#print'export%s'%animDataHeroPropString
	 	exportJsonObj(animDataHeroPropString,heroPropAnimDataFile)
	exportJsonObj(complexAnimDataJsonString,complexAnimDataFile)
	# print''
	# print'propJsonString:%s'%propJsonString
	# print''
	# print'animDataPenguinString:%s'%animDataPenguinString
	# print''
	# print'animDataPuffleString:%s'%animDataPuffleString
	# print''
	# print'complexAnimDataJsonString:%s'%complexAnimDataJsonString