######################################################################################
### textureViewer.py composites .png files to a single texture that is then mapped to 
### a lambert that can be attached via the UI to a model, for viewing in Maya
### rewritten by Kristin Weeks 3-12
######################################################################################

import sys
from PIL import Image
import maya.cmds as cmds
import maya.mel as mel
import INreadJSON

## Checks and sets the optionVar with the JSON file to read
def jsonFileCheck():
    if cmds.optionVar( exists='jsonMayaToolsSchema'):
        jsonSchemaToRead = cmds.optionVar( q='jsonMayaToolsSchema')
    else:
        jsonSchemaList = cmds.fileDialog2( fm=4, cap= "JSON Schema to Read", okc="Use this file")
        jsonSchemaToRead = jsonSchemaList[0]
        cmds.optionVar( sv=('jsonMayaToolsSchema', jsonSchemaToRead))
    return jsonSchemaToRead

##Composites the textures and returns the resulting image to writeTextureFile
def getPartEndImage(itemsNumbers, dimensions):
  endCanvas =  Image.new("RGBA", dimensions, (0, 0, 0, 0)) 
  partCanvas = Image.new("RGBA", dimensions, (0, 0, 0, 0))
  for eachTuple in itemsNumbers:
      layer, folder, partBox = eachTuple
      minx, miny, maxx, maxy = partBox
      minBox = (minx, miny)
      if layer == "skin":
          continue
      else:
          textFieldText = cmds.textField((layer+"Layer"), query = True, text = True)
          if textFieldText != "":
                partImage = Image.open(textFieldText)
                asset = textFieldText.split('/')[-1]
                if ((asset.split('_')[1]) == 'legs') and ((asset.split('_')[2]) == 'base'):
                    minBox = (101, 256)
                elif ((asset.split('_')[1]) == 'legs') and ((asset.split('_')[2]) != 'base'):
                    minBox = (256, 308)
                partCanvas.paste(partImage, minBox)
                partChannels = partCanvas.split()
                R,G,B,A = partChannels
                endCanvas = Image.composite(partCanvas, endCanvas, A)
          else:
                continue
  return endCanvas
 
##Updates and writes the composited file textures 
def writeTextureFile(textureInfo):
  slotList = textureInfo[1]
  dimensions = textureInfo[3]
  baseLayer, b, c = slotList[0]
  texturePath = textureInfo[0] 
  xcoor, ycoor = dimensions
  baseLayerText = cmds.textField((baseLayer +"Layer"), query = True, text = True)
  baseImage = Image.open(baseLayerText)
  baseImage.resize((ycoor,ycoor), Image.ANTIALIAS)
  baseCanvas = Image.new("RGBA", dimensions, (0, 0, 0, 0))
  baseCanvas.paste(baseImage, (0,0))
  bodyCanvas = getPartEndImage(slotList, dimensions)
  bodyChannels = bodyCanvas.split()
  bodyR, bodyG, bodyB, bodyA = bodyChannels
  bodyImage = Image.composite(bodyCanvas, baseCanvas, bodyA)

  bodyImage.save(texturePath + "/CompositedTextureTemp.png")  

## Moves the chosen texture from left to right in the UI and composites that texture into the overall image
## using writeTextureFile, then reloads the file texture so that it's visible in the viewport. 
def leftToRight(list1, list2, fileGroup):
  textureInfo = []
  textureInfo = INreadJSON.readJSON((cmds.optionVar( q='jsonMayaToolsSchema')),'texture')
  texturePath = textureInfo[0]
  slotList = textureInfo[1]
  selectedLine =[]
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
      cmds.textField (list2, edit = True, text = filePath)
      cmds.textScrollList ("mainScrollListTxtr", edit = True, append = (selectedLine[0]))
  writeTextureFile(textureInfo)
  reloadFileTexture(texturePath)
  
  alphabetizeMain = []
  alphabetizeMain = cmds.textScrollList("mainScrollListTxtr", query = True, ai = True)
  alphabetizeMain.sort()
  cmds.textScrollList("mainScrollListTxtr", edit = True, ra = True)
  for alpha in alphabetizeMain:
      cmds.textScrollList("mainScrollListTxtr", edit = True, append = alpha)

## Moves the chosen texture from right to left in the UI and removes that texture from the composited image.      
def rightToLeft ( list1, list2, fileGroup ):
    textureInfo = []
    textureInfo = INreadJSON.readJSON((cmds.optionVar( q='jsonMayaToolsSchema')),'texture')
    texturePath = textureInfo[0]    
    selectedPath = cmds.textField (list2, query = True, text = True)
    cmds.textField (list2, edit = True, text = "")
    for fileTup in fileGroup:
      if fileTup[1] == selectedPath:
        fileName = fileTup[0]
        cmds.textScrollList ("mainScrollListTxtr", edit = True, ri = fileName)
        cmds.textScrollList (list1, edit = True, append = fileName)
    writeTextureFile(textureInfo)
    reloadFileTexture(texturePath)
    alphabetize = []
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
      items = cmds.getFileList ( folder = (texturePath + "/" + charType + "/" + each + "/"), filespec = "*.png" )
      if items != None: 
          for piece in items:
              noExt = piece[:-4]
              if noExt.endswith('_col'):        
                  pathList.append (texturePath + "/" + charType + "/" + each + "/" + piece)
                  filesList.append (noExt)
                  cmds.textScrollList ((each + "ScrollListTxtr"), edit = True, append = noExt)
              else:
                  continue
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
        layer, folder, partBox = eachTuple 
        cmds.button ((layer+"L"), edit = True, command = 'fileList =' + fileGroup.__repr__() +'; textureViewer3.leftToRight(("' + (folder+"ScrollListTxtr") + '"), ("' + (layer+"Layer")+ '"), fileList )')
        cmds.button ((layer+"L"+"x"), edit = True, command = 'fileList =' + fileGroup.__repr__() +'; textureViewer3.rightToLeft(("' + (folder+"ScrollListTxtr") + '"), ("' + (layer+"Layer")+ '"), fileList )')

def buildForCharType():
    textureInfo = []
    textureInfo = INreadJSON.readJSON((cmds.optionVar( q='jsonMayaToolsSchema')),'texture')
    texturePath = textureInfo[0]
    slotList = textureInfo[1]  
    characterTypes = textureInfo[2]
    selBut = cmds.radioButtonGrp('characterCheck', query=True, select=True)
    charType = characterTypes[(selBut - 1)]
    buttonAppend(charType, slotList, texturePath)
    
## Builds the UI for the tool from the JSON file            
def textureViewerUI():
    jsonFileCheck()
    textureInfo = []
    textureInfo = INreadJSON.readJSON((cmds.optionVar( q='jsonMayaToolsSchema')),'texture')
    slotList = textureInfo[1]
    characterTypes = textureInfo[2]
    numOfChars = len(characterTypes)
    labelNumber = ("labelArray" + str(numOfChars))
    
    if cmds.window("texWindow", query=True, exists=True):
        cmds.deleteUI("texWindow", window=True)
    Window = cmds.window("texWindow", title="Texture Viewer")    
    cmds.columnLayout("topColumnTxtr")
    cmds.rowColumnLayout(nc=2, cw=[(1, 315), (2, 105)])
    cmds.textScrollList("mainScrollListTxtr", h=160, ams=1)
    cmds.rowColumnLayout(nr=4)
    cmds.button(label="Connect Selected\n\tTo Material", w=104, c= ('import maya.mel as mel; mel.eval("hypergraphAssignTextureToSelection compositingTest_FILE")'))
    exec "cmds.radioButtonGrp('characterCheck', numberOfRadioButtons= numOfChars, " + labelNumber + " = characterTypes, w=104, sl=1, vertical=True, cc = 'textureViewer3.buildForCharType()')"
    cmds.setParent("topColumnTxtr")  
    for eachTuple in slotList:
         layer, folder, partBox = eachTuple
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
    
    cmds.showWindow(Window)
    cmds.window(Window, edit=True, tlc=[100, 0])
    cmds.window(Window, edit=True, w=440, h=334) 
    buildForCharType()