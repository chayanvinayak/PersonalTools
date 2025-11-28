from pymel.core import *
import maya.mel as mel
import os

def importCPItem():
    addMesh = fileDialog2(dir="Z:/pim/Maya/avatars/penguin/mesh/", fm=1, okc="Import")
    openFile(addMesh[0], force=True, type="mayaAscii")
    mel.eval('DisplayShadedAndTextured;')
    textFieldButtonGrp('meshField', edit=True, text= addMesh[0])
    
def duplicateMesh():
    meshes = ls(sl=True)
    originalMesh =  meshes[0]
    duplicateMesh = duplicate(rr=True)  
    move(-70, 0, 0, duplicateMesh)

    
def applyUVTemplateAllMeshes():
    filePath = 'Z:/pim/Maya/templates/CPUVMap.jpg'
    sceneMeshes = ls(type='mesh')
    referencedMeshes = ls(type='mesh', rn=1)
    for sceneMesh in sceneMeshes:
        if sceneMesh not in referencedMeshes:
            print sceneMesh
            sg = sceneMesh.outputs(type='shadingEngine')
            sgInfo = sg[0].connections(type='materialInfo')
            fileNode = sgInfo[0].connections(type='file')
            setAttr(fileNode[0].fileTextureName, filePath, type='string')   
    
def scaleShellCP(buttonCallCP):
    mel.eval("polySelectBorderShell 0;")
    bBox = polyEvaluate(bc2=True)
    uvMinX, uvMaxX = bBox[0]
    uvMinY, uvMaxY = bBox[1]
    Udistance = uvMaxX - uvMinX
    Vdistance = uvMaxY - uvMinY
    slotScale = {"hat":(0.2891, 0.2813), "torso":(0.3672, 0.5078), "hips":(0.3672, 0.1641), "head":(0.1797, 0.2812), "hands":(0.1094, 0.5078), "beak":(0.1094, 0.1641), "back":(0.168, 0.4531), "neck":(0.1328, 0.4531), "handheld":(0.1602, 0.4531), "face":(0.1367, 0.3359), "belt":(0.25, 0.1641), "feet":(0.1, 0.335), "other":(0.2188, 0.5156)}
    multiplierU, multiplierV = slotScale[buttonCallCP]
    scaleToU = (multiplierU / Udistance)
    scaleToV = (multiplierV / Vdistance)
    polyEditUVShell(scaleU=scaleToU, scaleV=scaleToV)
    
def moveShellCP(buttonCallCP):
    mel.eval("polySelectBorderShell 0;")
    bBox = polyEvaluate(bc2=True)
    uvMinX, uvMaxX = bBox[0]
    uvMinY, uvMaxY = bBox[1]
    centerU = (uvMinX + uvMaxX) * 0.5
    centerV = (uvMinY + uvMaxY) * 0.5
    slotPlace = {"hat":(0.1523, 0.1484), "torso":(0.1914, 0.5586), "hips":(0.1914, 0.9102), "head":(0.4023, 0.1484), "hands":(0.4375, 0.5586), "beak":(0.4375, 0.9102), "back":(0.5918, 0.2344), "neck":(0.7578, 0.2344), "handheld":(0.9121, 0.2344), "face":(0.5762, 0.6445), "belt":(0.6328, 0.9102), "feet":(0.71, 0.6445), "other":(0.8828, 0.7344)}
    placementU, placementV = slotPlace[buttonCallCP]
    placementV = (1.0 - placementV)
    moveU = placementU - centerU
    moveV = placementV - centerV
    polyEditUV( u=moveU, v=moveV)
    mel.eval("polySelectBorderShell 0;")  
    
def transferSetup():
    filePath = sceneName()
    fileName = os.path.basename(filePath)
    originalMesh = fileName.split('.')[0]
    charDir = originalMesh.split('_')[1]
    itemFolder = originalMesh.split('_')[2]
    duplicateMesh = originalMesh + '1'
    psdPath = 'Z:/pim/Maya/avatars/' + charDir + '/texture/' + itemFolder + '/source/' + originalMesh + '.psd'
    pngPath = 'Z:/pim/Maya/avatars/' + charDir + '/texture/' + itemFolder + '/' + originalMesh
    if not os.path.exists(psdPath):
        warning('This item does not have a .psd file!')
    else:
        shadingNode('lambert', asShader=True, name='psdShaderForTransfer')
        shadingNode('file', asTexture=True, name='psdFileTexture')
        setAttr ("psdFileTexture.fileTextureName", psdPath, type="string")
        connectAttr ('psdFileTexture.outColor', 'psdShaderForTransfer.color')
        select(duplicateMesh)
        hyperShade(assign='psdShaderForTransfer')    

def transferMapToOriginal():
    filePath = sceneName()
    fileName = os.path.basename(filePath)
    originalMesh = fileName.split('.')[0]
    charDir = originalMesh.split('_')[1]
    itemFolder = originalMesh.split('_')[2]
    duplicateMesh = originalMesh + '1'
    psdPath = 'Z:/pim/Maya/avatars/' + charDir + '/texture/' + itemFolder + '/source/' + originalMesh + '.psd'
    pngPath = 'Z:/pim/Maya/avatars/' + charDir + '/texture/' + itemFolder + '/' + originalMesh
    originalShape = originalMesh + "Shape"
    envelope = floatField('envField', query=True, value=True)
    padding = intField('padField', query=True, value=True)
    cmds.surfaceSampler(target=originalShape, uvSet="map1", searchOffset=envelope, msd=0, searchCage=originalShape, source=duplicateMesh, mapOutput="diffuseRGB", mw=1024, mh=512, max=1, mapSpace="tangent", mapMaterials=1, shadows=0, filename=pngPath, fileFormat="png", ignoreTransforms=True, superSampling=3, filterType=0, overscan=padding, searchMethod=0, useGeometryNormals=1)
    select(originalShape)
    originalShape = ls(sl=True)
    sg = originalShape[0].outputs(type='shadingEngine')
    sgInfo = sg[0].connections(type='materialInfo')
    fileNode = sgInfo[0].connections(type='file')
    setAttr(fileNode[0].fileTextureName, (pngPath + ".png"), type='string')  
    warning('Saved to ' + pngPath + '.png')
    select(originalMesh, replace=True)
    
def cleanUpScene():
    filePath = sceneName()
    fileName = os.path.basename(filePath)
    originalMesh = fileName.split('.')[0]
    duplicateMesh = originalMesh + '1'
    delete(duplicateMesh)
    mel.eval('MLdeleteUnused')
    
def scaleAndMove(slot):
    filePath = sceneName()
    fileName = os.path.basename(filePath)
    originalMesh = fileName.split('.')[0]
    cmds.select(originalMesh, replace=True)
    uvCount = cmds.polyEvaluate(originalMesh, uv=True)
    cmds.select((originalMesh + ".map[0:" + str(uvCount - 1) +"]"), r=True)
    scaleShellCP(slot)
    moveShellCP(slot)
    select(originalMesh, r=True)
    
def dupeWithTemplate():
    meshes = ls(sl=True)
    if meshes:
        duplicateMesh()
        applyUVTemplateAllMeshes()
    else:
        warning('Please, select a mesh!')
       
def cpTransferMapsTool():

    if window('transMapsToolWindow', query=True, exists=True):
        deleteUI('transMapsToolWindow', window=True)
    window('transMapsToolWindow', title='CP Transfer Maps Tool')
    columnLayout('transMapsTopC')
    textFieldButtonGrp('meshField', label="Mesh to edit:", buttonLabel="Load", bc= importCPItem, cat=(1,'left',0))
    text(label='')
    rowColumnLayout(nc=4, cw=[(1,115),(2,100),(3,100), (4,100)])
    button(label='Duplicate w/Template', c='cpTransferMapsTool.dupeWithTemplate()')
    button(label='Transfer Setup', c='cpTransferMapsTool.transferSetup()')
    text(label='')
    button(label='Clean Scene', c= 'cpTransferMapsTool.cleanUpScene()')
    setParent('transMapsTopC')
    text(label= 'Move UV shells to slot:')
    rowColumnLayout(nc=5, cw= [(1,75),(2,75),(3,75),(4,75),(5,75)])
    button(label="hat", c= 'cpTransferMapsTool.scaleAndMove("hat")')
    button(label="head", c= 'cpTransferMapsTool.scaleAndMove("head")')
    button(label="hands", c= 'cpTransferMapsTool.scaleAndMove("hands")')
    button(label="torso", c= 'cpTransferMapsTool.scaleAndMove("torso")')
    button(label="hips", c= 'cpTransferMapsTool.scaleAndMove("hips")')
    button(label="beak", c= 'cpTransferMapsTool.scaleAndMove("beak")')
    button(label="back", c= 'cpTransferMapsTool.scaleAndMove("back")')
    button(label="face", c= 'cpTransferMapsTool.scaleAndMove("face")')
    button(label="belt", c= 'cpTransferMapsTool.scaleAndMove("belt")')
    button(label="feet", c= 'cpTransferMapsTool.scaleAndMove("feet")')
    button(label="neck", c= 'cpTransferMapsTool.scaleAndMove("neck")')
    button(label="handheld", c= 'cpTransferMapsTool.scaleAndMove("handheld")')
    button(label="other", c= 'cpTransferMapsTool.scaleAndMove("other")')
    setParent('transMapsTopC')
    text(label='')
    rowColumnLayout(nc=2, cw=[(1,115),(2,300)])
    button(label='Transfer Map', c='cpTransferMapsTool.transferMapToOriginal()')
    text(label='')
    setParent('transMapsTopC')
    rowColumnLayout(nc=4, cw=[(1,115),(2,100),(3,100), (4,100)])
    text(label='Search Envelope:')
    floatField('envField', minValue=0, maxValue=10, step=.001, value=0.15 )
    text(label='Edge Padding:')
    intField('padField', minValue=0, maxValue=10, step=1, value=5 )
           
    showWindow('transMapsToolWindow')
    window('transMapsToolWindow', edit=True, w=425, h=80)