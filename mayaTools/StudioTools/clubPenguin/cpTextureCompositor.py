######################################################################################
### textureViewer.py composites .png files to a single texture that is then mapped to 
### a lambert that can be attached via the UI to a model, for viewing in Maya
### rewritten by Kristin Weeks 2-13
### edited by Matt Antoski 01-13
######################################################################################

import sys
from PIL import Image
import maya.cmds as cmds
# import INreadJSON
import AvatarSchema
import ficus as fig

pimAvatarJsonCONSTANT = 'Z:/pim/Maya/jsonData/pim_avatar_schema.json'

class Composite():

    def __init__(self, character, schemaPath, path=''):
        self.schema = AvatarSchema.AvatarSchema(character, schemaPath)
        self.imagePieces = fig.Tree()
        self.imagePath = path
        self.imageSize = self.schema.textureSize
        
    def getPartImage(self, texture, slot):
        path = self.schema.srcTextureFolder + self.schema.getSlotTextureFolder(slot) + texture
        piece = path
        return (piece, self.schema.getSlotIndex(slot))

    def createTextureList(self, textures=[]):
        self.imagePieces = fig.Tree()
        for tex in textures:
            piece, index = self.getPartImage(tex[0], tex[1])
            self.imagePieces.grow(str(index) + '/path', piece)
            self.imagePieces.grow(str(index) + '/bbox', self.schema.getSlotBoundingBox(tex[1]))
        
    def saveCompositeTexture(self):
        try:
            compImage = Image.new('RGBA', self.imageSize, (128, 128, 128, 255))
            sizeDiff = (self.imageSize[0] / float(self.schema.textureSize[0]), self.imageSize[1] / float(self.schema.textureSize[1]))
            for index in sorted(self.imagePieces.iterkeys(), key=lambda x:int(x)):
                piece = Image.open(self.imagePieces[index]['path'])
                print 'Resizing piece: %s' % self.imagePieces[index]['path']
                newSize = (piece.size[0] * sizeDiff[0], piece.size[1] * sizeDiff[1])
                piece = piece.resize(self.imageSize)
                mask = piece.split()
                compImage = Image.composite(piece, compImage, mask[3])
            compImage.save(self.imagePath)
            print 'Composite image saved to: %s' % self.imagePath
            return True
        except:
            print 'Composite image could not be saved to: %s' % self.imagePath
            return False

##Composites the textures and returns the resulting image to writeTextureFile
def getPartEndImage(itemsNumbers, dimensions):    
    endCanvas =  Image.new("RGBA", dimensions, (0, 0, 0, 0)) 
    partCanvas = Image.new("RGBA", dimensions, (0, 0, 0, 0))
    for eachTuple in itemsNumbers:
        layer = eachTuple[0]
        partBox = eachTuple[2]        
        minx = partBox[0]
        miny = partBox[1]
        
        minBox = (minx, miny)
        if layer == "skin":
            continue
        else:
            textFieldText = cmds.textField((layer+"Layer"), query = True, text = True)
            if textFieldText != "":
                partImage = Image.open(textFieldText)
                newPartImage = partImage.resize((512, 256), Image.ANTIALIAS)
                asset = textFieldText.split('/')[-1]
                partCanvas.paste(newPartImage, minBox)
                partChannels = partCanvas.split()
                endCanvas = Image.composite(partCanvas, endCanvas, partChannels[3])
                endCanvas.save("C:/Users/krweeks/Desktop/testCanvas.png")
            else:
                continue
    return endCanvas
    
##Updates and writes the composited file textures 
def writeTextureFile(textureInfo, outFile = 'CompositedTextureTemp.png'):
    slotList = textureInfo[1]
    dimensions = textureInfo[3]
    baseLayer, b, c = slotList[0]
    texturePath = textureInfo[0] 
    xcoor, ycoor = dimensions
    baseLayerText = cmds.textField((baseLayer +"Layer"), query = True, text = True)   
    baseImage = Image.open(baseLayerText)
    newBaseImage = baseImage.resize((512, 256), Image.ANTIALIAS)
    baseCanvas = Image.new("RGBA", dimensions, (0, 0, 0, 0))
    baseCanvas.paste(newBaseImage, (0,0))
    bodyCanvas = getPartEndImage(slotList, dimensions)
    bodyChannels = bodyCanvas.split()
    bodyR, bodyG, bodyB, bodyA = bodyChannels
    bodyImage = Image.composite(bodyCanvas, baseCanvas, bodyA)
    
    bodyImage.save(texturePath + '/' + outFile)  

## Moves the chosen texture from left to right in the UI and composites that texture into the overall image
## using writeTextureFile, then reloads the file texture so that it's visible in the viewport. 
def leftToRight(list1, list2, fileGroup):

    textureInfo = INreadJSON.readJSON(pimAvatarJsonCONSTANT,'texture')
    texturePath = textureInfo[0]
    slotList = textureInfo[1]
    baseLayer, b, c = slotList[0]
  
    baseLayer1Text = cmds.textField(baseLayer + "Layer", query = True, text = True)
    if baseLayer1Text == "":
        if list2 != (baseLayer + "Layer"):
            cmds.warning("Please choose a", baseLayer, "layer, first.")
            sys.exit()  
    checkIfEmpty = cmds.textField (list2, query = True, text = True)
    if checkIfEmpty != "":
        cmds.warning("Please clear layer before adding an item.")
        sys.exit()   
    selectedLine = cmds.textScrollList ( list1, query = True, si = True)
    cmds.textScrollList ( list1, edit = True, ri = (selectedLine[0]))
    for fileTup in fileGroup:
        if fileTup[0] == selectedLine[0]:
            filePath = fileTup[1]
            print filePath
            cmds.textField (list2, edit = True, text = filePath)
            cmds.textScrollList ("mainScrollListTxtr", edit = True, append = (selectedLine[0]))
    writeTextureFile(textureInfo)
    reloadFileTexture(texturePath)

    alphabetizeMain = cmds.textScrollList("mainScrollListTxtr", query = True, ai = True)
    alphabetizeMain.sort()
    cmds.textScrollList("mainScrollListTxtr", edit = True, ra = True)
    for alpha in alphabetizeMain:
        cmds.textScrollList("mainScrollListTxtr", edit = True, append = alpha)

## Moves the chosen texture from right to left in the UI and removes that texture from the composited image.      
def rightToLeft ( list1, list2, fileGroup ):
    textureInfo = INreadJSON.readJSON(pimAvatarJsonCONSTANT,'texture')
    texturePath = textureInfo[0]

    selectedPath = cmds.textField (list2, query = True, text = True)
    cmds.textField (list2, edit = True, text = "")
    for fileTup in fileGroup:
        if fileTup[1] == selectedPath:
            fileName = fileTup[0]
            cmds.textScrollList ("mainScrollListTxtr", edit=True, ri=fileName)
            cmds.textScrollList (list1, edit = True, append = fileName)
    writeTextureFile(textureInfo)
    reloadFileTexture(texturePath)
    alphabetize = cmds.textScrollList(list1, query = True, ai = True)
    alphabetize.sort()
    cmds.textScrollList(list1, edit = True, ra = True)
    for alpha in alphabetize:
        cmds.textScrollList(list1, edit = True, append = alpha)    

## Builds and populates the tools lists of textures from the JSON file        
def populateLists(charType, slotList, texturePath):
    folderList = []
    pathList = []
    filesList = []
    
    for eachTuple in slotList:
        layer, folderX, partBox = eachTuple
        if folderX not in folderList:
            folderList.append(folderX)
    
    for each in folderList:    
        cmds.textScrollList ((each + "ScrollListTxtr"), edit = True, ra = True)
        items = cmds.getFileList ( folder = (texturePath + "/" + charType + "/texture/" + each + "/"), filespec = "*.png" )

        if items != None:            
            for piece in items:                
                noExt = piece[:-4]                
                pathList.append (texturePath + "/" + charType + "/texture/" + each + "/" + piece)
                filesList.append (noExt)
                cmds.textScrollList ((each + "ScrollListTxtr"), edit = True, append = noExt)
        else:
            continue
        alphabetize = []   
        alphabetize = cmds.textScrollList((each + "ScrollListTxtr"), query = True, ai = True)
        alphabetize.sort()
        cmds.textScrollList((each + "ScrollListTxtr"), edit = True, ra = True)
        
        for alpha in alphabetize:
            cmds.textScrollList((each + "ScrollListTxtr"), edit = True, append = alpha)      
        
    fileGroup = zip (filesList, pathList)    
    createMaterial(texturePath)

    return fileGroup        

## Creates the initial shader and connects the file texture
def createMaterial(texturePath):
    node = "compositingTest_MAT"
    group = "compositingTest_SG"
    fileNode = "compositingTest_FILE"
    if not cmds.objExists(node):
        node = cmds.shadingNode("lambert", name = "compositingTest_MAT", asShader = True)
    if not cmds.objExists(group):
        group = cmds.sets(renderable = True, noSurfaceShader = True, empty = True, name = "compositingTest_SG")
    if not cmds.objExists(fileNode):
        fileNode = cmds.shadingNode("file", name = "compositingTest_FILE", asTexture = True)
    if not cmds.isConnected((node + ".outColor"), (group + ".surfaceShader")):
        cmds.connectAttr((node + ".outColor"), (group + ".surfaceShader"))           
    if not cmds.isConnected((fileNode + ".outColor"), (node + ".color")):
        cmds.connectAttr((fileNode + ".outColor"), (node + ".color"))
    cmds.setAttr((fileNode + '.fileTextureName'), (texturePath + "/CompositedTextureTemp.png"), type = 'string')       
     
def reloadFileTexture(texturePath):
    cmds.setAttr(("compositingTest_FILE.fileTextureName"), (texturePath + "/CompositedTextureTemp.png"), type = 'string')  

## Attaches the commands to the various buttons that are built in textureViewerUI
def buttonAppend(charType, slotList, texturePath):     
    fileGroup = populateLists(charType, slotList, texturePath)
    
    for eachTuple in slotList:
        layer = eachTuple[0]
        folder = eachTuple[1] 
        cmds.button ((layer+"L"), edit = True, command = 'fileList =' + fileGroup.__repr__() +'; leftToRight(("' + (folder+"ScrollListTxtr") + '"), ("' + (layer+"Layer")+ '"), fileList )')
        cmds.button ((layer+"L"+"x"), edit = True, command = 'fileList =' + fileGroup.__repr__() +'; rightToLeft(("' + (folder+"ScrollListTxtr") + '"), ("' + (layer+"Layer")+ '"), fileList )')
    
def buildForCharType(slotList, texturePath, charType="penguin"):
    buttonAppend(charType, slotList, texturePath)
    
## Builds the UI for the tool from the JSON file            
def textureViewerUI():
    dataBuffer = INreadJSON.readJSON(pimAvatarJsonCONSTANT,'texture')
    """
    textureInfo[0] is the texture path
    textureInfo[1] is (slot, folder, (bounding box))
    textureInfo[2] will be penguin, puffle, 
    textureInfo[3] will be 512, 256 for you guys.    
    """
    textureInfo = ['','','','']
    textureInfo[0] = dataBuffer[2]
    textureInfo[1] = dataBuffer[1]
    textureInfo[2] = "penguin"
    textureInfo[3] = (512, 256)    
    
    texturePath = dataBuffer[0]    
    slotList = textureInfo[1]

    #numOfChars = 2
    
    if cmds.window("texWindow", query=True, exists=True):
        cmds.deleteUI("texWindow", window=True)
    Window = cmds.window("texWindow", title="Texture Viewer")    
    cmds.columnLayout("topColumnTxtr")
    cmds.rowColumnLayout(nc=2, cw=[(1, 315), (2, 105)])
    cmds.textScrollList("mainScrollListTxtr", h=160, ams=1)
    cmds.rowColumnLayout(nr=4)
    cmds.button(label="Connect Selected\n\tTo Material", w=104, c= ('import maya.mel as mel; mel.eval("hypergraphAssignTextureToSelection compositingTest_FILE")'))
    #exec "cmds.radioButtonGrp('characterCheck', numberOfRadioButtons= numOfChars, " + labelNumber + " = characterTypes, w=104, sl=1, vertical=True, cc = 'textureViewer3.buildForCharType()')"
    #cmds.radioButtonGrp("characterCheck", numberOfRadioButtons= numOfChars, w=104, sl=1, vertical=True, cc = "buildForCharType(slotList, texturePath)")
    cmds.radioButtonGrp("characterCheck", numberOfRadioButtons=1, l1="penguin", w=104, sl=1, vertical=True, cc = "buildForCharType(slotList, texturePath)")
    cmds.setParent("topColumnTxtr")  
    for eachTuple in slotList:
        layer = eachTuple[0]
        folder = eachTuple[1]
        
        if (cmds.frameLayout((folder+"Frame"), query=True, exists=True)) == 0:
            cmds.frameLayout((folder+"Frame"), label=folder, cll=1, cl=1, w=440, cc='import maya.cmds as cmds; cmds.window("texWindow", edit=True, h=334)')
            cmds.setParent(folder+"Frame")
            cmds.rowColumnLayout(("rcTxtr"+folder), nc=3)
            cmds.textScrollList((folder+"ScrollListTxtr"), h=100, w=220, ams=0)
            cmds.text(label="")
            cmds.rowColumnLayout((folder+"Layout"), nc=3, cw=[(1,25), (2,140), (3,25)])
        cmds.setParent((folder+"Layout"))  
        cmds.text(label="")
        cmds.text(label=(layer))
        cmds.text(label="")
        cmds.setParent((folder+"Layout"))         
        cmds.button((layer+"L"), l='-->')       
        cmds.textField((layer+"Layer"))
        cmds.button((layer+"L"+"x"), label="X")
        cmds.setParent((folder+"Layout"))
        cmds.text(label="")
        cmds.text(label="")
        cmds.text(label="")
        cmds.setParent("topColumnTxtr")
        
    buildForCharType(slotList, texturePath)
    
    cmds.showWindow(Window)
    cmds.window(Window, edit=True, tlc=[100, 0])
    cmds.window(Window, edit=True, w=440, h=334)    
##textureViewerUI()