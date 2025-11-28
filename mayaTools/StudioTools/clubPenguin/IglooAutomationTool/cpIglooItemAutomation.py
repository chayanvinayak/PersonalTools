##################################################
#        Igloo Item Automation    
#        matt.antoski@disney.com
#        03/11/2013
#
##################################################

import maya.cmds as cmds
import maya.mel as mel
import cpErrorHandler as cpEH
import os
from PIL import Image

IMGPREVIEW_PATH = "Z:/Art_Tools/maya/python/clubPenguin/IglooAutomationTool/icons/imagePreview.png" 
IMG_PATH = "Z:/Art_Tools/maya/python/clubPenguin/IglooAutomationTool/icons/"
LOG_PATH = "Z:/Art_Tools/maya/python/clubPenguin/IglooAutomationTool/logs/log.txt"
TEMP_IMAGE_PATH = 'Z:/Art_Tools/maya/python/clubPenguin/IglooAutomationTool/icons/temp.png'
TEMP_IMAGE_ALPHA_PATH = 'Z:/Art_Tools/maya/python/clubPenguin/IglooAutomationTool/icons/tempAlpha.png'

#Hacked Mel Scripts
CREATETEXTURETOGEOM_SOURCEPATH = 'Z:/Art_Tools/maya/python/clubPenguin/IglooAutomationTool/mayaHackedScripts/createTextureToGeom.mel'
TEXTURETOGEOMAPPLYCOLOR_SOURCEPATH = 'Z:/Art_Tools/maya/python/clubPenguin/IglooAutomationTool/mayaHackedScripts/textureToGeomApplyColor.mel'
PERFORMTEXTURETOGEOM_SOURCEPATH = 'Z:/Art_Tools/maya/python/clubPenguin/IglooAutomationTool/mayaHackedScripts/performTextureToGeom.mel'


def logger():
    pass

def furnitureJSONHandler(itemID,):
    "function be used as validation - not sure if we're writing to this or not."
    pass

def imagePreviewer(imagePath):
    
    #constrain the width using PIL  
    if imagePath:      
                
        img = Image.open(imagePath)
        width, height = img.size
        
        uiWidth = 300
        if width >= 300:
            uiHeight = height/(width/uiWidth)
        else:
            uiHeight = height*(uiWidth/width)
        
        if uiHeight >= 300:
            pass            
            
        #create the temp image
        tempImagePath = (IMG_PATH+"temp.png")        
        resized_image = img.resize((uiWidth, uiHeight), Image.ANTIALIAS)
        resized_image.save(tempImagePath)
        #create the alpha image
        tempAlphaPath = (IMG_PATH+"tempAlpha.png")   
        tempImg = Image.open(imagePath)
        
        if tempImg.mode in ('RGBA', 'LA') or (tempImg.mode == 'P' and 'transparency' in tempImg.info):
            alpha = tempImg.convert('RGBA').split()[-1]
            alpha.save(tempAlphaPath)                 
         
        cmds.columnLayout('rawPreview_CL',edit=True, w=uiWidth,h=uiHeight)                
        cmds.image('rawPreview_IMG',edit=True,image=tempImagePath)        
    else:
        pass

def convertTextureToMesh(alphaPath):
    "makes a image plane at the texture dimensions and then converts the texture to mesh."
            
    mel.eval('source "Z:/Art_Tools/maya/python/clubPenguin/IglooAutomationTool/mayaHackedScripts/createTextureToGeom.mel"')
    mel.eval('source "Z:/Art_Tools/maya/python/clubPenguin/IglooAutomationTool/mayaHackedScripts/textureToGeomApplyColor.mel"')
    mel.eval('source "Z:/Art_Tools/maya/python/clubPenguin/IglooAutomationTool/mayaHackedScripts/performTextureToGeom.mel"')
            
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
    
def importMain():
    
    def objHandler(fileName):
        objMeshes = cmds.file(fileName, i=True, returnNewNodes=True)
        return objMeshes
    
    def xmlHandler(fileName):
        #parse the xml file
        pass
    
    def pngHandler(fileName):
        "create a shader"
        #shader check
        
        if cmds.objExists("iglooItem_Shader"):
            cmds.delete("iglooItem_Shader")
        if cmds.objExists("iglooItem_Texture"):
            cmds.delete("iglooItem_Texture")        
        
        material = cmds.shadingNode('lambert', asShader=True, n='iglooItem_Shader')
        fileNode = cmds.shadingNode('file', asTexture=True, n='iglooItem_Texture')
        cmds.setAttr((fileNode+".fileTextureName"),fileName, type="string")
        cmds.connectAttr((fileNode+".outColor"),(material+".color"),f=True)
        cmds.connectAttr((fileNode+".outTransparency"),(material+".transparency"),f=True)
        
        return fileNode        
    
    objFilePath = cmds.textFieldButtonGrp('obj_TFG',q=True,tx=True)
    xmlFilePath = cmds.textFieldButtonGrp('xml_TFG',q=True,tx=True)
    pngFilePath = cmds.textFieldButtonGrp('png_TFG',q=True,tx=True)    
  
    if objFilePath and pngFilePath:
        pass
        return True
    elif pngFilePath:
        print "importing PNG file..."        
        pngHandler(pngFilePath)
        return True
    elif objFilePath:
        print "importing obj file..."
        cmds.file("")
        return True
    elif objFilePath == "" and pngFilePath == "":
        cpEH.cpWarning(message="No object in text field! Please browse for a file before import.", cfmdialog=True)
        return False
    
def getFileDir(textField):
    "get the directory and append it to the text field group"
    
    if textField == "obj_TFG":
        objFilters = "Object Files (*.obj);;All Files (*.*)"
        objfiles = cmds.fileDialog2(fileFilter=objFilters,fileMode=1)
        cmds.textFieldButtonGrp('obj_TFG',e=True,tx=objfiles[0])
    elif textField == "png_TFG":
        pngFilters = "PNG Files (*.png);;All Files (*.*)"
        pngfiles = cmds.fileDialog2(fileFilter=pngFilters,fileMode=1)
        cmds.textFieldButtonGrp('png_TFG',e=True,tx=pngfiles[0])
        imagePreviewer(pngfiles[0])
    elif textField == "xml_TFG":
        pngFilters = "XML Files (*.xml);;All Files (*.*)"
        pngfiles = cmds.fileDialog2(fileFilter=pngFilters,fileMode=1)
        cmds.textFieldButtonGrp('xml_TFG',e=True,tx=pngfiles[0])        

def ui_modelingTab(parentTab):
    "Modeling Tab for the UI"
    modelingTab = cmds.columnLayout('Modeling', parent=parentTab)    

    cmds.columnLayout()
    cmds.text(font="boldLabelFont",l="Igloo Item Automation\n")
    cmds.text(label="Obj File:")
    cmds.textFieldButtonGrp('obj_TFG',bl='Browse',bc='getFileDir("obj_TFG")')
    cmds.text(label="XML File:")
    cmds.textFieldButtonGrp('xml_TFG',bl="Browse",bc='getFileDir("xml_TFG")')
    cmds.text(label="Png File:")
    cmds.textFieldButtonGrp('png_TFG',bl="Browse",bc='getFileDir("png_TFG")')
    cmds.text(label="")
    cmds.setParent("..")
    
    cmds.columnLayout('rawPreview_CL',w=300,h=190)
    cmds.text(l="Raw Image Preview")
    cmds.image('rawPreview_IMG',image=IMGPREVIEW_PATH)    
    cmds.setParent("..")    
    
    cmds.columnLayout()
    cmds.button(l='Import',c='importMain()',w=100)
    cmds.button(l='Convert',c='convertTextureToMesh(TEMP_IMAGE_ALPHA_PATH)',w=100)
    cmds.button(l='Export Selection',c='',w=100)
    cmds.setParent()   
    
    cmds.setParent(modelingTab)       
    
def ui_animationTab(parentTab):
    "Animation Tab for the UI"
    
    animationTab = cmds.columnLayout('Animation', parent=parentTab)    

    cmds.columnLayout()
    cmds.text(font="boldLabelFont",l="Item Animation Automation\n")
    cmds.text(l="Rotation Animation\n")
    cmds.text(l="Convex-Hull Sprite Mix\n")
    cmds.text(l="Joint Animation\n")    
    cmds.setParent("..")    

def ui_main():
    "Main UI"    
    
    if(cmds.window('Igloo_Item_Automation', q=True, ex=True)):
        cmds.deleteUI('Igloo_Item_Automation', window=True)
        
    win = cmds.window('Igloo_Item_Automation', title='Igloo Item Automation', toolbox=True, mb=True)
    
    #--FILE MENU-----------------------------------------------------
    #---file
    cmds.menu('Igloo_Item_Automation_fileMenu', label='File', tearOff=False, parent='Igloo_Item_Automation')  
    cmds.menuItem( label='Restore Defaults', parent='Igloo_Item_Automation_fileMenu', command='ui()' )
    cmds.menuItem( label='Export MMF', parent='Igloo_Item_Automation_fileMenu', command='' )
    #---tools
    cmds.menu('Igloo_Item_Automation_toolsMenu', label='Tools', tearOff=False, parent='Igloo_Item_Automation')
    cmds.menuItem( label='Animation Stuff blah blah', parent='Igloo_Item_Automation_toolsMenu', command='' )
    #---help menu
    cmds.menu('Igloo_Item_Automation_helpMenu', label='Help', tearOff=False, parent='Igloo_Item_Automation', enable=False)  
    cmds.menuItem( label='HelpMe', parent='Igloo_Item_Automation_helpMenu', command='' )
    cmds.menuItem( label='About', parent='Igloo_Item_Automation_helpMenu', command='' )
        
    #--main window-----------------------------------------------------
   
    
    form = cmds.formLayout()
    tabs = cmds.tabLayout(innerMarginWidth=5, innerMarginHeight=5)
    cmds.formLayout( form, edit=True, attachForm=((tabs, 'top', 0), (tabs, 'left', 0), (tabs, 'bottom', 0), (tabs, 'right', 0)) )
    
    ui_modelingTab(tabs)
    ui_animationTab(tabs)
    
    cmds.window(win, e=True, width=110, height=100)
    cmds.showWindow(win)
    
ui_main()