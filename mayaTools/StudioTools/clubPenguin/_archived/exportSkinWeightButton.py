'''
exportSkinWeightButton.py
	a tool for exporting WGT files
	Logan Bender <Logan.X.Bender.-ND@email.disney.com> 
	8.21.2012
'''
import maya.cmds as cmds
import skin
import os


def exportWgtFile():
	items=cmds.ls( selection=True )
	if len(items)>1:
		print ('!!!ERROR multiple meshes selected')
	item=items[0]
	sourceFilePath= os.path.splitext(cmds.file(q=True, sn=True))[0]
	if sourceFilePath.endswith('_rig'):
		sourceFilePath=sourceFilePath.rstrip('_rig')
	wgtPath=sourceFilePath+'.wgt'
	print('export:%s as %s ...'%(item,wgtPath))
	try:
		meshSkin = skin.Skin(item)
		meshSkin.writeWeightsToFile(wgtPath)
		print('exported %s'%wgtPath)
	except:
		print('!!!ERROR writing %s. You may need to check out the fiel form alien brain.? '%wgtPath)

def importPengin():
    cmds.file('Z:/pim/Maya/rig/penguin/Penguin_Rig_a.ma', i=True, type='mayaAscii', ra=False, rpr='Penguin_Rig_a', options='v=0', loadReferenceDepth='all')
    
#button window
def show_wgtExport_window():
	global wgtExport_window
	wgtExport_window = cmds.window( title='export wgt from selection', iconName='wgtExport_window', widthHeight=(200,50), tlb = True)
	cmds.columnLayout( adjustableColumn=True )
	cmds.button(label="import penguin", command="exportSkinWeightButton.importPengin()")
	cmds.button(label="export wgt: selection", command="exportSkinWeightButton.exportWgtFile()")
	cmds.text(label='')
	cmds.setParent( '..' )
	cmds.showWindow(wgtExport_window)