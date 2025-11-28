'''
cpComplexAnimationUI
a gui for cpComplexAnimationExport.py
Logan Bender <Logan.X.Bender.-ND@email.disney.com> 

10/25/2012
'''

import maya.cmds as cmds
import os
from functools import partial
import AlienbrainMaya
# maya shelf button

# import cpComplexAnimationUI
# reload(cpComplexAnimationUI)
# cpComplexAnimationUI.complexAnimationTool()

guiName='complexAnimationTool'
guiImagePath='Z:/Art_Tools/maya/python/clubPenguin/complexAnimationTool.jpg'
avatarBaseDir='Z:/pim/Maya/avatars'
abCheckoutComment="Automated check-out from cpComplexAnimationUI Tool"
rootPath='z:/pim/Maya/avatars'
blue_color=(0,0,0.3)
red_color=(0.3,0,0)
green_color=(0,0.3,0)
yellow_color=(0.3,0.3,0)
#functions______________________________________________________

def alert(string):
	cmds.confirmDialog(message=string, button=['Ok'] )

def buildFileList(ext, folder):
	import os
	print('building list of %s in %s'%(ext,folder))
	flist=[]
	plist=[]
	files=os.listdir(folder)
	for f in files:
		if f.endswith(ext):
			fileString=('%s'%f)
			plist+=([fileString])
	return(plist)


def buildFileListSub(ext, folder):
	import os
	print('building list of %s in %s and subfolders.'%(ext,folder))
	flist=[]
	plist=[]
	for (path, dirs, files) in os.walk(folder):
		for f in files:
			try:
				f=f.encode('ascii','replace')
			except:
				print('warning: UnicodeDecodeError: %s%s'%(path,f))
			if f.endswith(ext):
				if f in flist:
					 print('WARNING:duplicate %s %s\%s'%(ext,path,f))
					 continue
				pathString=('%s\%s'%(path,f))
				plist+=([pathString])
	return(plist)


def getItemSource(item,ext):
	"returns Maya sourcefile for parsed item name"
	import maya.cmds as cmds
	import os
	found=False
	if ext !='ma' and ext!='png':
		raise Warning('acceptable file types are "ma" and "png"')
		return
	print'getSource (%s)...'%item
	#item=item_charType_itemType_###_itemName
	if (len(item.split('_'))!=5):
		print('\t%s is not named correctly.'%item)
		return
	charType=item.split('_')[1].lower()
	itemType=item.split('_')[2]
	itemNum=item.split('_')[3]
	itemName=item.split('_')[4]
	if 'SA' in itemType:
		itemType='animationItem' 
	folder='%s/%s/mesh/%s'%(rootPath,charType,itemType)
	pathlist=buildFileList(ext,folder)
	for path in pathlist:
		if item in path:
			found=True
			print '\tfound source: %s'%path
			return path
	if not found:
		print'\tcould not find source'

def getJsonData(jsonFile):
	import os
	import json
	import AlienbrainMaya
	try:
		AlienbrainMaya.getLatest(jsonFile)
	except:
		print '#ERROR: %s does not exist'%jsonFile
	json_data=open(jsonFile)
	data = json.load(json_data)
	json_data.close()
	return data

def buildItemList(charType,slotName):
	folder=('%s/%s/mesh/%s'%(avatarBaseDir,charType,slotName))
	itemList=[]
	pathList=buildFileList('ma', folder)
	for path in pathList:
		fileName=os.path.basename(path)
		if len(fileName.split('_')) != 5:
			print '%s is not named correctly as an item'%fileName
			continue
		itemList+=[fileName]
	return itemList

def buildNewScene(*args):
	print 'buildNewScene()...'
	usePenguin=cmds.checkBox('penguin_cb',q=True,value=True)
	usePuffle=cmds.checkBox('puffle_cb',q=True,value=True)
	penguinRigPath='z:/pim/Maya/rig/penguin/Penguin_Rig_a.ma'
	puffleRigPath='z:/pim/Maya/rig/puffle/Puffle_Rig_a.mb'
	item=cmds.textScrollList('animationItem_tsl', q=True, si=True)
	if item==None:
		alert('Selecting a prop is required')
		return
	item=os.path.splitext(item[0])[0]
	itemPath=getItemSource(item,'ma')
	cmds.file(new=True, force=True)
	if usePenguin:
		#print 'reference: %s'%penguinRigPath
		AlienbrainMaya.getLatest(penguinRigPath)
		cmds.file(penguinRigPath, reference=True, force=True, namespace='anim')
	if usePuffle:
		#print 'reference: %s'%puffleRigPath
		AlienbrainMaya.getLatest(puffleRigPath)
		cmds.file(PuffleRigPath, reference=True, force=True, namespace='anim')
	AlienbrainMaya.getLatest(itemPath)
	cmds.file(itemPath, reference=True, force=True, namespace='prop')

def updateListFromRadioButton(*args):
	selectedRadioButton = cmds.radioCollection('prop_charType_rc',q=True,sl=True)
	#print selectedRadioButton
	if selectedRadioButton=='penguin_rb':
		penguinItems=buildItemList('penguin','animationItem')
		populateTextScrollList('animationItem_tsl',penguinItems)
	if selectedRadioButton=='puffle_rb':
		puffleItems=buildItemList('puffle','animationItem')
		populateTextScrollList('animationItem_tsl',puffleItems)

def buildExportedAnimList():
	import os
	import json
	reload(json)
	animList=[]
	jsonFilePath='z:/pim/build/3d/data/animDataComplex.json'
	data=getJsonData(jsonFilePath)
	for entry in data.keys():
		filePath=[data[entry]["sceneName"]][0]
		fileName=os.path.basename(filePath)
		animList+=[fileName]
	return animList

def populateTextScrollList(textSL,itemlist):
	#print 'populateTextScrollList(%s)...'% textSL
	#print '\t%s'%itemlist
	cmds.textScrollList(textSL,edit=True,ra=True)
	for item in itemlist:
		cmds.textScrollList(textSL,edit=True,append=item)

def openSelectedAnimation(*args):
	import AlienbrainMaya
	try:
		scene=cmds.textScrollList('exportedAnimList',q=True,si=True)[0]
	except:
		raise Warning ('Nothing is selected')
	jsonFilePath='z:/pim/build/3d/data/animDataComplex.json'
	data=getJsonData(jsonFilePath)
	for entry in data.keys():
		filePath=[data[entry]["sceneName"]][0]
		if scene in filePath:
			AlienbrainMaya.getLatest(filePath)
			AlienbrainMaya.checkOutFile(filePath,comment=abCheckoutComment)
			cmds.file(filePath, open=True, force=True)
			return
	print'%s not found'%scene
	return

def exportAll(*args):
	import cpComplexAnimationExport
	sceneName=cmds.file(q=True, sn=True)
	try:
		cpComplexAnimationExport.exportComplexAnimation()
	except:
		alert('%s\tExport failed. This scene may not be set up correctly. Try Cleaning up.'%sceneName)

#stolen from cpAnimationSceneVerify________________________________________

grey_CONSTANT = (0.5,0.5,0.5)
green_CONSTANT = (0.25,1.0,0.25)
red_CONSTANT = (1.0,0.25,0.25)
 
def asv_SetLabelPass(textLabel, value=None):
    if(cmds.text(textLabel, q=True, ex=True)):
        if value is None:
            cmds.text(textLabel, edit=True, label='Pass/Fail', bgc=grey_CONSTANT)
        elif(value==True):
            cmds.text(textLabel, e=True, label='Pass', bgc=green_CONSTANT)
        elif(value==False):
            cmds.text(textLabel, e=True, label='Fail', bgc=red_CONSTANT)
        else:
            cmds.text(textLabel, e=True, label='warn', bgc=(1.0,1.0,0.25)) 

def asv_checkPenguin(*args):
	print' asv_checkPenguin()...'

def asv_checkPuffle(*args):
	print' asv_checkPuffle()...'

def asv_checkProp(*args):
	print' asv_checkProp()...'


#define window____________________________________________________

def complexAnimationTool():

	#check if window exists
	if cmds.window(guiName, exists=True):
		cmds.deleteUI(guiName)

	window=cmds.window(guiName, title=guiName,minimizeButton=False , maximizeButton=False, sizeable=False)

	#main layout
	mainLayout=cmds.columnLayout('masterLayout',w=300)
	
	#banner image
	cmds.image(w=300,image=guiImagePath)

	#new complex animation
	newFrame=cmds.frameLayout(label='Build New Complex Animation Scene', cll=True,cl=True,parent=mainLayout,w=300)
	boxes=cmds.rowLayout(nc=3)
	cmds.text(label='Include rig(s):  ',parent=boxes)
	cmds.checkBox('penguin_cb',label='penguin',value=True,parent=boxes)
	cmds.checkBox('puffle_cb',label='puffle',parent=boxes)
	SAitemFrame=cmds.frameLayout(label='select prop', parent=newFrame,w=250)
	cmds.rowLayout(nc=2)
	cmds.radioCollection('prop_charType_rc')
	cmds.radioButton('penguin_rb', label='penguin',sl=True ,onc=updateListFromRadioButton)
	cmds.radioButton('puffle_rb', label='puffle',onc=updateListFromRadioButton)
	cmds.setParent('..')
	animationItemList=cmds.textScrollList('animationItem_tsl',parent=SAitemFrame)
	penguinItems=buildItemList('penguin','animationItem')
	populateTextScrollList('animationItem_tsl',penguinItems)
	cmds.button(label='build scene',parent=newFrame, h=50, c=buildNewScene)
	cmds.text(label='',parent=newFrame)

	#Load complex animation
	loadAnimFrame=cmds.frameLayout(label='Load Existing Complex Animation', cll=True,cl=True,w=300,parent=mainLayout)
	cmds.text(label='Exported Compelx Animations', parent=loadAnimFrame)
	exportedAnimList=cmds.textScrollList('exportedAnimList')
	exportedAnims=buildExportedAnimList()
	populateTextScrollList(exportedAnimList,exportedAnims)
	cmds.button(label='open selected animation', c=openSelectedAnimation, parent=loadAnimFrame, h=30)
	cmds.text(label='', parent=loadAnimFrame)

	#open and cleanup
	cleanupFrame=cmds.frameLayout(label='Clean Up Complex Animation', cll=True,cl=True,w=300, parent=mainLayout)
	cmds.text(label='')
	cmds.rowColumnLayout(nc=2)

	cmds.button(label='Check Penguin', c=asv_checkPenguin)
	cmds.text('asv_checkPenguin')
	asv_SetLabelPass('asv_checkPenguin')

	cmds.button(label='Check Puffle', c=asv_checkPuffle)
	cmds.text('asv_checkPuffle')
	asv_SetLabelPass('asv_checkPuffle')

	cmds.button(label='Check Prop', c=asv_checkProp)
	cmds.text('asv_checkProp')
	asv_SetLabelPass('asv_checkProp')

	cmds.separator(h=20, style='none')
	#export buttons
	cmds.setParent(mainLayout)
	cmds.separator(h=20, style='none')
	cmds.text(label='Exporters:')
	cmds.button(label='export animations (and data)', w=300, parent=mainLayout)
	cmds.button(label='export prop item (mesh and data)', w=300, parent=mainLayout)
	cmds.button(label='export all json data', w=300, parent=mainLayout)
	cmds.button(label='export all animations, meshes and data', w=300,h=50, parent=mainLayout,ebg=True, bgc=green_color, c=exportAll)
	#launch UI
	cmds.showWindow(window)


