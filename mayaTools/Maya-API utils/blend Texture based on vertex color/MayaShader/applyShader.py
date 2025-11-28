# Setup Vertex Color Blend Shader
import os,sys
import maya.mel as mel
import maya.cmds as cmds

shaderPath = "D:/DropBox/ZbrushFile/TransferMap/Utilities/blend Texture based on vertex color/MayaShader/vertexColorTextureBlend.cgfx"
#shaderPath = "/Users/goswc001/Dropbox/ZbrushFile/TransferMap/Utilities/blend Texture based on vertex color/MayaShader/vertexColorTextureBlend.cgfx"

def loadCgFxPlugin():
    try:
        cmds.loadPlugin("/Applications/Autodesk/maya2014/Maya.app/Contents/MacOS/plug-ins/cgfxShader.bundle")
    except:
        pass
    try:
        cmds.loadPlugin("C:/Program Files/Autodesk/Maya2014/bin/plug-ins/cgfxShader.mll")
    except:
        pass

def setTextureTiling(shaderName):
    shaderName = "cgfxShader1"
    properties = [".Texture1",".Texture2",".Texture3",".BaseTexture"]
    for i in xrange(len(properties)):
        fileNode = cmds.listConnections(shaderName+properties[i],d=True,s=True)[0]
        texture2dNode = cmds.listConnections(fileNode+".repeatUV",d=True,s=True)[0]
        cmds.connectAttr(texture2dNode+".repeatU",shaderName+".UVMultiplier"+str(i+1),force=True)    
               
def applyShader(shaderPath):
    loadCgFxPlugin()
    if(not shaderPath == ""):
        if(os.path.isfile(shaderPath)):
            object = cmds.ls(sl=True)
            if(not object[0] == ""):            
                shaderName = cmds.shadingNode('cgfxShader',asShader = True)
                shaderEngine = cmds.sets(name= shaderName+"SG",renderable=True,noSurfaceShader=True,empty=True);
                cmds.connectAttr(shaderName+".outColor", shaderEngine+".surfaceShader",f=True)
                cmds.select(object[0])
                cmds.sets(e=True,forceElement=shaderEngine)
                cmds.cgfxShader(shaderName,e= True,fx=shaderPath)
                colorSetName = cmds.polyColorSet(colorSet="colorSet",create=True,clamped=0,rpt="RGBA")
                try:
                    mel.eval("AEcgfxShader_vertexAttributeChoice "+shaderName+" 2 \"color:"+colorSetName[0]+"\";")
                except:
                    cmds.setAttr(shaderName+".vertexAttributeSource",type="stringArray 3" "position" "uv:map1" "color:"+ colorSetName[0])
                setTextureTiling(shaderName)
                    
            else:
                print("Please select an object in viewport")
        else:
            print("Shader file does not exist")
    else:
        print("Please provide shader path")

applyShader(shaderPath)












