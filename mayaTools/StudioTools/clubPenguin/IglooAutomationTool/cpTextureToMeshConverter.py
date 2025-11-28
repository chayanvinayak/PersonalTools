##########################################
#    CP Texture To Mesh Converter
#    matt.antoski@disney.com
#
##########################################


import maya.cmds as cmds
import maya.mel as mel



class cpTextureToMeshConverter():
    mel.eval('source "Z:/Art_Tools/maya/python/clubPenguin/IglooAutomationTool/mayaHackedScripts/createTextureToGeom.mel"')
    mel.eval('source "Z:/Art_Tools/maya/python/clubPenguin/IglooAutomationTool/mayaHackedScripts/textureToGeomApplyColor.mel"')
    mel.eval('source "Z:/Art_Tools/maya/python/clubPenguin/IglooAutomationTool/mayaHackedScripts/performTextureToGeom.mel"')
    
    



def convertTextureToMesh(alphaPath):
    "makes a image plane at the texture dimensions and then converts the texture to mesh."
            
   
            
    if os.path.exists(alphaPath):
        
        #remove redundant shader
        if cmds.objExists("tempAlphaConverterShader0"):
            cmds.delete("tempAlphaConverterShader0")
        if cmds.objExists("tempAlphaConverterShader1"):
            cmds.delete("tempAlphaConverterShader1")
        
        img = Image.open(alphaPath)
        width, height = img.size
        #need to dimension conversion here...
        imagePlane = cmds.polyPlane(n="pngImagePlane", w=width, h=height)
        #cmds.select(imagePlane)
        #createTextureToGeom( "Z:/Art_Tools/maya/python/clubPenguin/IglooAutomationTool/icons/tempAlpha.png", "", "setTextureToGeomValues", 1 )
        #mel.eval('optionVar -stringValue textureToGeomInputFileOV ($folderName[0] + "/" + $textureFile + ".png")')
        cmds.optionVar( sv=('textureToGeomInputFileOV', alphaPath))
        mel.eval('performTextureToGeom 0')
        cmds.optionVar( remove='defaultTriangles' )
        
        cmds.hyperShade(objects="tempAlphaConverterShader0")
        
        crapFaces = cmds.ls(sl=True)
        cmds.delete(crapFaces)
        cmds.ungroup(imagePlane)
        cmds.select("tempAlpha")
        cmds.delete(ch=True)        
        cmds.delete(imagePlane)
        cmds.select(d=True,all=True)
        cmds.select("tempAlpha")
        cmds.hyperShade( assign="iglooItem_Shader")
                           
    else:
        cpEH.cpError(errorMessage="No Texture file in scene! Please load a texture file.", cfmdialog=True, runtimeError=True)