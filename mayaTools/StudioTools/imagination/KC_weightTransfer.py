import maya.cmds as cmds
import maya.mel as mel
import skin
startSkin = skin.Skin()
#JointBASE =( 'def_root', 'def_backbone', 'def_armBase', 'def_l_clavicle', 'def_l_shoulder', 'def_l_elbow', 'def_l_wrist', 'def_l_index_A', 'def_l_index_B', 'def_l_index_C', 'def_l_index_D', 'def_l_ring_A', 'def_l_ring_B', 'def_l_ring_C', 'def_l_ring_D', 'def_l_thumb_A', 'def_l_thumb_B', 'def_l_thumb_C', 'def_l_thumb_D', 'def_neck', 'def_head', 'def_r_clavicle', 'def_r_shoulder', 'def_r_elbow', 'def_r_wrist', 'def_r_index_A', 'def_r_index_B', 'def_r_index_C', 'def_r_index_D', 'def_r_ring_A', 'def_r_ring_B', 'def_r_ring_C', 'def_r_ring_D', 'def_r_thumb_A', 'def_r_thumb_B', 'def_r_thumb_C', 'def_r_thumb_D', 'def_hips', 'def_l_hip', 'def_l_hipFixBase', 'def_l_knee', 'def_l_ankle', 'def_l_ball', 'def_l_toe', 'def_r_hip', 'def_r_hipFixBase', 'def_r_knee', 'def_r_ankle', 'def_r_ball', 'def_r_toe')
sourcefileLink = "Z:/ThemePark/maya/scenes/character/avatar/female/model/Sourceweight"

def GetClothingMesh (*args):
	ClothingMeshsource = cmds.fileDialog2( fileMode = 1, cap = "Load Clothing Piece", dir = "Z:/ThemePark/maya/scenes/character/avatar", okc = "Selected Piece", fileFilter="Maya Ascii (*.ma)")
	cmds.file(ClothingMeshsource, force = True, i= True, ns = "ClothingImport")
	cmds.namespace( force = True, mv = ("ClothingImport", ":"))
	cmds.namespace( rm = "ClothingImport")



def defaultButtonPush(*args):
	#foldersourcesel = cmds.fileDialog2( fileMode= 1, dir = sourcefileLink, fileFilter="Maya Ascii (*.ma)")
	#cmds.textField( name, edit=True, text=foldersourcesel[0])
	foldersourcesel = cmds.fileDialog2( fileMode= 1, dir = sourcefileLink, fileFilter="Maya Ascii (*.ma)")
	cmds.textField( "kcwt_filepath", edit=True, text=foldersourcesel[0])


    
    
def defaultWeighting(*args):
    import skin
    reload(skin)
    selectedMeshes = cmds.ls( selection=True )
    weightsSkin = skin.Skin()
    weightsSkin.readWeightsFromFile('Z:/ThemePark/maya/scenes/character/avatar/female/model/female_base_body.wgt')
    
    weightsSkin.skinTargetMeshToSkinInfluences(selectedMeshes)
    newSkin = skin.Skin(selectedMeshes[0])
    weightsSkin.applySkinWeightsByPositionToTargetSkinInfluence(newSkin, 1)
    weightsSkin.applySkinWeightsByPositionToTargetSkinInfluence(newSkin, 1)


def Implimentation(*args):
	OriginalPath = cmds.textField("kcwt_filepath", q= True, text = True)
	Pathswap = OriginalPath[:-3]
	wgtFilevar = Pathswap + ".wgt"  
	folderCut= OriginalPath.split('/')
	fileNameshortMA = folderCut[-1]
	fileNameshort= fileNameshortMA.split('.')
	#newNamemesh = cmds.rename(fileNameshort[0], fileNameshort[0] + "new")
	fileNameshort = fileNameshort[0]
	referencedName = fileNameshort + "_" + fileNameshort
	
	ClothingPiece= cmds.file(OriginalPath, reference = True)
	print ClothingPiece
	cmds.select(referencedName, r=True)
	#cmds.select(JointBASE, add=True)
	#cmds.bindSkin(tsb=True)
	startSkin.readWeightsFromFile(wgtFilevar)
	startSkin.setMesh(referencedName)
	cmds.skinCluster(referencedName, startSkin.infs, maximumInfluences=2, toSelectedBones=True)
	startSkin.applySkinWeights()
	startSkin.applySkinWeights()
	
	SkinNew = mel.eval('findRelatedSkinCluster '+ fileNameshort) #test skin
	SkinOld = mel.eval('findRelatedSkinCluster '+ referencedName) #test skin
	
	cmds.copySkinWeights( ss = SkinOld, ds = SkinNew, noMirror=True ) #test skin
	
	cmds.select(referencedName)
	cmds.delete(ch=True)
	cmds.file( OriginalPath, rr=True )
	#cmds.delete(fileNameshort) #test skin
	#cmds.rename(newNamemesh, fileNameshort) #test skin
	cmds.delete(fileNameshort + "RNfosterParent1")

def ShowUI(*args):
	
	if (cmds.window('CopyWeightTransfer', exists=True)):
		cmds.deleteUI('CopyWeightTransfer')
	cmds.window('CopyWeightTransfer', title="KC_WeightTransfer", s= False)
	cmds.rowColumnLayout( numberOfColumns=3, columnAttach=(1, 'right', 0), columnWidth=[(1, 100), (2, 250)] )
	cmds.text(label='Reference FilePath')
	name = cmds.textField("kcwt_filepath")
	cmds.button( label='Source', command = defaultButtonPush )
	cmds.button(label='GetClothingMesh', command = GetClothingMesh),cmds.button(label='defaultWeighting', command = defaultWeighting),cmds.button(label='Transfer Weight', command = Implimentation)
	cmds.showWindow('CopyWeightTransfer')
