import maya.cmds as cmds
import maya.mel as mel

def hairAccessoryOffsets():
	import maya.cmds as cmds
	
	if cmds.window('hairOffWindow', query=True, exists=True):
		cmds.deleteUI('hairOffWindow', window=True)
	cmds.window('hairOffWindow', title='Hair Offsets')
	cmds.columnLayout('hairOffTopC')
	cmds.textFieldButtonGrp('accessoryField', label="Accessory", buttonLabel="Load", bc= importAccessory)
	cmds.textFieldButtonGrp('hairField',label="Hairstyle", buttonLabel="Load", bc= importHair)
	cmds.rowColumnLayout(nc=5)
	cmds.button(label="Read Offset from File", bgc=(.7,.5,.7), c= applyOffset)
	cmds.button(label="Write Offset to File", bgc=(.7,.7,.5), c= editOffFile)
	cmds.text(label='', w=8)
	cmds.button(label="Remove Accessory", c= removeAccessory)
	cmds.button(label="Remove Hairstyle", c= removeHair)
	cmds.showWindow('hairOffWindow')
	cmds.window('hairOffWindow', edit=True, w=425, h=80)
	cmds.spaceLocator(p= (0, 0, 0), name='head_joint_loc')
	cmds.move( 0,146.5373,0.3674,  rpr=True)
	cmds.viewFit( f= 0.02)

def importHair():
	addHair = cmds.fileDialog2(dir="Z:/ThemePark/maya/scenes/character/avatar/", fm=1, okc="Import")
	cmds.file(addHair[0], i=True, type="mayaAscii")
	cmds.textFieldButtonGrp('hairField', edit=True, text= addHair[0])
	meshPath = cmds.textFieldButtonGrp('accessoryField', query=True, text=True)
	accessoryFile = meshPath.split('/')[-1]
	accessory = accessoryFile.split('.')[0]
	cmds.select(accessory, r=True)
	
def	importAccessory():
	addAcc = cmds.fileDialog2(dir="Z:/ThemePark/maya/scenes/character/avatar/", fm=1, okc="Import")
	cmds.file(addAcc[0], i=True, type="mayaAscii")
	cmds.textFieldButtonGrp('accessoryField', edit=True, text= addAcc[0])
	accessoryFile = addAcc[0].split('/')[-1]
	accessoryMesh = accessoryFile.split('.')[0]	
	cmds.xform(accessoryMesh, sp=(0,146.537,0.367),  rp=(0,146.537,0.367))
	cmds.select(accessoryMesh, r=True)
	
def removeHair(args):
	hairText = cmds.textFieldButtonGrp('hairField', query=True, text=True)
	hairFile = hairText.split('/')[-1]
	hairMesh = hairFile.split('.')[0]
	cmds.delete(hairMesh)
	cmds.textFieldButtonGrp('hairField', edit=True, text= '')
	mel.eval('MLdeleteUnused')

def removeAccessory(args):
	accessoryText = cmds.textFieldButtonGrp('accessoryField', query=True, text=True)
	accessoryFile = accessoryText.split('/')[-1]
	accessoryMesh = accessoryFile.split('.')[0]
	cmds.delete(accessoryMesh)
	cmds.textFieldButtonGrp('accessoryField', edit=True, text= '')	
	mel.eval('MLdeleteUnused')
	
def editOffFile(args):	
	import json
	import os
	import sys
	import maya.cmds as cmds
	
	meshPath = cmds.textFieldButtonGrp('accessoryField', query=True, text=True)
	accessoryFile = meshPath.split('/')[-1]
	accessory = accessoryFile.split('.')[0]
	filePath = ((meshPath.split('.')[0]) + '.off')
	hairPath = cmds.textFieldButtonGrp('hairField', query=True, text=True)
	hairFile = hairPath.split('/')[-1]
	hairstyle = hairFile.split('.')[0]
	hairmmf = (hairstyle + ".mmf")
	accessoryOff = (accessory + ".off")
		
	tz = ((cmds.getAttr((accessory + ".translateX"))) * -1) #.01
	tx = (cmds.getAttr((accessory + ".translateY"))) #.01
	ty = ((cmds.getAttr((accessory + ".translateZ"))) * -1) #.01
	rz = (cmds.getAttr((accessory + ".rotateX")))
	rx = (cmds.getAttr((accessory + ".rotateY"))) 
	ry = ((cmds.getAttr((accessory + ".rotateZ"))) *-1)
	sx = cmds.getAttr((accessory + ".scaleX"))
	sy = cmds.getAttr((accessory + ".scaleY"))
	sz = cmds.getAttr((accessory + ".scaleZ"))
	
	if not os.path.exists(filePath):
		data ={accessoryOff:{'slot': 'hair', 'offsetFrom': 'mesh', 'options': {hairmmf:{'tx':tx, 'ty':ty, 'tz':tz, 'rx':rx, 'ry':ry, 'rz':rz, 'sx':sx, 'sy':sy, 'sz':sz}}}}
		with open(filePath, mode='w') as f:
			json.dump(data, f)
			f.close()	
	else:
		with open(filePath, mode='r') as f:
			data = json.load(f)
			f.close()		
		data[accessoryOff]['options'][hairmmf] = {'tx':tx, 'ty':ty, 'tz':tz, 'rx':rx, 'ry':ry, 'rz':rz, 'sx':sx, 'sy':sy, 'sz':sz}
		with open(filePath, mode='w') as f:
			json.dump(data, f)
			f.close()

def applyOffset(args):
	import json
	import os
	import maya.cmds as cmds
	
	meshPath = cmds.textFieldButtonGrp('accessoryField', query=True, text=True)
	accessoryFile = meshPath.split('/')[-1]
	accessory = accessoryFile.split('.')[0]
	accessoryOff = (accessory + ".off")
	filePath = ((meshPath.split('.')[0]) + '.off')
	hairPath = cmds.textFieldButtonGrp('hairField', query=True, text=True)
	hairFile = hairPath.split('/')[-1]
	hairstyle = hairFile.split('.')[0]
	hairmmf = (hairstyle + ".mmf")
	if os.path.exists(filePath):
		with open(filePath, mode='r') as f:
			data = json.load(f)
			f.close()
	else:
		print "There is no .off file for %s" % accessory
		sys.exit()
	if data[accessoryOff]['options'][hairmmf]:
		offsets = data[accessoryOff]['options'][hairmmf]
		tx = offsets['tx']
		ty = offsets['ty']
		tz = offsets['tz']
		rx = offsets['rx']
		ry = offsets['ry']
		rz = offsets['rz']
		sx = offsets['sx']
		sy = offsets['sy']
		sz = offsets['sz']
		cmds.setAttr((accessory + '.translate'), (-1 * tz),(tx),(-1 * ty))
		cmds.setAttr((accessory + '.rotate'), (rz),(rx),(-1 * ry))
		cmds.setAttr((accessory + '.scale'), sx, sy, sz)
	else:
		print "There are no set offsets for %s" % accessory
		sys.exit()