################################################## 
#        Mayafy Mortify to MMF converter   
#        matt.antoski@disney.com 
#        03/21/2013 
# 
################################################## 
import os,sys,re,inspect,pdb
#sys.path.append(r'C:\Program Files\Autodesk\Maya2012\Python\lib\site-packages')
#sys.path.append(r'Z:\Art_Tools\maya\python\clubPenguin\IglooAutomationTool')
import maya.cmds as cmds
import maya.OpenMaya as OpenMaya
import maya.OpenMayaAnim as OpenMayaAnim
new_path = "Z:/Art_Tools/maya/python/clubPenguin/IglooAutomationTool"
if not (new_path in sys.path):
    sys.path.append(new_path)
new_path = "Z:/Art_Tools/maya/python/clubPenguin"
if not (new_path in sys.path):
    sys.path.append(new_path)
    
import maya.cmds as cmds
import os,sys
sys.path.append("Z:/Art_Tools/python/Libs/2.6")
from PIL import Image
try:
	import cpErrorHandler
except ImportError:
	import cpErrorHandlerBACON as cpErrorHandler
			
import xml.etree.ElementTree as ET
import cpIglooXMLHandler as cpXML
reload(cpXML)

#MESH_SCALE = (1.0/128.0)
MESH_SCALE = (1.0/100.0)
EXPORT_XML = "exporter.xml"
IMAGE_TEMP_FILE = "iglooItemTemp.png"

def textFieldButtonGrp(*args,**kwargs):
    try:
        return cmds.textFieldButtonGrp(*args,**kwargs)
    except:
        pass

def getTexturePath(objPath=None):
    "returns the texture path in the obj file"
    if objPath == None:
        objPath = textFieldButtonGrp('iobj_TFG',q=True,tx=True)
    
    if objPath:       
        objRootPath = os.path.dirname(objPath)
        objFileName = os.path.basename(objPath)
        pngFileName = (objFileName.split(".")[0]+".png")
        pngRootPath = objRootPath.replace('meshcontent','cropchop')
        pngPath = (pngRootPath+"/"+pngFileName)       
        return pngPath
    else:
        return None
    
def tempTextureSwap():
    ""

def getPlanarMap(meshObj, imagePath):
    "CODE TO BE DELETED - NO LONGER IN USE"
    img = Image.open(imagePath)    
    width, height = img.size 

    cmds.ConvertSelectionToFaces(meshObj)
    sel = cmds.ls(sl=True)
    dimensions = cmds.xform(meshObj,q=True,bb=True)
    
    dimensionX = (dimensions[3]-dimensions[0])
    dimensionY = (dimensions[4]-dimensions[1])

    objCenterX = (dimensions[3]+dimensions[0])/2
    objCenterY = (dimensions[4]+dimensions[1])/2
    
    uScale = (dimensionX/width)
    vScale = (dimensionY/height)
    uvCenterX = (objCenterX/width)
    uvCenterY = (objCenterY/height)
  
    cmds.polyProjection( sel, type='Planar', md='z', ibd=True, imageScaleU=uScale, imageScaleV=vScale, imageCenterX=uvCenterX, imageCenterY=uvCenterY)
    
def scalePostionObject(meshObj,deviceScale=None):
    cmds.xform(meshObj,cp=True)    
    cmds.makeIdentity(meshObj, apply=True, rotate=True, translate=True, scale=False)
    worldPos = cmds.getAttr(meshObj+'.rotatePivot')
    cmds.move((-1*worldPos[0][0]), (-1*worldPos[0][1]), (-1*worldPos[0][2]),meshObj, ws=True)    
    cmds.makeIdentity(meshObj, apply=True, rotate=True, translate=True, scale=False)    
        
    if deviceScale:
        cmds.xform(scale=(deviceScale,deviceScale,deviceScale))
        cmds.makeIdentity(meshObj, apply=True, rotate=True, translate=True, scale=False)   


    boundingBox = cmds.xform(meshObj,q=True,bb=True)
    offsetX = (boundingBox[3]-boundingBox[0])/2
    offsetY = (boundingBox[4]-boundingBox[1])/2
    offsetZ = 0

    cmds.move(offsetX,(-1*offsetY),offsetZ,meshObj)
    #rotate is unknown

def getXMLPath(objPath):
    global xmlFilePath
    xmlFilePath = ''
    #start 3 levels up from the obj file path to start search for xml
    '''
    dirNames = objPath.split("/")
    startRootDir = ''
    
    for i in range(len(dirNames)-3):
        if i == 0:
            startRootDir += (dirNames[i])
        else:
            startRootDir += ("/"+dirNames[i])
    '''
    startRootDir = (objPath.split(".",1)[0]).replace("\\","/").rsplit("/",3)[0]
    print "ObjPath :"+ objPath
    print "Dir     : "+ startRootDir
    
    #list all files down from start root
    for (path, dirs, files) in os.walk(startRootDir):
        for f in files:
            if f == EXPORT_XML:      
                xmlFilePath = (path+"/"+f)
                break
    print "XMLfilePath : "+ xmlFilePath
    if xmlFilePath == '':
        return None
    else:
        return xmlFilePath
    
      
def getMMFPath(objPath):
    global mmfPath
    mmfPath = ''
    
    if objPath:       
        objRootPath = os.path.dirname(objPath)
        objFileName = os.path.basename(objPath)
        mmfFileName = (objFileName.split(".")[0]+".mmf")
        mmfRootPathTemp = objRootPath.replace('meshcontent','maya')
        mmfRootPath = mmfRootPathTemp.replace('flacontent/',"")
        mmfPath = (mmfRootPath+"/"+mmfFileName)
        
        return mmfPath
    else:
        return None

def readRegPointFromXml(objPath):
    xmlFile = getXMLPath(objPath)   
    print "XMLFile : " + xmlFile 
    if xmlFile:    
        filePathBaseName = os.path.basename(objPath)
        fileName = os.path.splitext(filePathBaseName)[0]  
        tX = cpXML.getTX(xmlFile, fileName)
        tY = cpXML.getTY(xmlFile, fileName)
        return (float(tX),float(tY))
    else:
        return None
    
def readselectionRectPointFromXml(objPath):
    xmlFile = getXMLPath(objPath)   
    print "XMLFile : " + xmlFile 
    if xmlFile:    
        filePathBaseName = os.path.basename(objPath)
        fileName = os.path.splitext(filePathBaseName)[0]  
        left = cpXML.getSelectionRectLeft(xmlFile, fileName)
        top = cpXML.getSelectionRectTop(xmlFile, fileName)
        right = cpXML.getSelectionRectRight(xmlFile, fileName)
        bottom = cpXML.getSelectionRectBottom(xmlFile, fileName)        
        return (float(left),float(top),float(right),float(bottom))
    else:
        return None    
    
def readOriginPointFromXml(objPath):
    xmlFile = getXMLPath(objPath)   
    print "XMLFile : " + xmlFile 
    if xmlFile:    
        filePathBaseName = os.path.basename(objPath)
        fileName = os.path.splitext(filePathBaseName)[0]  
        originX = cpXML.getOriginX(xmlFile, fileName)
        originY = cpXML.getOriginY(xmlFile, fileName)
        return (float(originX),float(originY))
    else:
        return None 
       
def repositionFromRegPoints(meshObj,objPath,regPoint=None):      
    xmlFile = getXMLPath(objPath)    
    if xmlFile:    
        filePathBaseName = os.path.basename(objPath)
        fileName = os.path.splitext(filePathBaseName)[0]
        if regPoint !=None:
            print "RegPoint :" + str(regPoint)
            tX = float(regPoint[0])
            tY = float(regPoint[1])
        else:
            tX = cpXML.getTX(xmlFile, fileName)
            tY = cpXML.getTY(xmlFile, fileName)

        scaleX = cpXML.getScaleX(xmlFile, fileName)
        scaleY = cpXML.getScaleY(xmlFile, fileName)
        selectionRectLeft = cpXML.getSelectionRectLeft(xmlFile, fileName)
        selectionRectTop = cpXML.getSelectionRectTop(xmlFile, fileName)
        selectionRectRight = cpXML.getSelectionRectRight(xmlFile, fileName)
        selectionRectBottom = cpXML.getSelectionRectBottom(xmlFile, fileName)
        cmds.makeIdentity( meshObj, apply=True, translate=True)
        "t values are where the object is located in the scene"
        cmds.move(float(selectionRectLeft)*1/100,(float(selectionRectTop)*-1/100),0,meshObj)        
        cmds.xform(meshObj,pivots=((float(tX)/100),(float(tY)*-1/100),0),ws=True)   
        #print "Mesh Name : " + meshObj + " : TX : " + str(tX) + " : TY : " + str(tY) + " : Pivot : " + str((float(tX)/100)) +"," +str((float(tY)*-1/100))   
        #print "Left : "+ str(selectionRectLeft) + " Top : " + str(selectionRectTop)+ " Right : " + str(selectionRectRight) + " Bottom : " + str(selectionRectBottom)
    else:
        #print "No XML - ObjPath : "+ str(objPath) + ", XmlPath : " + str(xmlFile)
        return None 

def autofillTextFieldPath(textField,objPath):
    "update the mmf text field path with suggested path derived from obj path"
    if objPath:
        rootFilePath = objPath.split(".obj")[0]
        if textField == 'emmf_TFG':
            mmfPath = getMMFPath(objPath)
            print "-----------"
            print mmfPath
            print "-----------"
            textFieldButtonGrp('emmf_TFG',e=True,tx=mmfPath)        
            return True
        if textField == 'ixml_TFG':
            xmlPath = getXMLPath(objPath)
            if xmlPath == None:                              
                textFieldButtonGrp('ixml_TFG',e=True,tx='<Please browse for XML file>')
            else:
                textFieldButtonGrp('ixml_TFG',e=True,tx=xmlPath)          
            return True
        if textField == 'emma_TFG':
            textFieldButtonGrp('emma_TFG',e=True,tx=(rootFilePath+".mma"))        
            return True
    else:
        return False

def importObj(objPath=None,batchMode=False,regPoint=None,imageHeight=None,deviceScale=None,assetType=None):    
    cmds.currentUnit(linear='meter')

    if objPath == None:
        objPath = textFieldButtonGrp('iobj_TFG',q=True,tx=True)

    meshes = cmds.file(objPath,i=True, returnNewNodes=True)
    objPath = objPath.replace("\\","/")
    objName,ext = objPath.rsplit("/",1)[-1].split(".")
    
    #materialName = objName + "_Shader"
    textureName = objName + "_Texture"
    fileName = getTexturePath(objPath)

    if fileName:
        #combine mesh hack
        if len(meshes)==4:
            mesh = cmds.polyUnite( meshes[0], meshes[2], n="mesh")
            cmds.delete(mesh[0],ch=True)
            cmds.rename(mesh[0],objName)
        else:
            cmds.delete(meshes[0],ch=True)
            cmds.rename(meshes[0],objName) 
        print "\n\n\nOBJNAME : "+objName + "\n\n"       
        cmds.select(objName)
        cmds.move(0,0,0,objName,absolute=True)

        # Mesh ShapeNode 
        mSel_mesh = OpenMaya.MSelectionList()
        mObj_mesh = OpenMaya.MObject()
        mDagPath_mesh = OpenMaya.MDagPath()
        mSel_mesh.add(objName)
        mSel_mesh.getDependNode(0,mObj_mesh)
        mSel_mesh.getDagPath(0,mDagPath_mesh)        
        mDagPath_mesh.extendToShape()
        mFnDagNod_mesh = OpenMaya.MFnDagNode(mDagPath_mesh)
        meshShapeNode = mFnDagNod_mesh.name()
        mObj_meshShapeNode = OpenMaya.MObject()
        mSel_mesh.add(meshShapeNode)
        mSel_mesh.getDependNode(1,mObj_meshShapeNode)
        mFnDependNode_meshShapeNode = OpenMaya.MFnDependencyNode(mObj_meshShapeNode)
        
        fileNode = cmds.shadingNode('file', asTexture=True, n=textureName)

        if assetType == 'megaMesh':
            #cmds.expression( s=fileNode+'.frameExtension = frame' )
            expression = cmds.expression(n="imageSequence",s=fileNode+'.frameExtension = frame',alwaysEvaluate=True )
            cmds.setAttr(fileNode+".useFrameExtension", True)
            print "MegaMesh expression " + expression

        
        dagModifier = OpenMaya.MDagModifier()
        materialName = objName+'_material'
        dagModifier.commandToExecute( 'shadingNode -asShader -name ' + materialName + ' lambert;' )
        shadingGroupName = objName+'_shadingGroup' 
        dagModifier.commandToExecute( 'sets -renderable true -noSurfaceShader true -empty -name ' + shadingGroupName + ';')
        dagModifier.commandToExecute( 'connectAttr -f ' + materialName + '.outColor ' + shadingGroupName + '.surfaceShader;' )
        dagModifier.commandToExecute( 'sets -edit -forceElement '+ shadingGroupName +' '+ objName + "Shape" )
        try:
            dagModifier.doIt()
        except:
            print "[ERROR] cpMayafy internal exception"
            os._exit( -1 )
        cmds.setAttr((fileNode+".fileTextureName"),fileName, type="string")
        cmds.connectAttr((fileNode+".outColor"),(materialName+".color"),f=True)
        cmds.connectAttr((fileNode+".outTransparency"),(materialName+".transparency"),f=True)    
        cmds.select(fileNode)
        
        print cmds.getAttr(materialName+".outColor")
        print cmds.getAttr(shadingGroupName+".surfaceShader")
        #expression -edit -alwaysEvaluate 1 expression1;s
        
        
        """
        # Creating Shading Node 

        mDGMod = OpenMaya.MDGModifier()       

        # 1397244228 is the typeId of Shading Engine.
        shadingGr = mDGMod.createNode(OpenMaya.MTypeId(1397244228))
        mDGMod.doIt()
        mFnDependNode_shadingGr = OpenMaya.MFnDependencyNode(shadingGr)

        mFn_lambertShader = OpenMaya.MFnLambertShader()
        mObj_lambertShader = mFn_lambertShader.create()
        mFnDependNode_shadingGr = OpenMaya.MFnDependencyNode(mObj_lambertShader)

        #material = cmds.shadingNode('lambert', asShader=True, n=materialName)
        fileNode = cmds.shadingNode('file', asTexture=True, n=textureName)
        cmds.setAttr((fileNode+".fileTextureName"),fileName, type="string")

        if assetType == 'megaMesh':
            #cmds.expression( s=fileNode+'.frameExtension = frame' )

            cmds.setAttr(fileNode+".useFrameExtension", 1)
            print cmds.getAttr(fileNode+".useFrameExtension")
            print cmds.getAttr(fileNode+".fileTextureName")
            cmds.refresh()
            #Dirty selection Hack
            cmds.select(fileNode)
            #cmds.select(fileNode, d=True)    
           
        #cmds.connectAttr((meshShapeNode+".instObjGroups[0]"),(material+"SG.dagSetMembers[0]"),f=True) 
        #cmds.connectAttr((meshShapeNode+".instObjGroups[0]"),(mFnDependNode_shadingGr.name()+".dagSetMembers[0]"),f=True)
        
        # Assign Shading Group to the mesh
        print "Shading Group : " + mFnDependNode_shadingGr.name()
        print "Shape Node    : " + meshShapeNode
        print "Texture File  : " + fileName
        try:
            cmd = "sets -edit -forceElement %s %s" % (mFnDependNode_shadingGr.name(), meshShapeNode)
            OpenMaya.MGlobal.executeCommand(cmd)
        except:
            mPlugArray = OpenMaya.MPlugArray()
            mFnDependNode_meshShapeNode.getConnections(mPlugArray)
            mPlugArray_connections = OpenMaya.MPlugArray()
            mPlugArray[0].connectedTo(mPlugArray_connections,True,True)
            mDGMod.disconnect(mPlugArray[0],mPlugArray_connections[0])
            mDGMod.doIt()
            print sys.exc_info()
            cmd = "sets -edit -forceElement %s %s" % (mFnDependNode_shadingGr.name(), objName)
            OpenMaya.MGlobal.executeCommand(cmd)
                        
            
        cmds.connectAttr((material+".outColor"),(mFnDependNode_shadingGr.name()+".surfaceShader"),f=True)
        cmds.connectAttr((fileNode+".outColor"),(material+".color"),f=True)
        cmds.connectAttr((fileNode+".outTransparency"),(material+".transparency"),f=True)    
        
        """               
        print "------ Path ------"
        print objName
        print materialName
        print fileNode
        print fileName        

        mesh = objName
        #cmds.select(mesh)

        #scalePostionObject(mesh)
        if regPoint==None:
            regPoint = readRegPointFromXml(fileName)
        #if imageHeight==None:
        #File Name : C:/Users/cgoswami/AppData/Roaming/BACON/Local Store/working/new/ig_building_1_basicigloo_pythonEdit/en_US/all_platforms/cropchop/ios/flacontent/ig_building_1_basicigloo/ig_building_1_basicigloo.png
        
        im = Image.open(fileName)
        if assetType== "manyMesh":
            if imageHeight==None:
                #im = Image.open(jsflFileName)
                imageWidth, imageHeight = im.size
        else:
            #im = Image.open(jsflFileName)
            imageWidth, imageHeight = im.size
        print "File Name : " + fileName
        print "File Size : " + str(im.size)
        print "Old Reg Points : "+ str(regPoint)
        #fileName,regPoint = cropImage(fileName,regPoint)
        print "New Reg Points : "+ str(regPoint)
        
        left,top,right,bottom = readselectionRectPointFromXml(fileName)
        originX, originY = readOriginPointFromXml(fileName)
        placeMesh(mesh,regPoint,(left,top,right,bottom),(originX,originY),imageHeight,deviceScale)
        #fileName,regPoint = cropImage(fileName,regPoint)
        #repositionFromRegPoints(meshObj=mesh,objPath=objPath,regPoint=regPoint)

        
        #Setting UV's based on cropped image.
        #planerUV(mesh)
        '''
        if batchMode == False:  
            autofillTextFieldPath('emmf_TFG',objPath)
            autofillTextFieldPath('emma_TFG',objPath)
            autofillTextFieldPath('ixml_TFG',objPath)
        print "Returning Mesh : "+mesh
        '''
        return mesh
    
def placeMesh(mesh,regPoint,selectionRect,origin,imageHeight,deviceScale):   
    regPointX,regPointY = regPoint
    left,top,right,bottom = selectionRect
    originX,originY = origin
    
    print "Origin X : " + str(originX)
    print "Origin Y : " + str(originY)
    print "Selection Rectangle Left : " + str(left) 
    print "Selection Rectangle Top : " + str(top) 
    print "Selection Rectangle Right : " + str(right) 
    print "Selection Rectangle Bottom : " + str(bottom) 
    print "Registration Points : " + str(regPointX) + " : " + str(regPointY)
    print "Image Height : "+ str(imageHeight)


    scaleFactor = 1#1080.00/640.00
    cmds.scale(scaleFactor,scaleFactor,0,mesh)
    
    #posX = originX + left - regPointX + 0.00
    posX = left - regPointX + 0.00
    #posY = -( originY + top - regPointY  + imageHeight  + 0.00)
    posY = - ( top - regPointY + imageHeight + 0.00 )
    
    print "Position X : " + str(posX) 
    print "Position Y : " + str(posY)

    
    posX = posX/100.00
    posY = posY/100.00
    
    cmds.move(posX,posY,0,mesh)

''' This method is used to map UVs based on the projection of image'''
def planerUV(mesh):
    #mesh = "ig_furniture_360_clam_room_r2_v1_0016"
    mObjMesh = OpenMaya.MObject()
    mSel = OpenMaya.MSelectionList()
    mSel.add(mesh)
    mSel.getDependNode(0,mObjMesh)
    mItMeshPoly = OpenMaya.MItMeshPolygon(mObjMesh)
    numberOfFaces = mItMeshPoly.count()-1
    cmds.polyProjection(mesh+".f[0:"+str(numberOfFaces)+"]",ch=True,type="Planar",ibd=True,md="z")


''' This method is used to crop un-used pixels of an image and adjust registration point based on the cropping '''
def cropImage(imagePath, registrationPoint=(0,0)):    
    im = Image.open(imagePath)
    try:
        r,g,b,a = im.split()
        left,upper,right,lower = a.getbbox()
        tempImage = im.crop((left,upper,right,lower))
        originalImagePath = imagePath.split(".")[0] + "_Original" + "." + imagePath.split(".")[1]
        if not os.path.exists(originalImagePath):
            im.save(originalImagePath)
        newImagePath = imagePath
        tempImage.save(newImagePath)
        x = registrationPoint[0]
        y = registrationPoint[1]
        newRegistrationPoint = (float(x) - float(left),float(y)-float(upper))
        return newImagePath,newRegistrationPoint
    except:
        print "Could not find alpha channel in "+ imagePath
        return imagePath, registrationPoint

def exportSimpleMeshAsset(objPath,batchMode=False,deviceScale=None,assetType=None,save=1):
    # Step 1 : Import Mesh
    cmds.file(new=True,force=True)
    mesh = importObj(objPath=objPath,deviceScale=deviceScale,assetType=assetType)

    # Step 2 : Prepare for export Mmf
    objPath = objPath.replace("\\","/")
    fileName = objPath.split("/")[-1]
    fileName,extension = fileName.split(".")
    mmfFilePath = '/'.join(objPath.split("/")[0:-1]) + "/" + fileName + ".mmf"
    mmaFilePath = '/'.join(objPath.split("/")[0:-1]) + "/" + fileName + ".mma"
    print "OBJ Path : " + objPath
    print "MMF Path : " + mmfFilePath
    print "MMA Path : " + mmaFilePath
    cmds.select(mesh)
    #4. save maya scene
    if int(save)==1:
        maPath = mmfFilePath.replace(".mmf",".ma")
        print "MMF Path : " + mmfFilePath
        print "MA File : " +maPath 
        cmds.file(rename=maPath)
        print cmds.file(save=True,force=True,type="mayaAscii")
        print "File Saved"
    # Step 3 : Export Mmf
    try:
        exportObjectsToMMF(filePath= mmfFilePath)
    except:
        print "\n\nexportObjectsToMMF() : Failed Exporting MMF file"
        print inspect.stack()
        print "\n\n\n"
        print sys.exc_info()
        print "\n\n\n"
        
    if assetType == 'megaMesh':
        try:
            exportObjectsToMMA(filePath= mmaFilePath)
        except:
            print "\n\nexportObjectsToMMF() : Failed Exporting MMA file"
            print inspect.stack()
            print "\n\n\n"
            print sys.exc_info()
            print "\n\n\n"
         
def exportMegaMeshAsset(objPath,batchMode=False,deviceScale=None,assetType=None,save=1):   
    # Step 1 : Import Mesh
    cmds.file(new=True,force=True)
    mesh = importObj(objPath=objPath,deviceScale=deviceScale,assetType=assetType)

    # Step 2 : Prepare for export Mmf
    objPath = objPath.replace("\\","/")
    fileName = objPath.split("/")[-1]
    fileName,extension = fileName.split(".")
    mmfFilePath = '/'.join(objPath.split("/")[0:-1]) + "/" + fileName + ".mmf"
    mmaFilePath = '/'.join(objPath.split("/")[0:-1]) + "/" + fileName + ".mma"
    print "OBJ Path : " + objPath
    print "MMF Path : " + mmfFilePath
    print "MMA Path : " + mmaFilePath
    cmds.select(mesh)

    dir = objPath.rsplit("/",1)[0]
    pngPath = dir.replace("meshcontent","cropchop")
    print "PNG PATH : "+ pngPath
    files = os.listdir(pngPath)
    pngFiles = []
    basePath = re.sub( r'_[0-9]+$', '', fileName )
    print "Base Path "  + basePath
    frameNo = 0
    counter = 0

    #Step 3 : Finding out number of rotations and number of versions
    #   I contend that we don't actually care at all about rotations and versions, just how many frames this asset has
    for i in xrange(len(files)):
        if ".png" in files[i]:
            if re.search( basePath + '_[0-9]+\.png$', files[i] ) != None:
                pngFiles.append(files[i])
                fra = int( re.findall( r'[0-9]+\.png$', files[i])[0].replace(".png","")) + 1
                if fra>frameNo:
                    frameNo = fra

    frames = []
       
    for j in xrange(len(pngFiles)):
        item = pngFiles.pop()
        frames.append(item)

    frames.reverse()
    counter=len(frames)
        
    print "Counter :" + str(counter)    
    OpenMayaAnim.MAnimControl.setAnimationStartTime(OpenMaya.MTime(0))
    OpenMayaAnim.MAnimControl.setAnimationEndTime(OpenMaya.MTime(counter))
    OpenMayaAnim.MAnimControl.setMinMaxTime(OpenMaya.MTime(0),OpenMaya.MTime(counter))    
    
    #Step 4. save maya scene
    if int(save)==1:
        maPath = mmfFilePath.replace(".mmf",".ma")
        print "MMF Path : " + mmfFilePath
        print "MA File : " +maPath 
        cmds.file(rename=maPath)
        print cmds.file(save=True,force=True,type="mayaAscii")
        cmds.file(maPath,open=True,force=True)
        print "File Saved"
    
    cmds.select(all=True)
    #Step 5 : Export Mmf and Mma file
    try:
        cmds.currentTime(0)
        exportObjectsToMMF(filePath= mmfFilePath)
        print "MMF Exported"
        exportObjectsToMMA(filePath= mmaFilePath,startFrame=0,endFrame=counter)
    except:
        print "\n\nexportObjectsToMMF() : Failed Exporting MMF file"
        print inspect.stack()
        print "\n\n\n"
        print sys.exc_info()
        print "\n\n\n"
    
def compensateScale(dir,scaleFactor=0.593):    
    log = ""
    #Step 1 : Finding out number of rotations and number of versions
    mayaFiles = []
    for (path, dirs, files) in os.walk(dir):
        for i in xrange(len(files)):    
            if ((".ma" in files[i]) or (".mb" in files[i])) and not ((".swatches"in files[i]) or (".swatch"in files[i]) ):
                mayaFiles.append(path+"/"+files[i])

    for i in xrange(len(mayaFiles)):
        file = mayaFiles[i].replace("\\","/")
        print "File : " + file
        
        cmds.file(file,open=True,force=True)    
        cmds.select(all=True)
        objects = cmds.ls(sl=True)
        group = cmds.group()
        cmds.scale(0.593,0.593,0.593,group)
        cmds.ungroup()
        try:
            cmds.file(save=True)
        except:
            log += file  + "\r\n"
            
    print "Could not be saved : "
    print log
    


#------- Animation Export Case Specific Functions 


def objType(object):
    mSel = OpenMaya.MSelectionList()
    mObj = OpenMaya.MObject()
    mSel.add(object)
    mSel.getDependNode(0,mObj)
    return mObj.apiTypeStr()
    

def mtypeId(object):
    mObj = OpenMaya.MObject()
    mSelectionList = OpenMaya.MSelectionList()
    mSelectionList.add(object)
    mSelectionList.getDependNode(0,mObj)
    mFnDagNode = OpenMaya.MFnDagNode(mObj)
    mTypeId = mFnDagNode.typeId()
    return mTypeId.id()
    


def listJoints():
    dagIterator = OpenMaya.MItDag(OpenMaya.MItDag.kDepthFirst, OpenMaya.MFn.kJoint)
    dagNodeFn = OpenMaya.MFnDagNode()
    mObjJoints = []
    mDagPathJoints = []
    while( not dagIterator.isDone()):
        currentObj = dagIterator.currentItem()
        mDagPath_joint = OpenMaya.MDagPath()
        dagIterator.getPath(mDagPath_joint)
        
        mObjJoints.append(currentObj)
        mDagPathJoints.append(mDagPath_joint)
        
        dagNodeFn.setObject(currentObj)
        name = dagNodeFn.name()
        type = currentObj.apiTypeStr()
        path = dagNodeFn.fullPathName()
        dagIterator.next()
    return mObjJoints,mDagPathJoints


        
def attachLocator(mObjJoints):
    mObjLocators = []
    for i in xrange(len(mObjJoints)):
        
        mFnDagNodeJoint = OpenMaya.MFnDagNode(mObjJoints[i])
        jointName = mFnDagNodeJoint.fullPathName()
        locatorName =  jointName.replace("|","_")
        #print locatorName
        # Creating Locator
        # MTypeId of Locator shape node is : 1280262996
        mDagMod = OpenMaya.MDagModifier()
        mObjLocator = mDagMod.createNode(OpenMaya.MTypeId(1280262996))
        mDagMod.renameNode(mObjLocator, locatorName)
        mDagMod.doIt()
        
        mObjLocators.append(mObjLocator)
        
        
        mFnDagNode_joints = OpenMaya.MFnDagNode(mObjJoints[i])
        
        mDagPath_joint = mFnDagNode_joints.dagPath()
        mFnTransform_joint = OpenMaya.MFnTransform(mDagPath_joint)
        jointTranslation = mFnTransform_joint.getTranslation(OpenMaya.MSpace.kWorld)
        
        
        try:
            mFnDagNode_locator = OpenMaya.MFnDagNode(mObjLocator)        
            mDagPath_locator = mFnDagNode_locator.dagPath()
            mFnTransform_locator = OpenMaya.MFnTransform(mDagPath_locator)
            mFnTransform_locator.setTranslation(jointTranslation,OpenMaya.MSpace.kWorld)
        except:
            print sys.exc_info()
            mFnTransform_locator = OpenMaya.MFnTransform(mObjLocator)
            mFnTransform_locator.setTranslation(jointTranslation,OpenMaya.MSpace.kObject)        
            
    return mObjLocators
        
        
              
 
def lambertDiffuse(dir,diffuseVal):
    log = ""
    #Step 1 : Finding out number of rotations and number of versions
    mayaFiles = []
    for (path, dirs, files) in os.walk(dir):
        for i in xrange(len(files)):    
            if ((".ma" in files[i]) or (".mb" in files[i])) and not ((".swatches"in files[i]) or (".swatch"in files[i]) ):
                mayaFiles.append(path+"/"+files[i])    
    
    
    for i in xrange(len(mayaFiles)):
        file = mayaFiles[i].replace("\\","/")
        print "File : " + file
        
        cmds.file(file,open=True,force=True) 
        cmds.select(all=True)   
        objects = cmds.ls(sl=True)
        for object in objects:
            if objType(object) == "kLambert":
                print object
                cmds.setAttr(object + ".diffuse",1)
        try:
            cmds.file(save=True)
        except:
            log+= file + '\r\n'
    print "Couldn't save :"
    print log




def exportMMAFromPrimedMayaFile(dir):
    log = ""
    #Step 1 : Finding out number of rotations and number of versions
    mayaFiles = []
    for (path, dirs, files) in os.walk(dir):
        for i in xrange(len(files)):    
            if ((".ma" in files[i]) or (".mb" in files[i])) and not ((".swatches"in files[i]) or (".swatch"in files[i]) ):
                mayaFiles.append(path+"/"+files[i])    
    
    
    for i in xrange(len(mayaFiles)):
        file = mayaFiles[i].replace("\\","/")
        print "File : " + file
        
        cmds.file(file,open=True,force=True)    
        cmds.select(all=True)
        objects = cmds.ls(sl=True)
        animationObjects = []
        rotation = 0
        version = 0
        for i in xrange(len(objects)):
            if objType(objects[i])== "kTransform":           
                try:
                    rot = int(re.findall(r'_r[0-9]+_' , objects[i])[0].replace("_","").replace("r",""))
                    ver = int(re.findall(r'_v[0-9]' , objects[i])[0].replace("_","").replace("v",""))
                    if rot and ver:
                        animationObjects.append(objects[i])
                except:
                    pass
                
                
        for i in xrange(len(animationObjects)):
            cmds.select(animationObjects[i])
            scenePath = cmds.file(q=True,sceneName=True)
            mmaFilePath = scenePath.rsplit("/",1)[0] + "/" + animationObjects[i] + ".mma"
            endTime = OpenMayaAnim.MAnimControl.maxTime().value()
            cmds.file(mmaFilePath,force=True,typ="Alpine Animation",pr=True,es=True,options="-exportSkeleton=true;-exportSkinningData=true;-jointPrefix=def_;-hardpointPrefix=hpj_;-skeletonSegment=;-exportLODs=true;-exportBlendShapes=true;-onlySkinnedGeometry=true;-mergeMeshes=true;-genBumpSpec=false;-useDebugTextures=false;-mergeBlendShapeTargets=true;-exportNormals=true;-exportTangents=false;-exportBinormals=false;-exportColors=false;-encodeNormals=2;-encodeTangents=2;-encodeBinormals=2;-encodeUVs=2;-encodeColors=2;-encodeWeights=2;-tolerance=0.001;-tempDirectory=C:/Temp/;-png2atfPath=Z:/Art_Tools/bin/png2atf.exe;-frameSkip=6;-startFrame=0;-endFrame="+str(endTime)+";-fileCompression=1;-exportingScale=2;-textureCompression=1;-atfBlockCompression=false;-atfQuantization=30;-atfFlex=0;-pvrBBP=1;-pvrQuality=1;-pvrDoDither=false;-etcQuality=1;-etcDoDither=false;-dxtDoDither=false;-animationTransform=1;-generateMipmaps=false;")




    

    
    
    
    
    
    
    
        
def exportManyMeshAsset(dir,batchMode=False,deviceScale=None,assetType=None,save=1):   
    #dir = r'C:\Users\cgoswami\AppData\Roaming\BACON\Local Store\working\ig_furniture_360_clam_room\en_US\all_platforms\meshcontent\igloofurnitureios\flacontent\ig_furniture_360_clam_room'
    files = os.listdir(dir)
    objFiles = []
    nonAnimationFiles = []
    rotation =0
    version =0

    #Step 1 : Finding out number of rotations and number of versions
    for i in xrange(len(files)):
        if ".obj" in files[i]:
            
            #print "File Name : " + files[i]
            try:
                rot = int(re.findall(r'_r[0-9]+_' , files[i])[0].replace("_","").replace("r",""))
                ver = int(re.findall(r'_v[0-9]+_' , files[i])[0].replace("_","").replace("v",""))
                objFiles.append(files[i])
            except:
                nonAnimationFiles.append(files[i])
            
            if rot>rotation:
                rotation=rot
            if ver>version:
                version=ver
     
    
    # Step 2 : Based on all the .obj files inside the directory, create a array which has all the rotations, versions inside rotations and all the files inside version.
    # And it looks like this : 
    # Asset Name : ig_furniture_132_fireplace_wall
    # [['ig_furniture_132_fireplace_wall_r1_v1_0017.obj', 'ig_furniture_132_fireplace_wall_r1_v1_0016.obj', 'ig_furniture_132_fireplace_wall_r1_v1_0015.obj', 'ig_furniture_132_fireplace_wall_r1_v1_0014.obj', 'ig_furniture_132_fireplace_wall_r1_v1_0013.obj', 'ig_furniture_132_fireplace_wall_r1_v1_0012.obj', 'ig_furniture_132_fireplace_wall_r1_v1_0011.obj', 'ig_furniture_132_fireplace_wall_r1_v1_0010.obj', 'ig_furniture_132_fireplace_wall_r1_v1_0009.obj', 'ig_furniture_132_fireplace_wall_r1_v1_0008.obj', 'ig_furniture_132_fireplace_wall_r1_v1_0007.obj', 'ig_furniture_132_fireplace_wall_r1_v1_0006.obj', 'ig_furniture_132_fireplace_wall_r1_v1_0005.obj', 'ig_furniture_132_fireplace_wall_r1_v1_0004.obj', 'ig_furniture_132_fireplace_wall_r1_v1_0003.obj', 'ig_furniture_132_fireplace_wall_r1_v1_0002.obj', 'ig_furniture_132_fireplace_wall_r1_v1_0001.obj', 'ig_furniture_132_fireplace_wall_r1_v1_0000.obj'], ['ig_furniture_132_fireplace_wall_r1_v2_0017.obj', 'ig_furniture_132_fireplace_wall_r1_v2_0016.obj', 'ig_furniture_132_fireplace_wall_r1_v2_0015.obj', 'ig_furniture_132_fireplace_wall_r1_v2_0014.obj', 'ig_furniture_132_fireplace_wall_r1_v2_0013.obj', 'ig_furniture_132_fireplace_wall_r1_v2_0012.obj', 'ig_furniture_132_fireplace_wall_r1_v2_0011.obj', 'ig_furniture_132_fireplace_wall_r1_v2_0010.obj', 'ig_furniture_132_fireplace_wall_r1_v2_0009.obj', 'ig_furniture_132_fireplace_wall_r1_v2_0008.obj', 'ig_furniture_132_fireplace_wall_r1_v2_0007.obj', 'ig_furniture_132_fireplace_wall_r1_v2_0006.obj', 'ig_furniture_132_fireplace_wall_r1_v2_0005.obj', 'ig_furniture_132_fireplace_wall_r1_v2_0004.obj', 'ig_furniture_132_fireplace_wall_r1_v2_0003.obj', 'ig_furniture_132_fireplace_wall_r1_v2_0002.obj', 'ig_furniture_132_fireplace_wall_r1_v2_0001.obj', 'ig_furniture_132_fireplace_wall_r1_v2_0000.obj'], ['ig_furniture_132_fireplace_wall_r1_v3_0017.obj', 'ig_furniture_132_fireplace_wall_r1_v3_0016.obj', 'ig_furniture_132_fireplace_wall_r1_v3_0015.obj', 'ig_furniture_132_fireplace_wall_r1_v3_0014.obj', 'ig_furniture_132_fireplace_wall_r1_v3_0013.obj', 'ig_furniture_132_fireplace_wall_r1_v3_0012.obj', 'ig_furniture_132_fireplace_wall_r1_v3_0011.obj', 'ig_furniture_132_fireplace_wall_r1_v3_0010.obj', 'ig_furniture_132_fireplace_wall_r1_v3_0009.obj', 'ig_furniture_132_fireplace_wall_r1_v3_0008.obj', 'ig_furniture_132_fireplace_wall_r1_v3_0007.obj', 'ig_furniture_132_fireplace_wall_r1_v3_0006.obj', 'ig_furniture_132_fireplace_wall_r1_v3_0005.obj', 'ig_furniture_132_fireplace_wall_r1_v3_0004.obj', 'ig_furniture_132_fireplace_wall_r1_v3_0003.obj', 'ig_furniture_132_fireplace_wall_r1_v3_0002.obj', 'ig_furniture_132_fireplace_wall_r1_v3_0001.obj', 'ig_furniture_132_fireplace_wall_r1_v3_0000.obj'], ['ig_furniture_132_fireplace_wall_r1_v4_0017.obj', 'ig_furniture_132_fireplace_wall_r1_v4_0016.obj', 'ig_furniture_132_fireplace_wall_r1_v4_0015.obj', 'ig_furniture_132_fireplace_wall_r1_v4_0014.obj', 'ig_furniture_132_fireplace_wall_r1_v4_0013.obj', 'ig_furniture_132_fireplace_wall_r1_v4_0012.obj', 'ig_furniture_132_fireplace_wall_r1_v4_0011.obj', 'ig_furniture_132_fireplace_wall_r1_v4_0010.obj', 'ig_furniture_132_fireplace_wall_r1_v4_0009.obj', 'ig_furniture_132_fireplace_wall_r1_v4_0008.obj', 'ig_furniture_132_fireplace_wall_r1_v4_0007.obj', 'ig_furniture_132_fireplace_wall_r1_v4_0006.obj', 'ig_furniture_132_fireplace_wall_r1_v4_0005.obj', 'ig_furniture_132_fireplace_wall_r1_v4_0004.obj', 'ig_furniture_132_fireplace_wall_r1_v4_0003.obj', 'ig_furniture_132_fireplace_wall_r1_v4_0002.obj', 'ig_furniture_132_fireplace_wall_r1_v4_0001.obj', 'ig_furniture_132_fireplace_wall_r1_v4_0000.obj'], ['ig_furniture_132_fireplace_wall_r1_v5_0017.obj', 'ig_furniture_132_fireplace_wall_r1_v5_0016.obj', 'ig_furniture_132_fireplace_wall_r1_v5_0015.obj', 'ig_furniture_132_fireplace_wall_r1_v5_0014.obj', 'ig_furniture_132_fireplace_wall_r1_v5_0013.obj', 'ig_furniture_132_fireplace_wall_r1_v5_0012.obj', 'ig_furniture_132_fireplace_wall_r1_v5_0011.obj', 'ig_furniture_132_fireplace_wall_r1_v5_0010.obj', 'ig_furniture_132_fireplace_wall_r1_v5_0009.obj', 'ig_furniture_132_fireplace_wall_r1_v5_0008.obj', 'ig_furniture_132_fireplace_wall_r1_v5_0007.obj', 'ig_furniture_132_fireplace_wall_r1_v5_0006.obj', 'ig_furniture_132_fireplace_wall_r1_v5_0005.obj', 'ig_furniture_132_fireplace_wall_r1_v5_0004.obj', 'ig_furniture_132_fireplace_wall_r1_v5_0003.obj', 'ig_furniture_132_fireplace_wall_r1_v5_0002.obj', 'ig_furniture_132_fireplace_wall_r1_v5_0001.obj', 'ig_furniture_132_fireplace_wall_r1_v5_0000.obj'], ['ig_furniture_132_fireplace_wall_r1_v6_0017.obj', 'ig_furniture_132_fireplace_wall_r1_v6_0016.obj', 'ig_furniture_132_fireplace_wall_r1_v6_0015.obj', 'ig_furniture_132_fireplace_wall_r1_v6_0014.obj', 'ig_furniture_132_fireplace_wall_r1_v6_0013.obj', 'ig_furniture_132_fireplace_wall_r1_v6_0012.obj', 'ig_furniture_132_fireplace_wall_r1_v6_0011.obj', 'ig_furniture_132_fireplace_wall_r1_v6_0010.obj', 'ig_furniture_132_fireplace_wall_r1_v6_0009.obj', 'ig_furniture_132_fireplace_wall_r1_v6_0008.obj', 'ig_furniture_132_fireplace_wall_r1_v6_0007.obj', 'ig_furniture_132_fireplace_wall_r1_v6_0006.obj', 'ig_furniture_132_fireplace_wall_r1_v6_0005.obj', 'ig_furniture_132_fireplace_wall_r1_v6_0004.obj', 'ig_furniture_132_fireplace_wall_r1_v6_0003.obj', 'ig_furniture_132_fireplace_wall_r1_v6_0002.obj', 'ig_furniture_132_fireplace_wall_r1_v6_0001.obj', 'ig_furniture_132_fireplace_wall_r1_v6_0000.obj'], ['ig_furniture_132_fireplace_wall_r1_v7_0017.obj', 'ig_furniture_132_fireplace_wall_r1_v7_0016.obj', 'ig_furniture_132_fireplace_wall_r1_v7_0015.obj', 'ig_furniture_132_fireplace_wall_r1_v7_0014.obj', 'ig_furniture_132_fireplace_wall_r1_v7_0013.obj', 'ig_furniture_132_fireplace_wall_r1_v7_0012.obj', 'ig_furniture_132_fireplace_wall_r1_v7_0011.obj', 'ig_furniture_132_fireplace_wall_r1_v7_0010.obj', 'ig_furniture_132_fireplace_wall_r1_v7_0009.obj', 'ig_furniture_132_fireplace_wall_r1_v7_0008.obj', 'ig_furniture_132_fireplace_wall_r1_v7_0007.obj', 'ig_furniture_132_fireplace_wall_r1_v7_0006.obj', 'ig_furniture_132_fireplace_wall_r1_v7_0005.obj', 'ig_furniture_132_fireplace_wall_r1_v7_0004.obj', 'ig_furniture_132_fireplace_wall_r1_v7_0003.obj', 'ig_furniture_132_fireplace_wall_r1_v7_0002.obj', 'ig_furniture_132_fireplace_wall_r1_v7_0001.obj', 'ig_furniture_132_fireplace_wall_r1_v7_0000.obj']]
    # [['ig_furniture_132_fireplace_wall_r2_v1_0017.obj', 'ig_furniture_132_fireplace_wall_r2_v1_0016.obj', 'ig_furniture_132_fireplace_wall_r2_v1_0015.obj', 'ig_furniture_132_fireplace_wall_r2_v1_0014.obj', 'ig_furniture_132_fireplace_wall_r2_v1_0013.obj', 'ig_furniture_132_fireplace_wall_r2_v1_0012.obj', 'ig_furniture_132_fireplace_wall_r2_v1_0011.obj', 'ig_furniture_132_fireplace_wall_r2_v1_0010.obj', 'ig_furniture_132_fireplace_wall_r2_v1_0009.obj', 'ig_furniture_132_fireplace_wall_r2_v1_0008.obj', 'ig_furniture_132_fireplace_wall_r2_v1_0007.obj', 'ig_furniture_132_fireplace_wall_r2_v1_0006.obj', 'ig_furniture_132_fireplace_wall_r2_v1_0005.obj', 'ig_furniture_132_fireplace_wall_r2_v1_0004.obj', 'ig_furniture_132_fireplace_wall_r2_v1_0003.obj', 'ig_furniture_132_fireplace_wall_r2_v1_0002.obj', 'ig_furniture_132_fireplace_wall_r2_v1_0001.obj', 'ig_furniture_132_fireplace_wall_r2_v1_0000.obj'], ['ig_furniture_132_fireplace_wall_r2_v2_0017.obj', 'ig_furniture_132_fireplace_wall_r2_v2_0016.obj', 'ig_furniture_132_fireplace_wall_r2_v2_0015.obj', 'ig_furniture_132_fireplace_wall_r2_v2_0014.obj', 'ig_furniture_132_fireplace_wall_r2_v2_0013.obj', 'ig_furniture_132_fireplace_wall_r2_v2_0012.obj', 'ig_furniture_132_fireplace_wall_r2_v2_0011.obj', 'ig_furniture_132_fireplace_wall_r2_v2_0010.obj', 'ig_furniture_132_fireplace_wall_r2_v2_0009.obj', 'ig_furniture_132_fireplace_wall_r2_v2_0008.obj', 'ig_furniture_132_fireplace_wall_r2_v2_0007.obj', 'ig_furniture_132_fireplace_wall_r2_v2_0006.obj', 'ig_furniture_132_fireplace_wall_r2_v2_0005.obj', 'ig_furniture_132_fireplace_wall_r2_v2_0004.obj', 'ig_furniture_132_fireplace_wall_r2_v2_0003.obj', 'ig_furniture_132_fireplace_wall_r2_v2_0002.obj', 'ig_furniture_132_fireplace_wall_r2_v2_0001.obj', 'ig_furniture_132_fireplace_wall_r2_v2_0000.obj'], ['ig_furniture_132_fireplace_wall_r2_v3_0017.obj', 'ig_furniture_132_fireplace_wall_r2_v3_0016.obj', 'ig_furniture_132_fireplace_wall_r2_v3_0015.obj', 'ig_furniture_132_fireplace_wall_r2_v3_0014.obj', 'ig_furniture_132_fireplace_wall_r2_v3_0013.obj', 'ig_furniture_132_fireplace_wall_r2_v3_0012.obj', 'ig_furniture_132_fireplace_wall_r2_v3_0011.obj', 'ig_furniture_132_fireplace_wall_r2_v3_0010.obj', 'ig_furniture_132_fireplace_wall_r2_v3_0009.obj', 'ig_furniture_132_fireplace_wall_r2_v3_0008.obj', 'ig_furniture_132_fireplace_wall_r2_v3_0007.obj', 'ig_furniture_132_fireplace_wall_r2_v3_0006.obj', 'ig_furniture_132_fireplace_wall_r2_v3_0005.obj', 'ig_furniture_132_fireplace_wall_r2_v3_0004.obj', 'ig_furniture_132_fireplace_wall_r2_v3_0003.obj', 'ig_furniture_132_fireplace_wall_r2_v3_0002.obj', 'ig_furniture_132_fireplace_wall_r2_v3_0001.obj', 'ig_furniture_132_fireplace_wall_r2_v3_0000.obj'], ['ig_furniture_132_fireplace_wall_r2_v4_0017.obj', 'ig_furniture_132_fireplace_wall_r2_v4_0016.obj', 'ig_furniture_132_fireplace_wall_r2_v4_0015.obj', 'ig_furniture_132_fireplace_wall_r2_v4_0014.obj', 'ig_furniture_132_fireplace_wall_r2_v4_0013.obj', 'ig_furniture_132_fireplace_wall_r2_v4_0012.obj', 'ig_furniture_132_fireplace_wall_r2_v4_0011.obj', 'ig_furniture_132_fireplace_wall_r2_v4_0010.obj', 'ig_furniture_132_fireplace_wall_r2_v4_0009.obj', 'ig_furniture_132_fireplace_wall_r2_v4_0008.obj', 'ig_furniture_132_fireplace_wall_r2_v4_0007.obj', 'ig_furniture_132_fireplace_wall_r2_v4_0006.obj', 'ig_furniture_132_fireplace_wall_r2_v4_0005.obj', 'ig_furniture_132_fireplace_wall_r2_v4_0004.obj', 'ig_furniture_132_fireplace_wall_r2_v4_0003.obj', 'ig_furniture_132_fireplace_wall_r2_v4_0002.obj', 'ig_furniture_132_fireplace_wall_r2_v4_0001.obj', 'ig_furniture_132_fireplace_wall_r2_v4_0000.obj'], ['ig_furniture_132_fireplace_wall_r2_v5_0017.obj', 'ig_furniture_132_fireplace_wall_r2_v5_0016.obj', 'ig_furniture_132_fireplace_wall_r2_v5_0015.obj', 'ig_furniture_132_fireplace_wall_r2_v5_0014.obj', 'ig_furniture_132_fireplace_wall_r2_v5_0013.obj', 'ig_furniture_132_fireplace_wall_r2_v5_0012.obj', 'ig_furniture_132_fireplace_wall_r2_v5_0011.obj', 'ig_furniture_132_fireplace_wall_r2_v5_0010.obj', 'ig_furniture_132_fireplace_wall_r2_v5_0009.obj', 'ig_furniture_132_fireplace_wall_r2_v5_0008.obj', 'ig_furniture_132_fireplace_wall_r2_v5_0007.obj', 'ig_furniture_132_fireplace_wall_r2_v5_0006.obj', 'ig_furniture_132_fireplace_wall_r2_v5_0005.obj', 'ig_furniture_132_fireplace_wall_r2_v5_0004.obj', 'ig_furniture_132_fireplace_wall_r2_v5_0003.obj', 'ig_furniture_132_fireplace_wall_r2_v5_0002.obj', 'ig_furniture_132_fireplace_wall_r2_v5_0001.obj', 'ig_furniture_132_fireplace_wall_r2_v5_0000.obj'], ['ig_furniture_132_fireplace_wall_r2_v6_0017.obj', 'ig_furniture_132_fireplace_wall_r2_v6_0016.obj', 'ig_furniture_132_fireplace_wall_r2_v6_0015.obj', 'ig_furniture_132_fireplace_wall_r2_v6_0014.obj', 'ig_furniture_132_fireplace_wall_r2_v6_0013.obj', 'ig_furniture_132_fireplace_wall_r2_v6_0012.obj', 'ig_furniture_132_fireplace_wall_r2_v6_0011.obj', 'ig_furniture_132_fireplace_wall_r2_v6_0010.obj', 'ig_furniture_132_fireplace_wall_r2_v6_0009.obj', 'ig_furniture_132_fireplace_wall_r2_v6_0008.obj', 'ig_furniture_132_fireplace_wall_r2_v6_0007.obj', 'ig_furniture_132_fireplace_wall_r2_v6_0006.obj', 'ig_furniture_132_fireplace_wall_r2_v6_0005.obj', 'ig_furniture_132_fireplace_wall_r2_v6_0004.obj', 'ig_furniture_132_fireplace_wall_r2_v6_0003.obj', 'ig_furniture_132_fireplace_wall_r2_v6_0002.obj', 'ig_furniture_132_fireplace_wall_r2_v6_0001.obj', 'ig_furniture_132_fireplace_wall_r2_v6_0000.obj']]
    # [['ig_furniture_132_fireplace_wall_r3_v1_0017.obj', 'ig_furniture_132_fireplace_wall_r3_v1_0016.obj', 'ig_furniture_132_fireplace_wall_r3_v1_0015.obj', 'ig_furniture_132_fireplace_wall_r3_v1_0014.obj', 'ig_furniture_132_fireplace_wall_r3_v1_0013.obj', 'ig_furniture_132_fireplace_wall_r3_v1_0012.obj', 'ig_furniture_132_fireplace_wall_r3_v1_0011.obj', 'ig_furniture_132_fireplace_wall_r3_v1_0010.obj', 'ig_furniture_132_fireplace_wall_r3_v1_0009.obj', 'ig_furniture_132_fireplace_wall_r3_v1_0008.obj', 'ig_furniture_132_fireplace_wall_r3_v1_0007.obj', 'ig_furniture_132_fireplace_wall_r3_v1_0006.obj', 'ig_furniture_132_fireplace_wall_r3_v1_0005.obj', 'ig_furniture_132_fireplace_wall_r3_v1_0004.obj', 'ig_furniture_132_fireplace_wall_r3_v1_0003.obj', 'ig_furniture_132_fireplace_wall_r3_v1_0002.obj', 'ig_furniture_132_fireplace_wall_r3_v1_0001.obj', 'ig_furniture_132_fireplace_wall_r3_v1_0000.obj'], ['ig_furniture_132_fireplace_wall_r3_v2_0017.obj', 'ig_furniture_132_fireplace_wall_r3_v2_0016.obj', 'ig_furniture_132_fireplace_wall_r3_v2_0015.obj', 'ig_furniture_132_fireplace_wall_r3_v2_0014.obj', 'ig_furniture_132_fireplace_wall_r3_v2_0013.obj', 'ig_furniture_132_fireplace_wall_r3_v2_0012.obj', 'ig_furniture_132_fireplace_wall_r3_v2_0011.obj', 'ig_furniture_132_fireplace_wall_r3_v2_0010.obj', 'ig_furniture_132_fireplace_wall_r3_v2_0009.obj', 'ig_furniture_132_fireplace_wall_r3_v2_0008.obj', 'ig_furniture_132_fireplace_wall_r3_v2_0007.obj', 'ig_furniture_132_fireplace_wall_r3_v2_0006.obj', 'ig_furniture_132_fireplace_wall_r3_v2_0005.obj', 'ig_furniture_132_fireplace_wall_r3_v2_0004.obj', 'ig_furniture_132_fireplace_wall_r3_v2_0003.obj', 'ig_furniture_132_fireplace_wall_r3_v2_0002.obj', 'ig_furniture_132_fireplace_wall_r3_v2_0001.obj', 'ig_furniture_132_fireplace_wall_r3_v2_0000.obj'], ['ig_furniture_132_fireplace_wall_r3_v3_0017.obj', 'ig_furniture_132_fireplace_wall_r3_v3_0016.obj', 'ig_furniture_132_fireplace_wall_r3_v3_0015.obj', 'ig_furniture_132_fireplace_wall_r3_v3_0014.obj', 'ig_furniture_132_fireplace_wall_r3_v3_0013.obj', 'ig_furniture_132_fireplace_wall_r3_v3_0012.obj', 'ig_furniture_132_fireplace_wall_r3_v3_0011.obj', 'ig_furniture_132_fireplace_wall_r3_v3_0010.obj', 'ig_furniture_132_fireplace_wall_r3_v3_0009.obj', 'ig_furniture_132_fireplace_wall_r3_v3_0008.obj', 'ig_furniture_132_fireplace_wall_r3_v3_0007.obj', 'ig_furniture_132_fireplace_wall_r3_v3_0006.obj', 'ig_furniture_132_fireplace_wall_r3_v3_0005.obj', 'ig_furniture_132_fireplace_wall_r3_v3_0004.obj', 'ig_furniture_132_fireplace_wall_r3_v3_0003.obj', 'ig_furniture_132_fireplace_wall_r3_v3_0002.obj', 'ig_furniture_132_fireplace_wall_r3_v3_0001.obj', 'ig_furniture_132_fireplace_wall_r3_v3_0000.obj'], ['ig_furniture_132_fireplace_wall_r3_v4_0017.obj', 'ig_furniture_132_fireplace_wall_r3_v4_0016.obj', 'ig_furniture_132_fireplace_wall_r3_v4_0015.obj', 'ig_furniture_132_fireplace_wall_r3_v4_0014.obj', 'ig_furniture_132_fireplace_wall_r3_v4_0013.obj', 'ig_furniture_132_fireplace_wall_r3_v4_0012.obj', 'ig_furniture_132_fireplace_wall_r3_v4_0011.obj', 'ig_furniture_132_fireplace_wall_r3_v4_0010.obj', 'ig_furniture_132_fireplace_wall_r3_v4_0009.obj', 'ig_furniture_132_fireplace_wall_r3_v4_0008.obj', 'ig_furniture_132_fireplace_wall_r3_v4_0007.obj', 'ig_furniture_132_fireplace_wall_r3_v4_0006.obj', 'ig_furniture_132_fireplace_wall_r3_v4_0005.obj', 'ig_furniture_132_fireplace_wall_r3_v4_0004.obj', 'ig_furniture_132_fireplace_wall_r3_v4_0003.obj', 'ig_furniture_132_fireplace_wall_r3_v4_0002.obj', 'ig_furniture_132_fireplace_wall_r3_v4_0001.obj', 'ig_furniture_132_fireplace_wall_r3_v4_0000.obj'], ['ig_furniture_132_fireplace_wall_r3_v5_0018.obj', 'ig_furniture_132_fireplace_wall_r3_v5_0017.obj', 'ig_furniture_132_fireplace_wall_r3_v5_0016.obj', 'ig_furniture_132_fireplace_wall_r3_v5_0015.obj', 'ig_furniture_132_fireplace_wall_r3_v5_0014.obj', 'ig_furniture_132_fireplace_wall_r3_v5_0013.obj', 'ig_furniture_132_fireplace_wall_r3_v5_0012.obj', 'ig_furniture_132_fireplace_wall_r3_v5_0011.obj', 'ig_furniture_132_fireplace_wall_r3_v5_0010.obj', 'ig_furniture_132_fireplace_wall_r3_v5_0009.obj', 'ig_furniture_132_fireplace_wall_r3_v5_0008.obj', 'ig_furniture_132_fireplace_wall_r3_v5_0007.obj', 'ig_furniture_132_fireplace_wall_r3_v5_0006.obj', 'ig_furniture_132_fireplace_wall_r3_v5_0005.obj', 'ig_furniture_132_fireplace_wall_r3_v5_0004.obj', 'ig_furniture_132_fireplace_wall_r3_v5_0003.obj', 'ig_furniture_132_fireplace_wall_r3_v5_0002.obj', 'ig_furniture_132_fireplace_wall_r3_v5_0001.obj', 'ig_furniture_132_fireplace_wall_r3_v5_0000.obj'], ['ig_furniture_132_fireplace_wall_r3_v6_0017.obj', 'ig_furniture_132_fireplace_wall_r3_v6_0016.obj', 'ig_furniture_132_fireplace_wall_r3_v6_0015.obj', 'ig_furniture_132_fireplace_wall_r3_v6_0014.obj', 'ig_furniture_132_fireplace_wall_r3_v6_0013.obj', 'ig_furniture_132_fireplace_wall_r3_v6_0012.obj', 'ig_furniture_132_fireplace_wall_r3_v6_0011.obj', 'ig_furniture_132_fireplace_wall_r3_v6_0010.obj', 'ig_furniture_132_fireplace_wall_r3_v6_0009.obj', 'ig_furniture_132_fireplace_wall_r3_v6_0008.obj', 'ig_furniture_132_fireplace_wall_r3_v6_0007.obj', 'ig_furniture_132_fireplace_wall_r3_v6_0006.obj', 'ig_furniture_132_fireplace_wall_r3_v6_0005.obj', 'ig_furniture_132_fireplace_wall_r3_v6_0004.obj', 'ig_furniture_132_fireplace_wall_r3_v6_0003.obj', 'ig_furniture_132_fireplace_wall_r3_v6_0002.obj', 'ig_furniture_132_fireplace_wall_r3_v6_0001.obj', 'ig_furniture_132_fireplace_wall_r3_v6_0000.obj'], ['ig_furniture_132_fireplace_wall_r3_v7_0017.obj', 'ig_furniture_132_fireplace_wall_r3_v7_0016.obj', 'ig_furniture_132_fireplace_wall_r3_v7_0015.obj', 'ig_furniture_132_fireplace_wall_r3_v7_0014.obj', 'ig_furniture_132_fireplace_wall_r3_v7_0013.obj', 'ig_furniture_132_fireplace_wall_r3_v7_0012.obj', 'ig_furniture_132_fireplace_wall_r3_v7_0011.obj', 'ig_furniture_132_fireplace_wall_r3_v7_0010.obj', 'ig_furniture_132_fireplace_wall_r3_v7_0009.obj', 'ig_furniture_132_fireplace_wall_r3_v7_0008.obj', 'ig_furniture_132_fireplace_wall_r3_v7_0007.obj', 'ig_furniture_132_fireplace_wall_r3_v7_0006.obj', 'ig_furniture_132_fireplace_wall_r3_v7_0005.obj', 'ig_furniture_132_fireplace_wall_r3_v7_0004.obj', 'ig_furniture_132_fireplace_wall_r3_v7_0003.obj', 'ig_furniture_132_fireplace_wall_r3_v7_0002.obj', 'ig_furniture_132_fireplace_wall_r3_v7_0001.obj', 'ig_furniture_132_fireplace_wall_r3_v7_0000.obj']]


    #
    #    Rotation : 0
    #    Version : 0 : ['ig_furniture_132_fireplace_wall_r1_v1_0017.obj', 'ig_furniture_132_fireplace_wall_r1_v1_0016.obj', 'ig_furniture_132_fireplace_wall_r1_v1_0015.obj', 'ig_furniture_132_fireplace_wall_r1_v1_0014.obj', 'ig_furniture_132_fireplace_wall_r1_v1_0013.obj', 'ig_furniture_132_fireplace_wall_r1_v1_0012.obj', 'ig_furniture_132_fireplace_wall_r1_v1_0011.obj', 'ig_furniture_132_fireplace_wall_r1_v1_0010.obj', 'ig_furniture_132_fireplace_wall_r1_v1_0009.obj', 'ig_furniture_132_fireplace_wall_r1_v1_0008.obj', 'ig_furniture_132_fireplace_wall_r1_v1_0007.obj', 'ig_furniture_132_fireplace_wall_r1_v1_0006.obj', 'ig_furniture_132_fireplace_wall_r1_v1_0005.obj', 'ig_furniture_132_fireplace_wall_r1_v1_0004.obj', 'ig_furniture_132_fireplace_wall_r1_v1_0003.obj', 'ig_furniture_132_fireplace_wall_r1_v1_0002.obj', 'ig_furniture_132_fireplace_wall_r1_v1_0001.obj', 'ig_furniture_132_fireplace_wall_r1_v1_0000.obj']
    #    Version : 1 : ['ig_furniture_132_fireplace_wall_r1_v2_0017.obj', 'ig_furniture_132_fireplace_wall_r1_v2_0016.obj', 'ig_furniture_132_fireplace_wall_r1_v2_0015.obj', 'ig_furniture_132_fireplace_wall_r1_v2_0014.obj', 'ig_furniture_132_fireplace_wall_r1_v2_0013.obj', 'ig_furniture_132_fireplace_wall_r1_v2_0012.obj', 'ig_furniture_132_fireplace_wall_r1_v2_0011.obj', 'ig_furniture_132_fireplace_wall_r1_v2_0010.obj', 'ig_furniture_132_fireplace_wall_r1_v2_0009.obj', 'ig_furniture_132_fireplace_wall_r1_v2_0008.obj', 'ig_furniture_132_fireplace_wall_r1_v2_0007.obj', 'ig_furniture_132_fireplace_wall_r1_v2_0006.obj', 'ig_furniture_132_fireplace_wall_r1_v2_0005.obj', 'ig_furniture_132_fireplace_wall_r1_v2_0004.obj', 'ig_furniture_132_fireplace_wall_r1_v2_0003.obj', 'ig_furniture_132_fireplace_wall_r1_v2_0002.obj', 'ig_furniture_132_fireplace_wall_r1_v2_0001.obj', 'ig_furniture_132_fireplace_wall_r1_v2_0000.obj']
    #    Version : 2 : ['ig_furniture_132_fireplace_wall_r1_v3_0017.obj', 'ig_furniture_132_fireplace_wall_r1_v3_0016.obj', 'ig_furniture_132_fireplace_wall_r1_v3_0015.obj', 'ig_furniture_132_fireplace_wall_r1_v3_0014.obj', 'ig_furniture_132_fireplace_wall_r1_v3_0013.obj', 'ig_furniture_132_fireplace_wall_r1_v3_0012.obj', 'ig_furniture_132_fireplace_wall_r1_v3_0011.obj', 'ig_furniture_132_fireplace_wall_r1_v3_0010.obj', 'ig_furniture_132_fireplace_wall_r1_v3_0009.obj', 'ig_furniture_132_fireplace_wall_r1_v3_0008.obj', 'ig_furniture_132_fireplace_wall_r1_v3_0007.obj', 'ig_furniture_132_fireplace_wall_r1_v3_0006.obj', 'ig_furniture_132_fireplace_wall_r1_v3_0005.obj', 'ig_furniture_132_fireplace_wall_r1_v3_0004.obj', 'ig_furniture_132_fireplace_wall_r1_v3_0003.obj', 'ig_furniture_132_fireplace_wall_r1_v3_0002.obj', 'ig_furniture_132_fireplace_wall_r1_v3_0001.obj', 'ig_furniture_132_fireplace_wall_r1_v3_0000.obj']
    #    Version : 3 : ['ig_furniture_132_fireplace_wall_r1_v4_0017.obj', 'ig_furniture_132_fireplace_wall_r1_v4_0016.obj', 'ig_furniture_132_fireplace_wall_r1_v4_0015.obj', 'ig_furniture_132_fireplace_wall_r1_v4_0014.obj', 'ig_furniture_132_fireplace_wall_r1_v4_0013.obj', 'ig_furniture_132_fireplace_wall_r1_v4_0012.obj', 'ig_furniture_132_fireplace_wall_r1_v4_0011.obj', 'ig_furniture_132_fireplace_wall_r1_v4_0010.obj', 'ig_furniture_132_fireplace_wall_r1_v4_0009.obj', 'ig_furniture_132_fireplace_wall_r1_v4_0008.obj', 'ig_furniture_132_fireplace_wall_r1_v4_0007.obj', 'ig_furniture_132_fireplace_wall_r1_v4_0006.obj', 'ig_furniture_132_fireplace_wall_r1_v4_0005.obj', 'ig_furniture_132_fireplace_wall_r1_v4_0004.obj', 'ig_furniture_132_fireplace_wall_r1_v4_0003.obj', 'ig_furniture_132_fireplace_wall_r1_v4_0002.obj', 'ig_furniture_132_fireplace_wall_r1_v4_0001.obj', 'ig_furniture_132_fireplace_wall_r1_v4_0000.obj']
    #    Version : 4 : ['ig_furniture_132_fireplace_wall_r1_v5_0017.obj', 'ig_furniture_132_fireplace_wall_r1_v5_0016.obj', 'ig_furniture_132_fireplace_wall_r1_v5_0015.obj', 'ig_furniture_132_fireplace_wall_r1_v5_0014.obj', 'ig_furniture_132_fireplace_wall_r1_v5_0013.obj', 'ig_furniture_132_fireplace_wall_r1_v5_0012.obj', 'ig_furniture_132_fireplace_wall_r1_v5_0011.obj', 'ig_furniture_132_fireplace_wall_r1_v5_0010.obj', 'ig_furniture_132_fireplace_wall_r1_v5_0009.obj', 'ig_furniture_132_fireplace_wall_r1_v5_0008.obj', 'ig_furniture_132_fireplace_wall_r1_v5_0007.obj', 'ig_furniture_132_fireplace_wall_r1_v5_0006.obj', 'ig_furniture_132_fireplace_wall_r1_v5_0005.obj', 'ig_furniture_132_fireplace_wall_r1_v5_0004.obj', 'ig_furniture_132_fireplace_wall_r1_v5_0003.obj', 'ig_furniture_132_fireplace_wall_r1_v5_0002.obj', 'ig_furniture_132_fireplace_wall_r1_v5_0001.obj', 'ig_furniture_132_fireplace_wall_r1_v5_0000.obj']
    #    Version : 5 : ['ig_furniture_132_fireplace_wall_r1_v6_0017.obj', 'ig_furniture_132_fireplace_wall_r1_v6_0016.obj', 'ig_furniture_132_fireplace_wall_r1_v6_0015.obj', 'ig_furniture_132_fireplace_wall_r1_v6_0014.obj', 'ig_furniture_132_fireplace_wall_r1_v6_0013.obj', 'ig_furniture_132_fireplace_wall_r1_v6_0012.obj', 'ig_furniture_132_fireplace_wall_r1_v6_0011.obj', 'ig_furniture_132_fireplace_wall_r1_v6_0010.obj', 'ig_furniture_132_fireplace_wall_r1_v6_0009.obj', 'ig_furniture_132_fireplace_wall_r1_v6_0008.obj', 'ig_furniture_132_fireplace_wall_r1_v6_0007.obj', 'ig_furniture_132_fireplace_wall_r1_v6_0006.obj', 'ig_furniture_132_fireplace_wall_r1_v6_0005.obj', 'ig_furniture_132_fireplace_wall_r1_v6_0004.obj', 'ig_furniture_132_fireplace_wall_r1_v6_0003.obj', 'ig_furniture_132_fireplace_wall_r1_v6_0002.obj', 'ig_furniture_132_fireplace_wall_r1_v6_0001.obj', 'ig_furniture_132_fireplace_wall_r1_v6_0000.obj']
    #    Version : 6 : ['ig_furniture_132_fireplace_wall_r1_v7_0017.obj', 'ig_furniture_132_fireplace_wall_r1_v7_0016.obj', 'ig_furniture_132_fireplace_wall_r1_v7_0015.obj', 'ig_furniture_132_fireplace_wall_r1_v7_0014.obj', 'ig_furniture_132_fireplace_wall_r1_v7_0013.obj', 'ig_furniture_132_fireplace_wall_r1_v7_0012.obj', 'ig_furniture_132_fireplace_wall_r1_v7_0011.obj', 'ig_furniture_132_fireplace_wall_r1_v7_0010.obj', 'ig_furniture_132_fireplace_wall_r1_v7_0009.obj', 'ig_furniture_132_fireplace_wall_r1_v7_0008.obj', 'ig_furniture_132_fireplace_wall_r1_v7_0007.obj', 'ig_furniture_132_fireplace_wall_r1_v7_0006.obj', 'ig_furniture_132_fireplace_wall_r1_v7_0005.obj', 'ig_furniture_132_fireplace_wall_r1_v7_0004.obj', 'ig_furniture_132_fireplace_wall_r1_v7_0003.obj', 'ig_furniture_132_fireplace_wall_r1_v7_0002.obj', 'ig_furniture_132_fireplace_wall_r1_v7_0001.obj', 'ig_furniture_132_fireplace_wall_r1_v7_0000.obj']
    #    Rotation : 1
    #    Version : 0 : ['ig_furniture_132_fireplace_wall_r2_v1_0017.obj', 'ig_furniture_132_fireplace_wall_r2_v1_0016.obj', 'ig_furniture_132_fireplace_wall_r2_v1_0015.obj', 'ig_furniture_132_fireplace_wall_r2_v1_0014.obj', 'ig_furniture_132_fireplace_wall_r2_v1_0013.obj', 'ig_furniture_132_fireplace_wall_r2_v1_0012.obj', 'ig_furniture_132_fireplace_wall_r2_v1_0011.obj', 'ig_furniture_132_fireplace_wall_r2_v1_0010.obj', 'ig_furniture_132_fireplace_wall_r2_v1_0009.obj', 'ig_furniture_132_fireplace_wall_r2_v1_0008.obj', 'ig_furniture_132_fireplace_wall_r2_v1_0007.obj', 'ig_furniture_132_fireplace_wall_r2_v1_0006.obj', 'ig_furniture_132_fireplace_wall_r2_v1_0005.obj', 'ig_furniture_132_fireplace_wall_r2_v1_0004.obj', 'ig_furniture_132_fireplace_wall_r2_v1_0003.obj', 'ig_furniture_132_fireplace_wall_r2_v1_0002.obj', 'ig_furniture_132_fireplace_wall_r2_v1_0001.obj', 'ig_furniture_132_fireplace_wall_r2_v1_0000.obj']
    #    Version : 1 : ['ig_furniture_132_fireplace_wall_r2_v2_0017.obj', 'ig_furniture_132_fireplace_wall_r2_v2_0016.obj', 'ig_furniture_132_fireplace_wall_r2_v2_0015.obj', 'ig_furniture_132_fireplace_wall_r2_v2_0014.obj', 'ig_furniture_132_fireplace_wall_r2_v2_0013.obj', 'ig_furniture_132_fireplace_wall_r2_v2_0012.obj', 'ig_furniture_132_fireplace_wall_r2_v2_0011.obj', 'ig_furniture_132_fireplace_wall_r2_v2_0010.obj', 'ig_furniture_132_fireplace_wall_r2_v2_0009.obj', 'ig_furniture_132_fireplace_wall_r2_v2_0008.obj', 'ig_furniture_132_fireplace_wall_r2_v2_0007.obj', 'ig_furniture_132_fireplace_wall_r2_v2_0006.obj', 'ig_furniture_132_fireplace_wall_r2_v2_0005.obj', 'ig_furniture_132_fireplace_wall_r2_v2_0004.obj', 'ig_furniture_132_fireplace_wall_r2_v2_0003.obj', 'ig_furniture_132_fireplace_wall_r2_v2_0002.obj', 'ig_furniture_132_fireplace_wall_r2_v2_0001.obj', 'ig_furniture_132_fireplace_wall_r2_v2_0000.obj']
    #    Version : 2 : ['ig_furniture_132_fireplace_wall_r2_v3_0017.obj', 'ig_furniture_132_fireplace_wall_r2_v3_0016.obj', 'ig_furniture_132_fireplace_wall_r2_v3_0015.obj', 'ig_furniture_132_fireplace_wall_r2_v3_0014.obj', 'ig_furniture_132_fireplace_wall_r2_v3_0013.obj', 'ig_furniture_132_fireplace_wall_r2_v3_0012.obj', 'ig_furniture_132_fireplace_wall_r2_v3_0011.obj', 'ig_furniture_132_fireplace_wall_r2_v3_0010.obj', 'ig_furniture_132_fireplace_wall_r2_v3_0009.obj', 'ig_furniture_132_fireplace_wall_r2_v3_0008.obj', 'ig_furniture_132_fireplace_wall_r2_v3_0007.obj', 'ig_furniture_132_fireplace_wall_r2_v3_0006.obj', 'ig_furniture_132_fireplace_wall_r2_v3_0005.obj', 'ig_furniture_132_fireplace_wall_r2_v3_0004.obj', 'ig_furniture_132_fireplace_wall_r2_v3_0003.obj', 'ig_furniture_132_fireplace_wall_r2_v3_0002.obj', 'ig_furniture_132_fireplace_wall_r2_v3_0001.obj', 'ig_furniture_132_fireplace_wall_r2_v3_0000.obj']
    #    Version : 3 : ['ig_furniture_132_fireplace_wall_r2_v4_0017.obj', 'ig_furniture_132_fireplace_wall_r2_v4_0016.obj', 'ig_furniture_132_fireplace_wall_r2_v4_0015.obj', 'ig_furniture_132_fireplace_wall_r2_v4_0014.obj', 'ig_furniture_132_fireplace_wall_r2_v4_0013.obj', 'ig_furniture_132_fireplace_wall_r2_v4_0012.obj', 'ig_furniture_132_fireplace_wall_r2_v4_0011.obj', 'ig_furniture_132_fireplace_wall_r2_v4_0010.obj', 'ig_furniture_132_fireplace_wall_r2_v4_0009.obj', 'ig_furniture_132_fireplace_wall_r2_v4_0008.obj', 'ig_furniture_132_fireplace_wall_r2_v4_0007.obj', 'ig_furniture_132_fireplace_wall_r2_v4_0006.obj', 'ig_furniture_132_fireplace_wall_r2_v4_0005.obj', 'ig_furniture_132_fireplace_wall_r2_v4_0004.obj', 'ig_furniture_132_fireplace_wall_r2_v4_0003.obj', 'ig_furniture_132_fireplace_wall_r2_v4_0002.obj', 'ig_furniture_132_fireplace_wall_r2_v4_0001.obj', 'ig_furniture_132_fireplace_wall_r2_v4_0000.obj']
    #    Version : 4 : ['ig_furniture_132_fireplace_wall_r2_v5_0017.obj', 'ig_furniture_132_fireplace_wall_r2_v5_0016.obj', 'ig_furniture_132_fireplace_wall_r2_v5_0015.obj', 'ig_furniture_132_fireplace_wall_r2_v5_0014.obj', 'ig_furniture_132_fireplace_wall_r2_v5_0013.obj', 'ig_furniture_132_fireplace_wall_r2_v5_0012.obj', 'ig_furniture_132_fireplace_wall_r2_v5_0011.obj', 'ig_furniture_132_fireplace_wall_r2_v5_0010.obj', 'ig_furniture_132_fireplace_wall_r2_v5_0009.obj', 'ig_furniture_132_fireplace_wall_r2_v5_0008.obj', 'ig_furniture_132_fireplace_wall_r2_v5_0007.obj', 'ig_furniture_132_fireplace_wall_r2_v5_0006.obj', 'ig_furniture_132_fireplace_wall_r2_v5_0005.obj', 'ig_furniture_132_fireplace_wall_r2_v5_0004.obj', 'ig_furniture_132_fireplace_wall_r2_v5_0003.obj', 'ig_furniture_132_fireplace_wall_r2_v5_0002.obj', 'ig_furniture_132_fireplace_wall_r2_v5_0001.obj', 'ig_furniture_132_fireplace_wall_r2_v5_0000.obj']
    #    Version : 5 : ['ig_furniture_132_fireplace_wall_r2_v6_0017.obj', 'ig_furniture_132_fireplace_wall_r2_v6_0016.obj', 'ig_furniture_132_fireplace_wall_r2_v6_0015.obj', 'ig_furniture_132_fireplace_wall_r2_v6_0014.obj', 'ig_furniture_132_fireplace_wall_r2_v6_0013.obj', 'ig_furniture_132_fireplace_wall_r2_v6_0012.obj', 'ig_furniture_132_fireplace_wall_r2_v6_0011.obj', 'ig_furniture_132_fireplace_wall_r2_v6_0010.obj', 'ig_furniture_132_fireplace_wall_r2_v6_0009.obj', 'ig_furniture_132_fireplace_wall_r2_v6_0008.obj', 'ig_furniture_132_fireplace_wall_r2_v6_0007.obj', 'ig_furniture_132_fireplace_wall_r2_v6_0006.obj', 'ig_furniture_132_fireplace_wall_r2_v6_0005.obj', 'ig_furniture_132_fireplace_wall_r2_v6_0004.obj', 'ig_furniture_132_fireplace_wall_r2_v6_0003.obj', 'ig_furniture_132_fireplace_wall_r2_v6_0002.obj', 'ig_furniture_132_fireplace_wall_r2_v6_0001.obj', 'ig_furniture_132_fireplace_wall_r2_v6_0000.obj']
    #    Rotation : 2
    #    Version : 0 : ['ig_furniture_132_fireplace_wall_r3_v1_0017.obj', 'ig_furniture_132_fireplace_wall_r3_v1_0016.obj', 'ig_furniture_132_fireplace_wall_r3_v1_0015.obj', 'ig_furniture_132_fireplace_wall_r3_v1_0014.obj', 'ig_furniture_132_fireplace_wall_r3_v1_0013.obj', 'ig_furniture_132_fireplace_wall_r3_v1_0012.obj', 'ig_furniture_132_fireplace_wall_r3_v1_0011.obj', 'ig_furniture_132_fireplace_wall_r3_v1_0010.obj', 'ig_furniture_132_fireplace_wall_r3_v1_0009.obj', 'ig_furniture_132_fireplace_wall_r3_v1_0008.obj', 'ig_furniture_132_fireplace_wall_r3_v1_0007.obj', 'ig_furniture_132_fireplace_wall_r3_v1_0006.obj', 'ig_furniture_132_fireplace_wall_r3_v1_0005.obj', 'ig_furniture_132_fireplace_wall_r3_v1_0004.obj', 'ig_furniture_132_fireplace_wall_r3_v1_0003.obj', 'ig_furniture_132_fireplace_wall_r3_v1_0002.obj', 'ig_furniture_132_fireplace_wall_r3_v1_0001.obj', 'ig_furniture_132_fireplace_wall_r3_v1_0000.obj']
    #    Version : 1 : ['ig_furniture_132_fireplace_wall_r3_v2_0017.obj', 'ig_furniture_132_fireplace_wall_r3_v2_0016.obj', 'ig_furniture_132_fireplace_wall_r3_v2_0015.obj', 'ig_furniture_132_fireplace_wall_r3_v2_0014.obj', 'ig_furniture_132_fireplace_wall_r3_v2_0013.obj', 'ig_furniture_132_fireplace_wall_r3_v2_0012.obj', 'ig_furniture_132_fireplace_wall_r3_v2_0011.obj', 'ig_furniture_132_fireplace_wall_r3_v2_0010.obj', 'ig_furniture_132_fireplace_wall_r3_v2_0009.obj', 'ig_furniture_132_fireplace_wall_r3_v2_0008.obj', 'ig_furniture_132_fireplace_wall_r3_v2_0007.obj', 'ig_furniture_132_fireplace_wall_r3_v2_0006.obj', 'ig_furniture_132_fireplace_wall_r3_v2_0005.obj', 'ig_furniture_132_fireplace_wall_r3_v2_0004.obj', 'ig_furniture_132_fireplace_wall_r3_v2_0003.obj', 'ig_furniture_132_fireplace_wall_r3_v2_0002.obj', 'ig_furniture_132_fireplace_wall_r3_v2_0001.obj', 'ig_furniture_132_fireplace_wall_r3_v2_0000.obj']
    #    Version : 2 : ['ig_furniture_132_fireplace_wall_r3_v3_0017.obj', 'ig_furniture_132_fireplace_wall_r3_v3_0016.obj', 'ig_furniture_132_fireplace_wall_r3_v3_0015.obj', 'ig_furniture_132_fireplace_wall_r3_v3_0014.obj', 'ig_furniture_132_fireplace_wall_r3_v3_0013.obj', 'ig_furniture_132_fireplace_wall_r3_v3_0012.obj', 'ig_furniture_132_fireplace_wall_r3_v3_0011.obj', 'ig_furniture_132_fireplace_wall_r3_v3_0010.obj', 'ig_furniture_132_fireplace_wall_r3_v3_0009.obj', 'ig_furniture_132_fireplace_wall_r3_v3_0008.obj', 'ig_furniture_132_fireplace_wall_r3_v3_0007.obj', 'ig_furniture_132_fireplace_wall_r3_v3_0006.obj', 'ig_furniture_132_fireplace_wall_r3_v3_0005.obj', 'ig_furniture_132_fireplace_wall_r3_v3_0004.obj', 'ig_furniture_132_fireplace_wall_r3_v3_0003.obj', 'ig_furniture_132_fireplace_wall_r3_v3_0002.obj', 'ig_furniture_132_fireplace_wall_r3_v3_0001.obj', 'ig_furniture_132_fireplace_wall_r3_v3_0000.obj']
    #    Version : 3 : ['ig_furniture_132_fireplace_wall_r3_v4_0017.obj', 'ig_furniture_132_fireplace_wall_r3_v4_0016.obj', 'ig_furniture_132_fireplace_wall_r3_v4_0015.obj', 'ig_furniture_132_fireplace_wall_r3_v4_0014.obj', 'ig_furniture_132_fireplace_wall_r3_v4_0013.obj', 'ig_furniture_132_fireplace_wall_r3_v4_0012.obj', 'ig_furniture_132_fireplace_wall_r3_v4_0011.obj', 'ig_furniture_132_fireplace_wall_r3_v4_0010.obj', 'ig_furniture_132_fireplace_wall_r3_v4_0009.obj', 'ig_furniture_132_fireplace_wall_r3_v4_0008.obj', 'ig_furniture_132_fireplace_wall_r3_v4_0007.obj', 'ig_furniture_132_fireplace_wall_r3_v4_0006.obj', 'ig_furniture_132_fireplace_wall_r3_v4_0005.obj', 'ig_furniture_132_fireplace_wall_r3_v4_0004.obj', 'ig_furniture_132_fireplace_wall_r3_v4_0003.obj', 'ig_furniture_132_fireplace_wall_r3_v4_0002.obj', 'ig_furniture_132_fireplace_wall_r3_v4_0001.obj', 'ig_furniture_132_fireplace_wall_r3_v4_0000.obj']
    #    Version : 4 : ['ig_furniture_132_fireplace_wall_r3_v5_0018.obj', 'ig_furniture_132_fireplace_wall_r3_v5_0017.obj', 'ig_furniture_132_fireplace_wall_r3_v5_0016.obj', 'ig_furniture_132_fireplace_wall_r3_v5_0015.obj', 'ig_furniture_132_fireplace_wall_r3_v5_0014.obj', 'ig_furniture_132_fireplace_wall_r3_v5_0013.obj', 'ig_furniture_132_fireplace_wall_r3_v5_0012.obj', 'ig_furniture_132_fireplace_wall_r3_v5_0011.obj', 'ig_furniture_132_fireplace_wall_r3_v5_0010.obj', 'ig_furniture_132_fireplace_wall_r3_v5_0009.obj', 'ig_furniture_132_fireplace_wall_r3_v5_0008.obj', 'ig_furniture_132_fireplace_wall_r3_v5_0007.obj', 'ig_furniture_132_fireplace_wall_r3_v5_0006.obj', 'ig_furniture_132_fireplace_wall_r3_v5_0005.obj', 'ig_furniture_132_fireplace_wall_r3_v5_0004.obj', 'ig_furniture_132_fireplace_wall_r3_v5_0003.obj', 'ig_furniture_132_fireplace_wall_r3_v5_0002.obj', 'ig_furniture_132_fireplace_wall_r3_v5_0001.obj', 'ig_furniture_132_fireplace_wall_r3_v5_0000.obj']
    #    Version : 5 : ['ig_furniture_132_fireplace_wall_r3_v6_0017.obj', 'ig_furniture_132_fireplace_wall_r3_v6_0016.obj', 'ig_furniture_132_fireplace_wall_r3_v6_0015.obj', 'ig_furniture_132_fireplace_wall_r3_v6_0014.obj', 'ig_furniture_132_fireplace_wall_r3_v6_0013.obj', 'ig_furniture_132_fireplace_wall_r3_v6_0012.obj', 'ig_furniture_132_fireplace_wall_r3_v6_0011.obj', 'ig_furniture_132_fireplace_wall_r3_v6_0010.obj', 'ig_furniture_132_fireplace_wall_r3_v6_0009.obj', 'ig_furniture_132_fireplace_wall_r3_v6_0008.obj', 'ig_furniture_132_fireplace_wall_r3_v6_0007.obj', 'ig_furniture_132_fireplace_wall_r3_v6_0006.obj', 'ig_furniture_132_fireplace_wall_r3_v6_0005.obj', 'ig_furniture_132_fireplace_wall_r3_v6_0004.obj', 'ig_furniture_132_fireplace_wall_r3_v6_0003.obj', 'ig_furniture_132_fireplace_wall_r3_v6_0002.obj', 'ig_furniture_132_fireplace_wall_r3_v6_0001.obj', 'ig_furniture_132_fireplace_wall_r3_v6_0000.obj']
    #    Version : 6 : ['ig_furniture_132_fireplace_wall_r3_v7_0017.obj', 'ig_furniture_132_fireplace_wall_r3_v7_0016.obj', 'ig_furniture_132_fireplace_wall_r3_v7_0015.obj', 'ig_furniture_132_fireplace_wall_r3_v7_0014.obj', 'ig_furniture_132_fireplace_wall_r3_v7_0013.obj', 'ig_furniture_132_fireplace_wall_r3_v7_0012.obj', 'ig_furniture_132_fireplace_wall_r3_v7_0011.obj', 'ig_furniture_132_fireplace_wall_r3_v7_0010.obj', 'ig_furniture_132_fireplace_wall_r3_v7_0009.obj', 'ig_furniture_132_fireplace_wall_r3_v7_0008.obj', 'ig_furniture_132_fireplace_wall_r3_v7_0007.obj', 'ig_furniture_132_fireplace_wall_r3_v7_0006.obj', 'ig_furniture_132_fireplace_wall_r3_v7_0005.obj', 'ig_furniture_132_fireplace_wall_r3_v7_0004.obj', 'ig_furniture_132_fireplace_wall_r3_v7_0003.obj', 'ig_furniture_132_fireplace_wall_r3_v7_0002.obj', 'ig_furniture_132_fireplace_wall_r3_v7_0001.obj', 'ig_furniture_132_fireplace_wall_r3_v7_0000.obj']


       
    rotationFiles = []
    data = []
    for i in xrange(rotation):
        rotationFiles.append([])
        data.append([])
    
       
    for j in xrange(len(objFiles)):
        item = objFiles.pop()
        rotation = int(re.findall(r'_r[0-9]+_' , item)[0].replace("_","").replace("r",""))
        rotationFiles[rotation-1].append(item)
        
    
    for i in xrange(len(rotationFiles)):
        item = rotationFiles[i]
        for j in xrange(len(item)) : 
            version =  int(re.findall(r'_v[0-9]+_' , item[j])[0].replace("_","").replace("v",""))
            try:
                data[i][version-1].append(item[j])
            except:
                while not (len(data[i])== version):
                    data[i].append([])
                data[i][version-1].append(item[j])
            

    objName = ""
    try:
        objName = data[0][0][0] 
    except:
        objName = data[0][0]
        
    assetName = objName.split(re.findall(r'_r[0-9]+_' , objName)[0])[0]
    print "Asset Name : " + assetName
    
    
    # Start 3 : Start processing
    
    for rotation in xrange(len(data)):
        #print "Rotation : "+ str(rotation)
        for version in xrange(len(data[rotation])):            
            #print "Version : " + str(version) + " : " + str(data[rotation][version])
            
            files = data[rotation][version]
            files.reverse()
            
            
            # Create a new maya scene 
            cmds.file(new=True,force=True)
            cmds.file(rename=dir + "\\" + assetName + "_r" + str(rotation)+  "_v" + str(version)  + ".ma")
            OpenMayaAnim.MAnimControl.setAnimationStartTime(OpenMaya.MTime(-1))
            
            # Import list of obj files 
            counter = 0
            for num in xrange(len(files)):
                counter = num
                objPath = dir + "\\" + files[num]
                mesh = importObj(objPath=objPath,batchMode=False,deviceScale=deviceScale,assetType=assetType)
                
                # Setting keyFrames
                mSel = OpenMaya.MSelectionList()
                mDagPath = OpenMaya.MDagPath()
                mObj = OpenMaya.MObject()
                
                mSel.add(mesh)
                mSel.getDagPath(0,mDagPath)
                mSel.getDependNode(0,mObj)
                         
                mFnDependNode = OpenMaya.MFnDependencyNode(mObj)
                mPlug = mFnDependNode.findPlug("visibility")
                mObj_attr = mPlug.attribute()
                mAnimCurve = OpenMayaAnim.MFnAnimCurve()
                mObj_animCurve = mAnimCurve.create( mObj, mObj_attr ); 
                mAnimCurve.addKeyframe(OpenMaya.MTime(num-1),0.0)
                mAnimCurve.addKeyframe(OpenMaya.MTime(num),1.0)
                mAnimCurve.addKeyframe(OpenMaya.MTime(num+1),0.0)
                counter+=1
            OpenMayaAnim.MAnimControl.setAnimationEndTime(OpenMaya.MTime(counter-1))
            OpenMayaAnim.MAnimControl.setMinMaxTime(OpenMaya.MTime(0),OpenMaya.MTime(counter-1))    
            if int(save)==1:
                print cmds.file(save=True,type="mayaAscii")
                print "File Saved\n\n"
            cmds.select(all=True)
            exportObjectsToMMA(filePath=dir + "\\" + assetName + "_r" + str(i) + "_v" + str(i) +".mma",startFrame=0,endFrame=counter) 
            cmds.select(all=True)
            exportObjectsToMMF(filePath=dir + "\\" + assetName + "_r" + str(i) + "_v" + str(i) + ".mmf")                 
            
            
    for num in xrange(len(nonAnimationFiles)):
        print "Non Animation File : "
        objPath = dir + "\\" + nonAnimationFiles[num] 
        print objPath    
        exportSimpleMeshAsset(objPath,batchMode=False,deviceScale=None,assetType=None,save=1)
        
    return assetName

def exportObjectsToMMA(filePath=None,startFrame=0,endFrame=0):
    
    if not filePath:
        filePath = textFieldButtonGrp('emma_TFG',q=True,tx=True)
    #if startFrame==0 and endFrame==0:
    alpineOptions = "-exportSkeleton=true;-exportSkinningData=true;-jointPrefix=def_;-hardpointPrefix=hpj_;-skeletonSegment=;-exportLODs=true;-exportBlendShapes=true;"
    alpineOptions += "-onlySkinnedGeometry=false;-mergeMeshes=false;-export2DOrder=true;-genBumpSpec=false;-useDebugTextures=false;-mergeBlendShapeTargets=false;"
    alpineOptions += "-exportNormals=true;-exportTangents=true;-exportBinormals=false;-exportColors=true;-encodeNormals=2;-encodeTangents=2;-encodeBinormals=2;"
    alpineOptions += "-encodeUVs=2;-encodeColors=2;-encodeWeights=2;-tolerance=0.001;-tempDirectory=C:/Temp/;-png2atfPath=Z:/Art_Tools/bin/png2atf.exe;-frameSkip=0;"
    alpineOptions += "-startFrame=-1;-endFrame=-1;-fileCompression=1;-exportingScale=4;-textureCompression=3;-atfBlockCompression=false;-atfQuantization=30;-atfFlex=0;"
    alpineOptions += "-pvrBBP=1;-pvrQuality=4;-pvrDoDither=false;-etcQuality=1;-etcDoDither=false;-dxtDoDither=false;-animationTransform=1;-generateMipmaps=false;"
    
    
    cmds.file(mmaFilePath,force=True,typ="Alpine Animation",pr=True,ea=True,options=alpineOptions)
    #cmds.file(filePath,force=True,options="-encodeUVs=2;-encodeColors=2;-encodeWeights=2;-tolerance=0.001;-tempDirectory=C:/Temp/;-png2atfPath=Z:/Art_Tools/bin/png2atf.exe;-frameSkip=0;-startFrame=1;-endFrame=1;-exportingScale=2;-textureCompression=1;-animationTransform=1;",typ="Alpine Animation",pr=True,es=True)
    '''
    else:
        alpineOptions = ("-exportSkeleton=false;-exportSkinningData=false;"
                         "-jointPrefix=def_;"
                         "-hardpointPrefix=hpj_;"
                         "-skeletonSegment=;"
                         "-exportLODs=false;"
                         "-exportBlendShapes=true;"
                         "-onlySkinnedGeometry=false;"
                         "-mergeMeshes=false;"
                         "-genBumpSpec=false;"
                         "-useDebugTextures=false;"
                         "-mergeBlendShapeTargets=true;"
                         "-exportNormals=true;"
                         "-exportTangents=true;"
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
                         "-startFrame="+str(startFrame) +";"
                         "-endFrame="+str(endFrame) +";"
                         "-exportingScale=4;" #changed from 2
                         "-textureCompression=1;")        
            
        cmds.file(mmaFilePath,force=True,typ="Alpine Animation",pr=True,ea=True,options=
        cmds.file(filePath,force=True,options="-encodeUVs=2;-encodeColors=2;-encodeWeights=2;-tolerance=0.001;-tempDirectory=C:/Temp/;-png2atfPath=Z:/Art_Tools/bin/png2atf.exe;-frameSkip=0;-startFrame="+str(startFrame)+";-endFrame="+str(endFrame)+";-exportingScale=2;-textureCompression=1;-animationTransform=1;",typ="Alpine Animation",pr=True,es=True)
        '''
def getDeviceList():
    deviceList = []  
    
    return deviceList
 
def exportObjectsToMMF(confirm=False,filePath=None):
    print "Export MMF : " + filePath
    if not filePath:
        filePath = textFieldButtonGrp('emmf_TFG',q=True,tx=True)
    #pdb.set_trace()
    #create path if one doesn't exist    
    dir = filePath.replace("\\","/").rsplit("/",1)[0]
    if not os.path.exists(dir):
        os.makedirs(dir)    
    
    objects = cmds.ls(sl=True)
    print "Objects : "+ str(objects)
    if filePath:
        if objects:
            alpineOptions ="-exportSkeleton=true;-exportSkinningData=true;-jointPrefix=def_;-hardpointPrefix=hpj_;-skeletonSegment=;-exportLODs=true;"
            alpineOptions +="-exportBlendShapes=true;-onlySkinnedGeometry=false;-mergeMeshes=false;-export2DOrder=true;-genBumpSpec=false;-useDebugTextures=false;"
            alpineOptions +="-mergeBlendShapeTargets=false;-exportNormals=true;-exportTangents=true;-exportBinormals=false;-exportColors=true;-encodeNormals=2;"
            alpineOptions +="-encodeTangents=2;-encodeBinormals=2;-encodeUVs=2;-encodeColors=2;-encodeWeights=2;-tolerance=0.001;"
            alpineOptions +="-tempDirectory=C:/Temp/;-png2atfPath=Z:/Art_Tools/bin/png2atf.exe;-frameSkip=0;-startFrame=-1;-endFrame=-1;"
            alpineOptions +="-fileCompression=1;-exportingScale=4;-textureCompression=3;-atfBlockCompression=false;-atfQuantization=30;"
            alpineOptions +="-atfFlex=0;-pvrBBP=1;-pvrQuality=4;-pvrDoDither=false;-etcQuality=1;-etcDoDither=false;-dxtDoDither=false;-animationTransform=1;-generateMipmaps=false;"
            try:
                #pdb.set_trace()
                print filePath
                #cmds.file(filePath, force=True, options=alpineOptions, typ="Alpine Model", pr=True, es=True)
                if confirm:
                    cmds.confirmDialog( title='export', message=('Exported %s. \n\r Export Complete.')%objects, button=['OK'])
                return True
            except:
                return False
        else:
            print "**ERROR: No objects selected! Please select an object before exporting" 
            cpErrorHandler.cpError(errorMessage='ERROR: No objects selected! Please select an object before exporting', cfmdialog=True, 
                                   logDirectory=False, runtimeError=False)
            return False        
    else:
        print "**ERROR: No File path found! Please browse for a MMF file path"        
        cpErrorHandler.cpError(errorMessage='ERROR: No File path found! Please browse for a MMF file path', cfmdialog=True, 
                               logDirectory=False, runtimeError=False)
        return False        

def dirBrowser(textField):
    if textField == "iobj_TFG":
        objFilters = "Object Files (*.obj);;All Files (*.*)"
        objfiles = cmds.fileDialog2(fileFilter=objFilters,fileMode=1) 
        textFieldButtonGrp('iobj_TFG',e=True,tx=objfiles[0])
    if textField == "ixml_TFG":
        objFilters = "Object Files (*.xml);;All Files (*.*)"
        xmlfiles = cmds.fileDialog2(fileFilter=objFilters,fileMode=1) 
        textFieldButtonGrp('ixml_TFG',e=True,tx=xmlfiles[0])        
    if textField == "emmf_TFG":
        objFilters = "Object Files (*.mmf);;All Files (*.*)"
        mmfFiles = cmds.fileDialog2(fileFilter=objFilters,fileMode=2) 
        textFieldButtonGrp('emmf_TFG',e=True,tx=mmfFiles[0])
    if textField == "batchExport_TFG":
        batchExportDir = cmds.fileDialog2(fileMode=3) 
        textFieldButtonGrp('batchExport_TFG',e=True,tx=batchExportDir[0])
    if textField == "emma_TFG":
        batchExportDir = cmds.fileDialog2(fileMode=3) 
        textFieldButtonGrp('emma_TFG',e=True,tx=batchExportDir[0])

def setKeyframeOnMesh(mesh,path):
    pass    

def batchConvert(textField):
    
    dirPath = textFieldButtonGrp(textField,q=True,tx=True)
    mesh = ''
    cmds.file(new=True,force=True)    
    os.chdir(dirPath)
    
    for files in os.listdir("."):
        if files.endswith(".obj"):            
            mesh = importObj(dirPath+"/"+files,batchMode=True)
            cmds.select(d=True,all=True)
            cmds.select(mesh)
            if cmds.ls(sl=True):    
                fileName = files.split(".obj")[0]            
                dirPath = dirPath.replace("meshcontent","maya")
                exportFilePath = (dirPath+'/'+fileName+".mmf")
                exportObjectsToMMF(confirm=False, filePath=exportFilePath)
                cmds.file(new=True,force=True)

def ui():
    if(cmds.window('Mayafy', q=True, ex=True)): 
        cmds.deleteUI('Mayafy', window=True) 
          
    win = cmds.window('Mayafy', title='Mayafy Mortify to MMF converter', toolbox=True, mb=True)
    
    cmds.columnLayout("main_CL") 
    cmds.text(font="boldLabelFont",l="Mayafy Mortify to MMF converter\n") 
    cmds.text(label="Import Obj File:") 
    textFieldButtonGrp('iobj_TFG',bl='Browse',bc='dirBrowser("iobj_TFG")') 
    cmds.text(label="XML File:") 
    textFieldButtonGrp('ixml_TFG',bl='Browse',bc='dirBrowser("ixml_TFG")') 
    cmds.button(l='Import', c='importObj()')
    cmds.text(label="Export MMF File:") 
    textFieldButtonGrp('emmf_TFG',bl='Browse',bc='dirBrowser("emmf_TFG")')
    cmds.text(label="Export MMA File:") 
    textFieldButtonGrp('emma_TFG',bl='Browse',bc='dirBrowser("emma_TFG")')  
    cmds.setParent('..')
    
    cmds.rowColumnLayout(nc=5,cw=[(1,35),(2,75),(3,75),(4,50),(5,50)])
    cmds.checkBox(DEVICE_CB[0],l="HD")
    cmds.checkBox(DEVICE_CB[1],l="Web Large")
    cmds.checkBox(DEVICE_CB[2],l="Web Small")
    cmds.checkBox(DEVICE_CB[3],l="iPad2")
    cmds.checkBox(DEVICE_CB[4],l="iPad3")
    cmds.setParent('..')
    
    cmds.rowColumnLayout(nc=2,cw=[(1,100),(2,100)])
    cmds.button(l='Export To MMF', c='exportObjectsToMMF()')
    cmds.button(l='Export To MMA', c='exportObjectsToMMA()')
    cmds.setParent('..')    
    
    cmds.frameLayout("Batch_FL",label="Batch Mode", collapsable=True, collapse=True, width=110, collapseCommand='cmds.window("Mayafy", e=True, height=100)')
    cmds.columnLayout()
    cmds.text(label='Batch Convert Entire Folder')
    textFieldButtonGrp('batchExport_TFG',bl='Browse',bc='dirBrowser("batchExport_TFG")') 
    cmds.button(w=100,l="Batch Convert",c='batchConvert("batchExport_TFG")')
    cmds.setParent("main_CL")    
        
    cmds.window(win, e=True, width=110, height=100) 
    cmds.showWindow(win)
    
#ui()    



"""
import maya.cmds as cmds
from os.path import basename

def getTexturePathFromMesh(mesh):
    cmds.select(mesh)
    cmds.hyperShade(smn=True)
    material = cmds.ls(sl=True,fl=True)
    
    textureNode = cmds.listConnections(material[0],type='file')
    texturePath = cmds.getAttr(textureNode[0]+'.fileTextureName')
    
    return texturePath
    
def getFrameSuffix(path):
    path = 'C:/_development/iglooItemTestFiles/complexAnimation/ig_furniture_360_clam_room/en_US/all_platforms/cropchop/igloofurnitureios/flacontent/ig_furniture_360_clam_room_r1_v1/ig_furniture_360_clam_room_r1_v1_0000.png'
    fileName = basename(path)    
    
    buffer = fileName.split('_')
    suffix = (buffer[len(buffer)-1].split('.')[0])
    
    if suffix.isdigit():
        return suffix
    else:
        print "**ERROR: Texture file suffix doesnt contain numerical values"
    
    

def setKeyframeOnMesh(mesh = 'mesh'):
    
    texturePath = getTexturePathFromMesh(mesh)
    frameSuffix = getFrameSuffix(texturePath)
    frameIn = (int(frameSuffix)-1)
    frameMid = int(frameSuffix)
    frameOut = (int(frameSuffix)+1)
    
    if frameIn >= 0:
        cmds.setAttr(mesh+".visibility", 0)
        cmds.setKeyframe( v=frameIn, at='visibility' )

    cmds.setAttr(mesh+".visibility", 1)
    cmds.setKeyframe( v=frameMid, at='visibility')
    
    cmds.setAttr(mesh+".visibility", 0)
    cmds.setKeyframe( v=frameOut, at='visibility')
    
"""