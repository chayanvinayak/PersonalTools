try:
    import maya.cmds as cmds
    import maya.mel as mel
except (ImportError):
    print 'Maya module(s) not found - This module will not function properly.'

from PIL import Image
import os
import math

def lockTranforms(node, value):
    cmds.setAttr((node + ".tx"), lock = value)
    cmds.setAttr((node + ".ty"), lock = value)
    cmds.setAttr((node + ".tz"), lock = value)
    cmds.setAttr((node + ".rx"), lock = value)
    cmds.setAttr((node + ".ry"), lock = value)
    cmds.setAttr((node + ".rz"), lock = value)
    cmds.setAttr((node + ".sx"), lock = value)
    cmds.setAttr((node + ".sy"), lock = value)
    cmds.setAttr((node + ".sz"), lock = value)

def setLockedAttr(node, value):
    if cmds.referenceQuery(node, inr = True):
        return
    cmds.setAttr(node, lock = False)
    cmds.setAttr(node, value)
    # cmds.setAttr(node, lock = True)

def lockRenderGlobals(locked):
    cmds.setAttr('defaultResolution.width', lock = locked)
    cmds.setAttr('defaultResolution.height', lock = locked)
    cmds.setAttr('defaultResolution.deviceAspectRatio', lock = locked)
    if(cmds.objExists('miDefaultFramebuffer')):
        cmds.setAttr('miDefaultFramebuffer.width', lock = locked)
        cmds.setAttr('miDefaultFramebuffer.height', lock = locked)

def getFrustumCorner(cam, distance):
    if not cmds.objExists(cam):
        return (0, 0)
    foc = cmds.getAttr(cam + '.focalLength')
    hfa = cmds.getAttr(cam + '.horizontalFilmAperture')
    roomSize = getRoomSize()
    ratio = roomSize[1] / float(roomSize[0])
    # vfa = cmds.getAttr(cam + '.verticalFilmAperture')
    vfa = hfa * ratio
    h_fov = (0.5 * hfa) / (foc * 0.03937)
    v_fov = (0.5 * vfa) / (foc * 0.03937)
    return (distance * h_fov * 0.5, distance * v_fov * 0.5)

def connectAttr(outC, inC):
    if not cmds.isConnected(outC, inC):
        cmds.connectAttr(outC, inC, force = True)
        
def createParallaxTextureNetwork(filePath, layerName):
    # print('createParallaxTextureNetwork(' + filePath + ', ' + layerName + ')')
    abbr = layerName[12:14]
    # print filePath
    if(not os.path.exists(filePath + layerName)):
        raise ('File does not exist: ' + filePath)

    node = 'parallax_' + abbr + '_MAT';
    if not cmds.objExists(node):
        node = cmds.shadingNode('lambert', name = node, asShader = True)

    group = 'parallax_' + abbr + '_SG';
    if not cmds.objExists(group):
        group = cmds.sets(renderable = True, noSurfaceShader = True, empty = True, name = group)

    fileNode = 'parallax_' + abbr + '_FILE'
    if not cmds.objExists(fileNode):
        fileNode = cmds.shadingNode('file', asTexture = True, name = fileNode)
    
    place2D = 'parallax_' + abbr + '_PLACE2D';
    if not cmds.objExists(place2D):
        place2D = cmds.shadingNode('place2dTexture', asUtility = True, name = place2D)
        
    connectAttr((node + '.outColor'), (group + '.surfaceShader'))
    connectAttr((fileNode + '.outColor'), (node + '.color'))
    connectAttr((fileNode + '.outTransparency'), (node + '.transparency'))

    for c in ['coverage', 'translateFrame', 'rotateFrame', 'mirrorU', 'mirrorV', 'stagger', 'wrapU', 'wrapV', 'repeatUV', 
            'rotateUV', 'noiseUV', 'vertexUvOne', 'vertexUvTwo', 'vertexUvThree', 'vertexCameraOne', 'uvFilterSize']:
        connectAttr((place2D + '.' + c), (fileNode + '.' + c))

    cmds.setAttr((place2D + '.mirrorU'), True)
    cmds.setAttr((place2D + '.mirrorV'), True)
    cmds.setAttr((place2D + '.wrapU'), False)
    cmds.setAttr((place2D + '.wrapV'), False)

    connectAttr((place2D + '.outUV'), (fileNode + '.uv'))
    cmds.setAttr((fileNode + '.fileTextureName'), filePath + layerName, type = 'string')
    return [place2D, fileNode, node, group];

def setParallaxDistance(group, distance):
    print('setParallaxDistance(' + group + ', ' + str(distance) + ')')
    if not cmds.objExists(group + '_preview'):
        print(group + '_preview does not exist.')
        return
    cmds.setAttr((group + '.parallaxDistance'), distance)
    setLockedAttr((group + '_preview.translateZ'), (-distance))
    setLockedAttr((group + '_preview.scaleX'), distance)
    setLockedAttr((group + '_preview.scaleY'), distance)

def createParallaxGroup(groupName, size, parallaxSize, basename):
    #print('createParallaxGroup(' + groupName + ', (' + size[0] + ', ' + size[1] + '), ' + basename + ')')
    if not cmds.objExists(groupName):
        cmds.group(name = groupName, empty = True)[0]
    if not cmds.objExists(groupName + ".parallaxDistance"):
        cmds.addAttr(groupName, k = 0, h = 1, at = 'float', ln = 'parallaxDistance', sn = 'pd', min = 0, max = 10000, dv = 1)

    ratio = (size[0] / float(parallaxSize[0]), size[1] / float(parallaxSize[1]))
    corner = getFrustumCorner('renderCamera', 1)
    corner = (corner[0] * ratio[0], corner[1] * ratio[1])
    selected = cmds.ls(sl=True)
    if cmds.objExists(groupName + "_preview"):
        cmds.delete(groupName + '_preview')
    plane = cmds.polyPlane(w = corner[0] * 4, h = corner[1] * 4, sx = 1, sy = 1, ax = (0, 0, 1), cuv = 1, ch = 1)
    cmds.select(plane[0], replace = True)
    # Causes a warning... try to fix later
    cmds.sets(e = True, forceElement=("parallax_" + basename + "_SG"))
    plane[0] = cmds.rename(plane[0], (groupName + "_preview"))
    # cmds.setAttr((plane[0] + ".visibility"), 0)
    rangeNode = cmds.shadingNode('setRange', asUtility = True)
    rangeNode = cmds.rename(rangeNode, (groupName + "_range"))
    cmds.parent(plane[0], 'renderCamera', relative = True)
    if(len(selected) > 0):
        cmds.select(selected, replace = True)
    else:
        cmds.select(clear=True)

def getRoomSize():
    return (cmds.intField('vrrt_roomWidthText', q = True, v = True), cmds.intField('vrrt_roomHeightText', q = True, v = True))

def setParallaxSize(size = (1024, 768)):
    lockRenderGlobals(0)
    cmds.intField('vrrt_roomWidthText', edit = True, v = size[0])
    cmds.intField('vrrt_roomHeightText', edit = True, v = size[1])
    cmds.setAttr('defaultResolution.width', lock = False)
    cmds.setAttr('defaultResolution.height', lock = False)
    cmds.setAttr('defaultResolution.pixelAspect', lock = False)
    cmds.setAttr('defaultResolution.width', size[0])
    cmds.setAttr('defaultResolution.height', size[1])
    cmds.setAttr('defaultResolution.deviceAspectRatio', size[0] / float(size[1]))
    cmds.setAttr('renderCamera.verticalFilmAperture', size[1] / float(size[0]))
    # lockRenderGlobals(1)
    
def doLayerImport(folder, background, layers):
    print('Importing parallax layers from: ' + folder)
    if(not os.path.exists(folder)):
        raise ('Folder does not exist: ' + folder)
    size = (1024, 768)
    texNodes = createParallaxTextureNetwork(folder, background)
    size = cmds.getAttr(texNodes[1] + '.outSize')[0]
    setParallaxSize(size)
    for layer in layers:
        print layer
        groupName = 'parallax_'
        if layer[12] == 'b':
            groupName += 'background' + layer[13]
        elif layer[12] == 'f':
            groupName += 'foreground' + layer[13]
        else:
            continue
        texNodes = createParallaxTextureNetwork(folder, layer)
        layerSize = cmds.getAttr(texNodes[1] + '.outSize')[0]
        
        group = createParallaxGroup(groupName, layerSize, size, layer[12:14])
        if layer[12] == 'f':
            setParallaxDistance(groupName, (1 / float(layer[13])) + 10)
        elif layer[12] == 'b':
            setParallaxDistance(groupName, 36 * (float(layer[13]) + 1))
    mel.eval('vrrt_setUI()')

def importLayers():
    multipleFilters = "Middleground Layer (*_b1.png);;All Files (*.*)"
    result = cmds.fileDialog2(cap="Select walk-able layer to import",fileFilter=multipleFilters, ds=2, fm=1, okc="Select")
    folder = os.path.split(result[0])[0] + '/'
    file = os.path.split(result[0])[1]
    if not file[12:14] == 'b1':
        result = cmds.confirmDialog(t='Problem!', m='Selected file is not background1. Cannot continue.', button=['OK'])
    else:
        layers = cmds.getFileList(fld = folder, fs = (file[0:12] + '??.png'))
        print (file[0:12] + '??.png')
        print layers
        doLayerImport(folder, file, layers)

def createRenderCamera():
    selected = cmds.ls(sl = True, l = True)
    cam = 'renderCamera'
    if cmds.objExists(cam) == 1:
        cmds.select(cam, replace = True)
    else:
        cams = cmds.camera(hfa = 1, vfa = 0.75, fl = 26.108, displayResolution = 1)
        cam = cmds.rename(cams[0], cam)
    setLockedAttr('defaultResolution.width', 2048)
    setLockedAttr('defaultResolution.height', 1536)
    if cmds.objExists('miDefaultFramebuffer') == 1:
        setLockedAttr('miDefaultFramebuffer.width', 2048)
        setLockedAttr('miDefaultFramebuffer.height', 1536)
    createCameraMatte(cam)
    cmds.select(selected, replace = True)
    return cam