import maya.cmds as cmds
import maya.mel as mel
import maya.OpenMaya as OpenMaya
import os,sys
import shutil,inspect

new_path = "Z:/Art_Tools/python/Libs/2.6"
if not (new_path in sys.path):
    sys.path.append(new_path)
try:
    from PIL import Image
except:
    print "PIL not loaded"  

import math


CONST_ICON_FOLDER = 'Z:/pim/Maya/avatars/penguin/icon'
baseMesh = "Z:/pim/Maya/avatars/penguin/mesh/penguin_base_withRampShader.ma"
baseMeshName="baseMesh__:penguin_base"



def createMetaplaceCamera(empty=False):
    cmds.currentUnit(linear='foot')
    cam = ['MetaplaceCamera', 'MetaplaceCameraShape']
    
    if(not cmds.objExists(cam[0])):
        cam = cmds.camera(name='MetaplaceCamera')
        cam[0] = cmds.rename(cam[0], 'MetaplaceCamera')
        cam[1] = cmds.listRelatives(cam[0], s=True)[0]
        cmds.xform(cam[0], ws=True, t=(0,5,6), ro=(-30,0,0))
        cmds.setAttr(cam[1] + '.orthographic', 1)
        cmds.setAttr(cam[1] + '.orthographicWidth', 6.5)
    cmds.setAttr(cam[0] + '.rotateX', lock=True)
    cmds.setAttr(cam[0] + '.rotateY', lock=True)
    cmds.setAttr(cam[0] + '.rotateZ', lock=True)
    cmds.setAttr(cam[0] + '.translateX', lock=True)
    cmds.camera(cam[1], e=True, displayFilmGate=False, displayResolution=True, overscan=2);
    allPanels = cmds.getPanel(vis=True)
    for p in allPanels:
        panelType = cmds.getPanel(to=p)
        if panelType == 'modelPanel':
            cmds.modelEditor(p, e=True, allObjects=False)
            cmds.modelEditor(p, e=True, polymeshes=True)
            mel.eval('lookThroughModelPanelClipped %s %s 0.001 1000' % (cam[0], p))
            break
    setViewportRenderSettings()
    '''
    visible = False
    if cmds.window('unifiedRenderGlobalsWindow', q=True, ex=True):
        visible = cmds.window('unifiedRenderGlobalsWindow',q=True, vis=True)
    mel.eval('unifiedRenderGlobalsWindow()')
    cmds.window('unifiedRenderGlobalsWindow',e=True, vis=visible)
    '''
    size = (cmds.getAttr('defaultResolution.width'), cmds.getAttr('defaultResolution.height'))
    if not size[0] == size[1]:
        print('Resetting resolution to square.')
        cmds.setAttr('defaultResolution.height', size[0])
        cmds.setAttr('defaultResolution.deviceAspectRatio', 1.0)
    setHardwareRenderSettings()
    return cam

def setViewportRenderSettings(empty=False):
    # Set Viewport to Hardware 2.0
    allPanels = cmds.getPanel(allPanels=True)
    for p in allPanels:
        panelType = cmds.getPanel(to=p)
        if panelType == 'modelPanel':
            mel.eval('setRendererInModelPanel "ogsRenderer" ' + p)

def setHardwareRenderSettings():
    # Set Renderer to Hardware 2.0
    renderers = cmds.renderer(q=True,namesOfAvailableRenderers=True)
    for i in range(len(renderers)):
        if renderers[i] == 'mayaHardware2':
            break;
    if i < len(renderers):
        mel.eval('setCurrentRenderer("' + renderers[i] + '")')
    else:
        mel.eval('error("Hardware Renderer 2.0 not available.")')
    cmds.setAttr('hardwareRenderingGlobals.multiSampleEnable', 1)
    cmds.setAttr('hardwareRenderingGlobals.multiSampleCount', 16)
    
def createRender(imagePath, cam = None, size = (150, 150), hideObjects = True):
    if not cam:
        cam = createMetaplaceCamera()
    setHardwareRenderSettings()
    if hideObjects:
        allPanels = cmds.getPanel(vis=True)
        for p in allPanels:
            panelType = cmds.getPanel(to=p)
            if panelType == 'modelPanel':
                cmds.modelEditor(p, e=True, allObjects=False)
                cmds.modelEditor(p, e=True, polymeshes=True)
        for hcam in cmds.ls(type='camera'):
            p = cmds.listRelatives(hcam, p=True)[0]
            try:
                cmds.setAttr(p + '.visibility', 0)
            except:
                print(p + ' could not be hidden. Please hide manually.')
    cmds.setAttr('defaultRenderGlobals.imageFormat', 32)
    tSize = (cmds.getAttr('defaultResolution.width'), cmds.getAttr('defaultResolution.height'))
    cmds.setAttr('defaultResolution.width', size[0])
    cmds.setAttr('defaultResolution.height', size[1])
    result = cmds.ogsRender(camera=cam[1])
    cmds.setAttr('defaultResolution.width', tSize[0])
    cmds.setAttr('defaultResolution.height', tSize[1])
    print result, imagePath
    shutil.move(result, imagePath)

def getIconFolderFromFile():
    scene = cmds.file(q=True, sn=True)
    if scene:
        folder, fileName = os.path.split(scene)
        return folder
    return ''
    
def getIconNameFromFile():
    scene = cmds.file(q=True, sn=True)
    if scene:
        folder, fileName = os.path.split(scene)
        fileName = fileName.split('.')[0] + '.png'
        fileName = fileName.replace('Penguin_', 'Icon_')
        return fileName
    return ''
    
def updateImageName(empty=False):
    try:
        cmds.textField('irUI_imageFile', edit=True, text=getIconNameFromFile())
    except:
        pass

def hideRig(empty=False):
    pass
    
def convertShaders(materials=""):
    if materials =="":
        shaders = cmds.ls(sl=True)
    else:
        shaders = materials
        print materials
        if len(shaders):
            import cpAlpineRamp
            reload(cpAlpineRamp)
            for shader in shaders:
                cmds.select(shader, replace=True)
                newMaterial = cpAlpineRamp.convertMaterial()
                if isinstance(newMaterial,list):
                    if len(newMaterial)>0:
                        newMaterial = newMaterial[0]
                cmds.select(shader, replace=True)
                cmds.hyperShade(o=shader)
                cmds.hyperShade(a=newMaterial)
    
def makeShaderGeometryVisible(empty=False):
    pass

def rotateAndRender(meshName,fileName,size,numberOfTimes=8,baseMeshName=""):
    extension = fileName.split(".")[-1]
    angle = 360/numberOfTimes
    rotation=0
    for i in xrange(numberOfTimes):
        cmds.select(d=True)
        createRender(fileName.replace('//', '/').replace("."+extension,"_"+str(rotation)+"."+extension), size = size)
        if baseMeshName!="":
            cmds.select(baseMeshName)
        if isinstance(meshName,list):
            for i in xrange(len(meshName)):
                cmds.select(meshName[i],add=True)
        else:
            cmds.select(meshName)
        # For compensating a bug of shader
        # Shader does not update new texture unless the mesh is rotated 
        cmds.rotate(20,rotateY=True)
        cmds.rotate(50,rotateY=True)
        rotation+=angle
        cmds.rotate(rotation,rotateY=True)
    '''
    if isinstance(meshName,list):
        for i in xrange(len(meshName)):
            cmds.select(meshName[i],add)
    else:
        cmds.select(meshName)
    '''
    cmds.rotate(0,rotateY=True)
    
    #stitchMap(fileName,size,numberOfTimes)  

def cardImage(fileName,size,remove=True):
    print fileName
    imComp = Image.new("RGBA",size,"white")
    extension = fileName.split(".")[-1]
    im = Image.open(fileName.replace('//', '/').replace("."+extension,"_0."+extension))
    w,h= im.size
    if w!=size[0] and h!=size[1]:
        im = im.resize(size[0],size[1], Image.ANTIALIAS)
    imComp.paste(im,(0,0))
    imComp.save(fileName.replace('//', '/').replace("."+extension,"_"+"card"+"."+extension))
    print "File Saved : " + (fileName.replace('//', '/').replace("."+extension,"_"+"card"+"."+extension))
    if remove:
        if os.path.exists(fileName.replace('//', '/').replace("."+extension,"_0."+extension)):
            os.remove(fileName.replace('//', '/').replace("."+extension,"_0."+extension)) 
    savedFile = fileName.replace('//', '/').replace("."+extension,"_"+"card"+"."+extension) + " : Success"
    return savedFile               
                    
def getGrid( num ):
    divisor = int( math.sqrt( num ) )
    row = divisor
    column = divisor
    if row * column < num:
        row += 1
    if row * column < num:
        column += 1
    return row, column

def placeImageInPosition(sourceImage, destImage,place,gridSize,desImageWidth=0,destImageHeight=0):
    '''
    This function places a supplied file in the 'place' position of a destination Image.
    __________________
    |     |     |     |
    | 0,0 | 0,1 | 0,2 |    
    |_____|_____|_____|    place (1,1) will place image sourceImage at the center of the destination Image
    |     |     |     |    
    | 1,0 | 1,1 | 1,2 |    sourceImage  " PIL object of source Image
    |_____|_____|_____|
    |     |     |     |    destinationImage : PIL object of destination Image
    | 2,0 | 2,1 | 2,2 |
    |_____|_____|_____|
    '''
    try:
        if place[0]>=0 and place[1]>=0:
            pass
        else:
            print "incorrect place-position passed"
            return destImage
    except:
        print "incorrect place-position passed"
        return destImage
    try:
        if gridSize[0]>0 and gridSize[1]>0:
            pass
        else:
            print "incorrect grid-size passed"
            return destImage
    except:
        print "incorrect grid-size passed"
        return destImage
    destWidth = desImageWidth
    destHeight = destImageHeight
    if destWidth==0 or destHeight==0:
        destWidth,destHeight = destImage.size

    
    height_position = 0
    width_position = 0
    grid =[]
    for i in xrange(gridSize[0]):
        grid.append([])
        for j in xrange(gridSize[1]):
            grid[i].append([height_position,width_position])
            width_position += destWidth/gridSize[0]
        width_position=0
        height_position += destHeight/gridSize[1]

    destImage.paste(sourceImage,(grid[place[1]][place[0]][0],grid[place[1]][place[0]][1]))
    return destImage
    
def stitchMap(fileName,size,numberOfTimes,remove=True):
    '''
    This function reads all the rotations of the image supplied and create an map (image)
    in which all the rotation images are pasted in a sequential or special order 
    '''
    # To do :
    # Place the empty squares in the center of grid 
    imComp = Image.new("RGBA",size,"black")
    extension = fileName.split(".")[-1]
    row,column = getGrid(numberOfTimes)
    #numberOfColumnsInMap = 8
    angle = 360/numberOfTimes
    rotation=0
    width= 0
    height=0
    number = row
    savedFile = "Failed"
    # Finding total squares in a grid------- 
    totalSquaresInGrid= row*column
    if size[0]==size[1]:
        totalSquaresInGrid=row*row
        column = row
    #---------------------------------------
    squaresToLeave = totalSquaresInGrid - numberOfTimes
    # if Grid is of 9 squares place the images in a special order.
    if row==3 and column==3:
        images = []
        for i in xrange(numberOfTimes):
            im = Image.open(fileName.replace('//', '/').replace("."+extension,"_"+str(rotation)+"."+extension))
            #print fileName.replace('//', '/').replace("."+extension,"_"+str(rotation)+"."+extension)
            images.append(im.resize([size[0]/row,size[1]/row], Image.ANTIALIAS))
            rotation+=angle

        w,h = imComp.size
        imComp = placeImageInPosition(sourceImage=images[0],destImage=imComp,place=(0,1),gridSize=(3,3),desImageWidth=w,destImageHeight=h)
        imComp = placeImageInPosition(sourceImage=images[1],destImage=imComp,place=(0,0),gridSize=(3,3),desImageWidth=w,destImageHeight=h)
        imComp = placeImageInPosition(sourceImage=images[2],destImage=imComp,place=(1,0),gridSize=(3,3),desImageWidth=w,destImageHeight=h)
        imComp = placeImageInPosition(sourceImage=images[3],destImage=imComp,place=(2,0),gridSize=(3,3),desImageWidth=w,destImageHeight=h)
        imComp = placeImageInPosition(sourceImage=images[4],destImage=imComp,place=(2,1),gridSize=(3,3),desImageWidth=w,destImageHeight=h)
        imComp = placeImageInPosition(sourceImage=images[5],destImage=imComp,place=(2,2),gridSize=(3,3),desImageWidth=w,destImageHeight=h)
        imComp = placeImageInPosition(sourceImage=images[6],destImage=imComp,place=(1,2),gridSize=(3,3),desImageWidth=w,destImageHeight=h)
        imComp = placeImageInPosition(sourceImage=images[7],destImage=imComp,place=(0,2),gridSize=(3,3),desImageWidth=w,destImageHeight=h)
        imComp.save(fileName.replace('//', '/').replace("."+extension,"_"+"comp"+"."+extension))  
        print "File Saved : " +(fileName.replace('//', '/').replace("."+extension,"_"+"comp"+"."+extension))  
        savedFile = (fileName.replace('//', '/').replace("."+extension,"_"+"comp"+"."+extension))  + " : Success"
    else:
        for i in xrange(column):
            #print "i:"+str(i)
            for j in xrange(row):
                #print "j:"+str(j)        
                try:
                    # To leave center space.
                    #if (not i==number/2) or (not j==number/2): 
                    if (i==0 and j==0) or (i!=j) or i==column-1 or j==row-1:                   
                        im = Image.open(fileName.replace('//', '/').replace("."+extension,"_"+str(rotation)+"."+extension))
                        im = im.resize([size[0]/row,size[1]/row], Image.ANTIALIAS)
                        imComp.paste(im,(width,height))
                        rotation+=angle
                    else:
                        #print "i:"+str(i)+" j:"+str(j)
                        pass
                        #print Image.open(fileName.replace('//', '/').replace(".png","_"+str(rotation)+".png"))
                except:
                    pass
                
                width += size[0]/row  
            height+= size[1]/row
            width=0
        imComp.save(fileName.replace('//', '/').replace("."+extension,"_"+"comp"+"."+extension))
        print "File saved as :" + fileName.replace('//', '/').replace("."+extension,"_"+"comp"+"."+extension)
        savedFile = (fileName.replace('//', '/').replace("."+extension,"_"+"comp"+"."+extension))  + " : Success"
        rotation=0
    rotation=0
    if remove:
        for i in xrange(numberOfTimes):
            if os.path.exists(fileName.replace('//', '/').replace("."+extension,"_"+str(rotation)+"."+extension)):
                os.remove(fileName.replace('//', '/').replace("."+extension,"_"+str(rotation)+"."+extension))
                rotation+=angle
    
    return savedFile
            
def bringInBaseMesh(meshName,baseMesh=baseMesh,baseMeshName=baseMeshName): 
    if isinstance(meshName,list):
        if meshName[0]==None :
            print "No Mesh Selected."
            return ""
    elif meshName=="":
        print "No Mesh Selected."
        return ""       
    try:
        cmds.select(baseMeshName)
        print "Base Mesh Already Exists"
    except:
        try:
            prefix = baseMeshName.split(":")[0]
            cmds.file(baseMesh,r=True,namespace=prefix)
            print "Brought in "
        except:
            print "could not import file as reference"
            return ""
        try:
            cmds.select(baseMeshName)
        except:
            print "Could not find \'"+ baseMeshName +"\' in the base mesh"
            return ""
        if isinstance(meshName,list):
            try:
                cmds.select(meshName[0],add=True)
            except:
                print "could not re-select rendering Mesh "
        else:
            
            cmds.select(meshName,add=True)
        try:
            pass
            #cmds.parent()
        except:
            print "Could not Parent Base mesh and rendering mesh."

def compositeTextureOfMesh(meshName,baseMeshPart="baseMesh__:torso"):
    '''
    This function finds the images attached to given meshName and baseMeshPart. 
    Composite the images and attaches the new image on baseMeshPart. 
    To do : composite multiple textures.
    '''
    images = []
    # Check if provided mesh is present in the scene or not
    if isinstance(meshName,list):
        if meshName[0]==None :
            print "No Mesh Selected."
            return None
    elif meshName=="":
        print "No Mesh Selected."
        return None   
         
    try:
        cmds.select(baseMeshPart)
        # Check if meshName provided is a list or string.
        if isinstance(meshName,list):
            try:
                #print meshName[0]
                #print getMaterialsConnected(meshName[0])   
                for i in xrange(len(meshName)):
                    cmds.setAttr(meshName[i]+".visibility",False)
                s,m,textures1,images1 = getMaterialsConnected(meshName[0])
                for i in xrange(len(images1)):
                    if not "toonRamp" in images1[i]:
                        images.append(images1[i])
                #print images
            except:
                print "Error finding out the attached texture for "+meshName[0] +", please check Hyper-Graph"
        else:
            cmds.select(meshName,add=True)
            cmds.setAttr(meshName+".visibility",False)
            try:
                s,m,textures1,images1 =  getMaterialsConnected(meshName)
                for i in xrange(len(images1)):
                    if not "toonRamp" in images1[i]:
                        images.append(images1[i])
            except:
                print "Error finding out the attached texture, please check Hyper-Graph"
                
        # Find out the texture image applied on Base Mesh Part.
        try:
            s,m,textures1,images1 =  getMaterialsConnected(baseMeshPart)
            for i in xrange(len(images1)):
                if not "toonRamp" in images1[i]:
                    images.append(images1[i])
        except:
            print " __________________________________"
            print "Error finding out the attached texture for "+ baseMeshPart +", please check Hyper-Graph"        
        print images
        if len(images)>1:
            try:
                print "Image 1 : "+images[0]
                print "Image 2 : "+images[1]
                imageFile1 = Image.open(images[0])
                imageFile2 = Image.open(images[1])
                if imageFile1.size[0]> imageFile2.size[0]:
                    imageFile1 = imageFile1.resize(imageFile2.size,Image.ANTIALIAS)
                else:
                    imageFile2 = imageFile2.resize(imageFile1.size,Image.ANTIALIAS)
                
                    
                image1R,image1G,image1B,image1A = imageFile1.split()
                image2R,image2G,image2B,image2A = imageFile2.split()
                
                # New image is the composite of RGB channels of two images and a full white Alpha.
                imageFile3 = Image.composite(imageFile1,imageFile2,image1A)
                image3R,image3G,image3B,image3A = imageFile3.split()
                # creating a full white image to get Alpha channel.
                blankImage = Image.new("RGBA",imageFile1.size,"White")
                blankImageR,blankImageG,blankImageB,blankImageA = blankImage.split()
                combined_Image = Image.merge("RGBA", (image3R, image3G, image3B, blankImageA))
                
                directoryPath,fileName = images[0].rsplit('/', 1 )
                newDirectoryPath = directoryPath+"_temp"
                if not os.path.exists(newDirectoryPath):
                    os.mkdir(newDirectoryPath)
                newFilePath = os.path.join(newDirectoryPath.replace("/","\\"),fileName)
                combined_Image.save(newFilePath)
                print newFilePath
                try:
                    s,m,t,i = getMaterialsConnected(baseMeshPart)
                    mSelectionList = OpenMaya.MSelectionList()
                    mSelectionList.add(t[1])
                    mObj = OpenMaya.MObject()
                    mSelectionList.getDependNode(0,mObj)
                    mFnDependNode = OpenMaya.MFnDependencyNode(mObj)
                    mPlug_file = mFnDependNode.findPlug("fileTextureName")
                    print mPlug_file.setString(newFilePath)
                    
                except:
                    print " __________________________________"
                    print "Connected a composited texture failed"
                    return

            except:
                print sys.exc_info()
                print "Error occurred while compositing the textures."
    except:
        print sys.exc_info() 
        print "Base Mesh is not present"           
            
 
def removeBaseMesh(baseMesh="Z:/pim/Maya/avatars/penguin/mesh/penguin_base_withRampShader.ma"):
    cmds.file(baseMesh,rr=True)


def checkAndResizeTextures(width_req=256,height_req=128):
    print "\nTexture Resize to : " + str(width_req) + " x " +str(height_req) + "\n"
    print "\nTexture Files : "
    mItDependNode = OpenMaya.MItDependencyNodes(OpenMaya.MFn.kTexture2d)
    mFnDependNode = OpenMaya.MFnDependencyNode()
    #textureFiles = []
    while(not mItDependNode.isDone()):
        currentObject = mItDependNode.item()
        mFnDependNode.setObject(currentObject)
        type = currentObject.apiTypeStr()
        name = mFnDependNode.name()
        sys.stdout.write(name + " : ")
        mPlug_textName = mFnDependNode.findPlug("fileTextureName")
        filePath = mPlug_textName.asString()
        sys.stdout.write(filePath)
        if filePath != "":
            #textureFiles.append(str(filePath))
            try:
                imageFile = Image.open(filePath)
            except:
                print "can not resize texture file : " + filePath 
                return "can not resize texture file : " + filePath 
            width,height = imageFile.size
            if width>width_req or height>height_req:
                newImage = imageFile.resize((width_req,height_req),Image.ANTIALIAS)
                filePath = filePath.replace("\\","/")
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
    
def getSelectedMeshName():
    selectedMeshes=[]
    mObject = OpenMaya.MObject()
    mSelectionList = OpenMaya.MSelectionList()
    OpenMaya.MGlobal.getActiveSelectionList(mSelectionList)
    if mSelectionList.length() <1:  
        sceneName = cmds.file(q=True, sn=True)
        meshName = sceneName.split("/")[-1].split(".")[0]
        try:
            mSelectionList.add(meshName)
        except:
            return ""   
    mIter = OpenMaya.MItSelectionList(mSelectionList)
    while( not mIter.isDone() ):
        mObjectLight = OpenMaya.MObject()
        mDagPath = OpenMaya.MDagPath()
        mIter.getDagPath(mDagPath,mObjectLight)
        selectedMeshes.append(mDagPath.fullPathName())
        mIter.next()
    if len(selectedMeshes)==0:
        return ""
    return selectedMeshes
 
def getMaterialsConnected(meshName):
    """
    This function reads the passed meshName and returns the shaders and materials connected respectively.
        
    """  
    #meshName = "item_penguin_neck_4366_RookiesCardboardBox"
    mObject = OpenMaya.MObject()
    mDagPath = OpenMaya.MDagPath()
    mSelectionList = OpenMaya.MSelectionList()
    try:
        mSelectionList.add(meshName)
    except:
        print meshName + "does not exist inside scene."
        return ""
    mSelectionList.getDagPath(0,mDagPath)
    mSelectionList.getDependNode(0,mObject)
    
    mFnMesh = OpenMaya.MFnMesh()
    try:
        mFnMesh.setObject(mDagPath)
    except:
        # Special case for Base Mesh Scene
        print "_____________________"
        print meshName
        print "_____________________"        
        if baseMeshName.split(":")[-1] in meshName:
            shadersConnected = ["item_penguin_skin_1_DarkBlueD_SG"]
            materialsConnected =["penguin_base_tex"]
            texturesConnected =["Penguin_DarkBlue2_4","item_penguin_skin_1_DarkBlueD_rmp_FILE"]
            imageFile =["avatars\penguin\texture\skin\item_penguin_skin_1_DarkBlueD.png"]
            return shadersConnected,materialsConnected,texturesConnected,imageFile
        #print meshName + " Object is not Mesh Type : " +  mObject.apiTypeStr()
        #return ""
    mObjArray_sets = OpenMaya.MObjectArray()
    mObjArray_comps = OpenMaya.MObjectArray()
    mIntArray_index = OpenMaya.MIntArray()
    mFnMesh.getConnectedShaders(mDagPath.instanceNumber(), mObjArray_sets,  mIntArray_index)
    shadersConnected = []
    materialsConnected = []
    texturesConnected = []
    imageFile=[]
    for i in xrange(mObjArray_sets.length()):
            mFnDependNode_shader = OpenMaya.MFnDependencyNode(mObjArray_sets[i])
            shadersConnected.append(mFnDependNode_shader.name())
            mPlugArray_shaderConnnections = OpenMaya.MPlugArray()
            # 1. finding all connections of the shader
            mFnDependNode_shader.getConnections(mPlugArray_shaderConnnections)
            for j in xrange(mPlugArray_shaderConnnections.length()):
                mPlugArray1 = OpenMaya.MPlugArray()
                mPlugArray_shaderConnnections[j].connectedTo(mPlugArray1,True,True)
                for k in xrange(mPlugArray1.length()):
                    if mPlugArray1[k].node().apiTypeStr() == "kPluginHwShaderNode" or mPlugArray1[k].node().apiTypeStr() == "kLambert" or mPlugArray1[k].node().apiTypeStr() == "kBlinn" or mPlugArray1[k].node().apiTypeStr() == "kLayeredShader" or mPlugArray1[k].node().apiTypeStr() == "kRampShader" or mPlugArray1[k].node().apiTypeStr() == "kSurfaceShader" :
                        mFnDependNode_material = OpenMaya.MFnDependencyNode(mPlugArray1[k].node())
                        if not (mFnDependNode_material.name() in materialsConnected):
                            print mFnDependNode_material.name()
                            materialsConnected.append(mFnDependNode_material.name())
                        mPlugArray_materialConnnections = OpenMaya.MPlugArray()
                        mFnDependNode_material.getConnections(mPlugArray_materialConnnections)
                        for l in xrange(mPlugArray_materialConnnections.length()):
                            mPlugArray2 = OpenMaya.MPlugArray()
                            mPlugArray_materialConnnections[l].connectedTo(mPlugArray2,True,True)
                            for m in xrange(mPlugArray1.length()):
                                if mPlugArray2[m].node().apiTypeStr() == "kFileTexture":
                                    mFnDependNode_texture = OpenMaya.MFnDependencyNode(mPlugArray2[k].node())
                                    if not mFnDependNode_texture.name() in texturesConnected:
                                        texturesConnected.append(mFnDependNode_texture.name())
                                        mPlug_file = mFnDependNode_texture.findPlug("fileTextureName")
                                        if not mPlug_file.asString() in imageFile:
                                            imageFile.append(mPlug_file.asString())                          
    return shadersConnected,materialsConnected,texturesConnected,imageFile                                                         

      
def doRender(empty=False,cardType=0,renderType=0,forceOpenSameScene=True,bringBaseMesh=None,compositeTexture=None,applyToonShader=None,resizeTexture=0,fileName="",folder = ""):
    meshName=""
    filePath = ""
    meshName = getSelectedMeshName()
    if meshName=="":
        print "Please select the mesh first."
        return "Please select the mesh first."
    
    sceneName = cmds.file(q=True, sn=True)
    cmds.file(rename=sceneName.replace(".","_temp."))
    cmds.file(save=True)
    if fileName == "":
        try:
            filePath = cmds.textField('irUI_imageFile', q=True, text=True)
        except:
            #fileName = sceneName.split("/")[-1].split(".")[0] + ".png"
            filePath = getIconNameFromFile()
            print filePath

    
    try:
        folder = cmds.textField('irUI_imageFolder', q=True, text=True)
    except:
        if folder =="":
            return "folder path not given"
    global baseMeshName 
    errorMsg = ''
    
    savedFile = " Failed "
    if not fileName:
        errorMsg +='No image file name provided.\n'
        #return "No image file name provided."
    if not folder:
        errorMsg +='No folder provided.\n'
        #return "No folder provided."
    else:
        if not os.path.exists(folder):
            os.mkdir(folder)
        if not os.path.exists(folder):
            errorMsg += 'Folder does not exist and cannot be created.\n'

    if errorMsg:
        cmds.confirmDialog(title='Cannot Render', message=errorMsg, button='Ok')
    else:
        filePath = folder + '/' + fileName
        if (not cardType>0) and (not renderType>0):
            cardType = cmds.radioButtonGrp('irUI_renderSize',q=True,sl=True)
            renderType = cmds.radioButtonGrp('irUI_renderType',q=True,sl=True)
            
        # ----- Apply Toon Shader -------
        if meshName !="":
            if  isinstance(meshName,list):
                print len(meshName)
                for i in xrange(len(meshName)):
                    shadersConnected,materialsConnected,texturesConnected,images = getMaterialsConnected(meshName[i])
                    if len(materialsConnected)>=1:
                        cmds.select(materialsConnected)
                        if applyToonShader ==None:
                            try:
                                if (not cmds.checkBox('applyToonShader',query=True,value=True) == 0) and (not cmds.checkBox('compositeTexture',query=True,value=True) == 1):      
                                    try:
                                        convertShaders(materials=materialsConnected)
                                    except:
                                        print sys.exc_info()
                                        print inspect.stack()
                            except:                        
                                if not (compositeTexture==False):
                                    convertShaders(materials=materialsConnected)
                        else:
                            if applyToonShader== True:
                                convertShaders(materials=materialsConnected)
                            if not (compositeTexture==False):
                                    convertShaders(materials=materialsConnected)
                    else:
                        # If no Material is connected 
                        compositeTexture = False
                try:
                    cmds.select(d=True)
                    for i in xrange(len(meshName)):
                        cmds.select(meshName[i],add=True)
                except:
                    print "Could not select Meshes"

        try:
            if bringBaseMesh ==None:
                try:
                    if not cmds.checkBox('bringBaseMesh',query=True,value=True) == 0:      
                        bringInBaseMesh(meshName=meshName,baseMeshName=baseMeshName)
                        try:
                            if not cmds.checkBox('compositeTexture',query=True,value=True) == 0: 
                                compositeTextureOfMesh(meshName=meshName)
                        except:
                            print "Texture could not be composited"
                except:
                    bringInBaseMesh(meshName=meshName,baseMeshName=baseMeshName)
            else:
                if bringBaseMesh == True:
                    bringInBaseMesh(meshName=meshName,baseMeshName=baseMeshName)
                    
        except:
            print sys.exc_info()
            print "Basemesh can not be imported"
           
        size = (130, 130)
        numberOfViews = 8
        
        # Icon generation selected -----------------
        if renderType == 2:
            
            ''' check if Metaplace Camera exists and if not create one  '''
            if not (cmds.objExists("MetaplaceCamera")):
                createMetaplaceCamera()
                print "Metaplace Camera Created."
            
            ''' Set Default Resolution to 640 x 640'''
            size = (cmds.getAttr('defaultResolution.width'), cmds.getAttr('defaultResolution.height'))
            if not size[0] == size[1]:
                print('Resetting resolution to square.')
                cmds.setAttr('defaultResolution.height', size[0])
                cmds.setAttr('defaultResolution.deviceAspectRatio', 1.0)


            # ------ Resize Texture ------------
            if resizeTexture ==0:
                try:
                    if not cmds.checkBox('checkAndResizeTexture',query=True,value=True) == 0:
                        resizeType = cmds.radioButtonGrp('texture_resize',q=True,sl=True)
                        if resizeType==1:      
                            checkAndResizeTextures(width_req=256,height_req=128)
                        elif resizeType==2:
                            checkAndResizeTextures(width_req=512,height_req=256)
                except:
                    if not compositeTexture:
                        checkAndResizeTextures(width_req=256,height_req=128)
            elif resizeTexture ==1:
                checkAndResizeTextures(width_req=256,height_req=128)
            elif resizeTexture ==2: 
                checkAndResizeTextures(width_req=512,height_req=256)

            '''
            renderImageFile=""
            try:
                renderImageFile = cmds.textField('irUI_imageFile', query=True, text=True)
            except:
                pass
            if renderImageFile=="":
                updateImageName()
                renderImageFile = cmds.textField('irUI_imageFile', query=True, text=True)
                if renderImageFile == "":
                    print "Error : No appropriate mesh is found"
                    return
            
            elif not ("."  in renderImageFile):
            '''
            if "." in fileName:
                extension = fileName.split(".")[-1]
            else:
                print "No extension given : setting .png"
                extension = ".png"
                try:
                    cmds.textField('irUI_imageFile', edit=True, text=renderImageFile+extension)
                except:
                    pass
                #renderImageFile += extension
                filePath += extension


            # Render Type ------- 8-view or Front view
            if cardType== 1:
                # Front Card Render
                size = (450, 450)
                rotateAndRender(meshName=meshName,fileName=filePath,numberOfTimes=1,size=size,baseMeshName=baseMeshName) 
                savedFile = cardImage(fileName=filePath,size=size)        
            if cardType == 2:
                # 8- view Render
                size = (450, 450)
                rotateAndRender(meshName=meshName,fileName=filePath,numberOfTimes=numberOfViews,size=size,baseMeshName=baseMeshName) 
                savedFile = stitchMap(fileName=filePath,size=size,numberOfTimes=numberOfViews)
            if cardType ==3 :
                # Both Front Card and 8- view Render
                size = (450, 450)
                filePath1 = folder + "/icon_cards/" + fileName +  extension
                rotateAndRender(meshName=meshName,fileName=filePath1,numberOfTimes=1,size=size,baseMeshName=baseMeshName) 
                savedFile1 = cardImage(fileName=filePath1,size=size) 
                
                
                filePath2 = folder + "/icon_8view/" + fileName +  extension
                rotateAndRender(meshName=meshName,fileName=filePath2,numberOfTimes=numberOfViews,size=size,baseMeshName=baseMeshName) 
                savedFile2 = stitchMap(fileName=filePath2,size=size,numberOfTimes=numberOfViews)       
                
                
                savedFile = savedFile1 + " : " + savedFile2      
                
                                         
            elif cardType == 4:
                size = (cmds.getAttr('defaultResolution.width'), cmds.getAttr('defaultResolution.height'))
        else:
            size = (450, 450)               
            createRender(fileName.replace('//', '/'), size = size)
        try:
            if forceOpenSameScene:
                cmds.file(sceneName,open=True,force=True)
            #removeBaseMesh()
        except:
            pass
    return savedFile



def batchIconGeneratorDataBase(jsonData,cardType=1):
    items = jsonData['items']
    items = sorted(items.iterkeys(), key=lambda x:int(x))
    for secondKey in items:
        name = jsonData['items'][secondKey]['name']
        names.append(name) 
        id.append(secondKey)
        
        
    
    
def batchIconGenerator(directory,cardType=1):
    """
    This function is used to batch Generate the icons of the assets
    
    """
    import sys
    sys.path.append(r'Z:\Art_Tools\maya\python\clubPenguin')
    import cpIconRender as cp
    reload(cp)
    cp.irUI()
    import os
    from datetime import datetime


    fileList = []
    errorLog = "D:\errorLog\iconGenerationError.log"
    successLog = "D:\errorLog\iconGeneration.log"
    if not os.path.exists(errorLog.rsplit("\\",1)[0]):
        os.mkdir(errorLog.rsplit("\\",1)[0])
    
    fileHandle =open(errorLog,'w')
    fileHandle.write(str(datetime.today()))
    fileHandle.close()
    
    fileHandle1 =open(successLog,'w')
    fileHandle1.write(str(datetime.today()))
    fileHandle1.close()    

    # Collect the list of files.
    if directory!="" and os.path.exists(directory):
        for basedir, pathnames, files in os.walk(directory,topdown=True):
            #print "\n"+ basedir
            #print pathnames
            #print files
            for i in xrange(len(files)):
                fullPath = os.path.join(basedir,files[i])
                if fullPath not in fileList:
                    if (".ma" in fullPath or ".mb" in fullPath) and not ("swatches" in fullPath):
                        fileList.append(fullPath)
        
                        
        for num in xrange(len(fileList)):
            if not ("_rig" in fileList[num]) :
                sys.stdout.write("File Name : " + fileList[num] + "\n")
                cmds.file(fileList[num],open=True, force=True, ignoreVersion=True,prompt=False)
                try:
                    cmds.select(fileList[num].replace("\\","/").split("/")[-1].split(".")[0])
                    cp.updateImageName()
                except:
                    print(fileList[num].replace("\\","/").split("/")[-1].split(".")[0])
                    print(fileList[num].replace("\\","/").split("/")[-1].split(".")[0]).replace("_temp","")
                    try:
                        cmds.select(fileList[num].replace("\\","/").split("/")[-1].split(".")[0]).replace("_temp","")
                        cp.updateImageName()
                    except:
                        continue
                '''
                else:
                    print sys.exc_info()
                    print inspect.stack()
                '''
                    
                # Single Card Render
                try:
                    status = cp.doRender(cardType=cardType,renderType=2,forceOpenSameScene=False)
                    if "Success" in status:
                        fileHandle1 =open(successLog,'a')
                        fileHandle1.write(fileList[num] + "\r\n")
                        fileHandle1.close() 
                    elif "Failed" in status:  
                        fileHandle =open(errorLog,'a')
                        fileHandle.write(fileList[num] + "\r\n")
                        fileHandle.close()                            
                except:
                    fileHandle =open(errorLog,'a')
                    fileHandle.write(fileList[num] + "\r\n")
                    fileHandle.close()
                '''
                # 8-view Render
                if cardType == 2:
                    try:
                        status = cp.doRender(cardType=2,renderType=2,forceOpenSameScene=False)
                        if "Success" in status:
                            fileHandle1 =open(successLog,'a')
                            fileHandle1.write(fileList[num] + "\r\n")
                            fileHandle1.close()
                        elif "Failed" in status:  
                            fileHandle =open(errorLog,'a')
                            fileHandle.write(fileList[num] + "\r\n")
                            fileHandle.close()                                   
                    except:
                        fileHandle =open(errorLog,'a')
                        fileHandle.write(fileList[num] + "\r\n")
                        fileHandle.close()
                '''                            

            
            
            
def changeRenderType(empty=False):
    iconType = cmds.radioButtonGrp('irUI_renderType', q=True, sl=True)
    if iconType == 1:
        cmds.radioButtonGrp('irUI_renderSize', e=True, la3=('130x130', '70x70', 'Render Settings'))
        cmds.checkBox('bringBaseMesh',edit=True,enable=False)
        cmds.checkBox('compositeTexture',edit=True,enable=False)
        cmds.checkBox('applyToonShader',edit=True,enable=False)
        cmds.checkBox('checkAndResizeTexture',edit=True,enable=False)
        cmds.radioButtonGrp('texture_resize',e=True,enable=False)
        
    else:
        cmds.radioButtonGrp('irUI_renderSize', e=True, la3=('Player Card', 'Turn-around', 'Render Settings'))
        cmds.checkBox('bringBaseMesh',edit=True,enable=True)
        cmds.checkBox('compositeTexture',edit=True,enable=True)
        cmds.checkBox('applyToonShader',edit=True,enable=True)
        cmds.checkBox('checkAndResizeTexture',edit=True,enable=True)
        cmds.radioButtonGrp('texture_resize',e=True,enable=True)
        
        
def enableCompositeTexture(empty=False):
    status = cmds.checkBox('bringBaseMesh', q=True, value=True)
    if status:
        cmds.checkBox('compositeTexture',edit=True,enable=True)
        cmds.checkBox('compositeTexture',edit=True,value=0)
    else:
        cmds.checkBox('compositeTexture',edit=True,enable=False)
        cmds.checkBox('compositeTexture',edit=True,value=0)
        
def enableApplyToonShaderAndResizeTexture(empty=False):
    status = cmds.checkBox('compositeTexture', q=True, value=True)
    if status:
        cmds.checkBox('applyToonShader',edit=True,value=0)
        cmds.checkBox('checkAndResizeTexture',edit=True,value=0)
    else:
        cmds.checkBox('applyToonShader',edit=True,value=1)
        cmds.checkBox('checkAndResizeTexture',edit=True,value=1)
     
    
    
           
def irUI():
    if(cmds.window('irUI_window', query=True, exists=True)):
        cmds.deleteUI('irUI_window', window=True)
    win = cmds.window('irUI_window', toolbox=True, title='Render Icon')
    cmds.columnLayout()
    cmds.button(label='Create Camera', command=createMetaplaceCamera, width=200)
    cmds.button(label='Set Viewport 2.0', command=setViewportRenderSettings, width=200)
    cmds.separator()
    cmds.button(label='Convert Selected Shaders', command=convertShaders, width=200)
    cmds.separator()
    cmds.text(label='Render Folder', width=100, align='left')
    cmds.textField('irUI_imageFolder', text = CONST_ICON_FOLDER, width=200)
    cmds.text(label='Render Image File', width=100, align='left')
    cmds.textField('irUI_imageFile', text = getIconNameFromFile(), width=200)
    cmds.button(label='Get Image Name From File', command=updateImageName, width=200)
    cmds.radioButtonGrp('irUI_renderType', label='Render Type', cl2=['left','left'], nrb=2, la2=('Animation', 'Item'), vr=True, cw=(1,70), sl=1, onc=changeRenderType)
    cmds.radioButtonGrp('irUI_renderSize', label='Card Type', cl2=['left','left'], nrb=3, la3=('130x130', '70x70', 'Render Settings'), vr=True, cw=(1,70), sl=1)
    cmds.radioButtonGrp('texture_resize', label='Texture Resize', cl2=['left','left'], nrb=2, la2=('256x128', '512x256'), vr=True, cw=(1,70), sl=1,enable=False)
    # cmds.checkBox('irUI_hideObjects', label='Hide non-mesh objects', v=True)
    cmds.separator()
    cmds.checkBox('bringBaseMesh',label="Bring Base Mesh",enable=False,value=True,cc=enableCompositeTexture)
    cmds.checkBox('compositeTexture',label="Composite Texture",enable=False,value=False,cc=enableApplyToonShaderAndResizeTexture)
    cmds.checkBox('applyToonShader',label="Apply Toon Shader",enable=False,value=True)
    cmds.checkBox('checkAndResizeTexture',label="Check and Resize Texture",enable=False,value=True)
    
    cmds.button(label='Render Image', command=doRender, width=200, bgc=(00.5,1.0,0.5))
    cmds.window(win, edit=True, width=200)
    cmds.showWindow(win)

    setViewportRenderSettings()
    visible = False
    if cmds.window('unifiedRenderGlobalsWindow', q=True, ex=True):
        visible = cmds.window('unifiedRenderGlobalsWindow',q=True, vis=True)
    mel.eval('unifiedRenderGlobalsWindow()')
    cmds.window('unifiedRenderGlobalsWindow',e=True, vis=visible)
    size = (cmds.getAttr('defaultResolution.width'), cmds.getAttr('defaultResolution.height'))
    if not size[0] == size[1]:
        print('Resetting resolution to square.')
        cmds.setAttr('defaultResolution.height', size[0])
        cmds.setAttr('defaultResolution.deviceAspectRatio', 1.0)
    setHardwareRenderSettings()
