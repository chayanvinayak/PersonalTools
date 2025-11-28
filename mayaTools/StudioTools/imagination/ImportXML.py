#   Python Module for Importing RenderTools XML back into Maya
#
#	Copyright (C) 2012 Disney Online Studios
#	written by Andy Kelts
#   Andrew.Kelts@disney.com

try:
    import maya.OpenMaya as om
    import maya.cmds as cmds
    import pymel.core as pm
except (ImportError):
    print 'Maya module(s) not found - This module will not function properly.'

import xml.etree.ElementTree as et
import os
import math
import string

def createRenderCamera():
    cam = 'renderCamera'
    if cmds.objExists(cam) == 1:
        cmds.select(cam, replace = True)
    else:
        cams = cmds.camera(hfa = 1, vfa = 0.75, fl = 26.108, displayResolution = 1)
        cam = cmds.rename(cams[0], cam)
    pm.setAttr('defaultResolution.width', 2048)
    pm.setAttr('defaultResolution.height', 1536)
    if cmds.objExists('miDefaultFramebuffer') == 1:
        pm.setAttr('miDefaultFramebuffer.width', 2048)
        pm.setAttr('miDefaultFramebuffer.height', 1536)
    return cam
    
def getXMLFloat(xml, tagName):
    element = xml.find('.//' + tagName)
    if element is None:
        return None
    return float(element.text)
    
def getXMLInt(xml, tagName):
    element = xml.find('.//' + tagName)
    if element is None:
        return None
    return int(element.text)

def connectAttr(outC, inC):
    if not cmds.isConnected(outC, inC):
        cmds.connectAttr(outC, inC, force = True)
        
def createTextureNetwork(filePath, nodeName):
    # print('createParallaxTextureNetwork(' + filePath + ', ' + nodeName + ')')
    if(not os.path.exists(filePath)):
        raise ('File does not exist: ' + filePath)

    node = nodeName + '_MAT';
    if not cmds.objExists(node):
        node = cmds.shadingNode('lambert', name = node, asShader = True)

    group = nodeName + '_SG';
    if not cmds.objExists(group):
        group = cmds.sets(renderable = True, noSurfaceShader = True, empty = True, name = group)

    fileNode = nodeName + '_FILE'
    if not cmds.objExists(fileNode):
        fileNode = cmds.shadingNode('file', asTexture = True, name = fileNode)
    
    place2D = nodeName + '_PLACE2D';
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
    cmds.setAttr((fileNode + '.fileTextureName'), filePath, type = 'string')
    return [place2D, fileNode, node, group];

def getFrustumCorner(cam, distance, roomSize = (1024, 768)):
    if not cmds.objExists(cam):
        return (0, 0)
    foc = cmds.getAttr(cam + '.focalLength')
    hfa = cmds.getAttr(cam + '.horizontalFilmAperture')
    # ratio = roomSize[1] / float(roomSize[0])
    vfa = cmds.getAttr(cam + '.verticalFilmAperture')
    # vfa = hfa * ratio
    h_fov = (0.5 * hfa) / (foc * 0.03937)
    v_fov = (0.5 * vfa) / (foc * 0.03937)
    return (distance * h_fov * 0.5, distance * v_fov * 0.5)

def getPerpDistance(cam, point):
    ptVecWs = (point[0] * 100, point[1] * 100, point[2] * 100)
    # ptVecWs = point * 100
    v = [ [ptVecWs[0], ptVecWs[1], ptVecWs[2], 1] * pm.getAttr(cam + '.worldInverseMatrix')]
    ptVecCs = [v[0][0], v[0][1],  v[0][2]]
    return v[0][2]
    
def createParallaxPiece(inPath = None, offset = (512, 512), distance = 72, roomSize = (1024, 768)):
    if not inPath:
        return None
    nodeName = os.path.split(inPath)[1].split('.')[0]
    print('****\tCreate Parallax Piece')
    print('****\t\tPath: ' + inPath)
    print('****\t\tNode: ' + nodeName)
    print('****\t\tOffset: %d, %d' % offset)
    imagePath = inPath.replace('http://dnhdevsb01.wdig.com', 'Y:')
    texNodes = createTextureNetwork(imagePath, nodeName)
    texSize = pm.getAttr(texNodes[1] + '.outSize')
    print('****\t\tSize: %d, %d' % texSize)
    ratio = (texSize[0] / float(roomSize[0]), texSize[1] / float(roomSize[1]))
    corner = getFrustumCorner('renderCamera', 1, roomSize)
    corner = (corner[0] * ratio[0] * 4.0, corner[1] * ratio[1] * 4.0)
    plane = pm.polyPlane(n = nodeName, w = corner[0], h = corner[1], sx = 1, sy = 1, ax = (0, 0, 1), cuv = 1, ch = 1)
    pm.xform(plane[0], ws=True, t=(corner[0] * 0.5, corner[1] * -0.5, 0))
    pm.makeIdentity(plane[0], apply=True, t=1, r=1, s=1)
    pm.xform(plane[0], ws = True, sp = (0, 0, 0), rp = (0, 0, 0))
    pixelDistance = corner[0] / texSize[0]
    pm.select(plane[0], replace = True)
    # Causes a warning... try to fix later
    cmds.sets(e = True, forceElement=texNodes[3])
    offset = (offset[0] - (roomSize[0] * 0.5), (roomSize[1] * 0.5) - offset[1])
    pm.xform(plane[0], r = True, os = True, t = ((pixelDistance * offset[0]), (pixelDistance * offset[1]), 0))
    return plane[0]
    
def createParallaxLayer(layer = None, roomSize = (1024, 768)):
    if not layer:
        return None
    index = getXMLInt(layer, 'index')
    images = layer.find('images')
    if not images:
        print('****\t\tNo images: %d' % index)
    else:
        pieces = []
        for image in images:
            path = image.find('.//path').text
            offset = (getXMLInt(image, 'x'), getXMLInt(image, 'y'))
            if index > 0:
                distance = 100 + (index * 2)
            else:
                distance = 10 + index
            pieces.append(createParallaxPiece(path, offset, distance, roomSize))
        if len(pieces) > 1:
            result = pm.polyUnite(pieces, n = pieces[0][0:-3], ch = False)
        else:
            result = [pieces[0]]
        pm.parent(result[0], 'renderCamera')
        pm.xform(result[0], absolute = True, os=True, t=(0, 0, 0))
        pm.xform(result[0], ro = (0, 0, 0))
        pm.xform(result[0], r = True, os = True, t = (0, 0, -distance))
        pm.xform(result[0], s = (distance, distance, distance))

def createObjectBillboard(xmlObject = None, roomSize = (1024, 768)):
    if not xmlObject:
        return None
    imagePath = xmlObject.find('path')
    pos =  (float(xmlObject.find('x').text), float(xmlObject.find('y').text), float(xmlObject.find('z').text))
    print('****\tObject: ' + str(imagePath.text))
    print('****\t\tDistance: ' + str(getPerpDistance('renderCamera', pos)))
    print('****\t\tPos: %f, %f, %f' % pos)
    reg = xmlObject.find('registration')
    offset = (getXMLInt(reg, 'x'), getXMLInt(reg, 'y'))
    # offset = (int(reg.find('x').text), int(reg.find('y').text))
    imagePath = imagePath.text.replace('http://dnhdevsb01.wdig.com', 'Y:')
    nodeName = imagePath.split('.')[0].split('_')[-1]
    # print imagePath
    # loc = pm.spaceLocator(n = nodeName + '_Locator')
    # pm.xform(loc, ws = True, t = pos)
    texNodes = createTextureNetwork(imagePath, nodeName)
    texSize = pm.getAttr(texNodes[1] + '.outSize')
    print('****\t\tSize: %d, %d' % texSize)
    ratio = (texSize[0] / float(roomSize[0]), texSize[1] / float(roomSize[1]))
    print('****\t\tRatio: %f, %f' % ratio)
    corner = getFrustumCorner('renderCamera', 1, roomSize)
    corner = (corner[0] * ratio[0] * 4.0, corner[1] * ratio[1] * 4.0)
    print('****\t\tCorner: %f, %f' % corner)

    plane = pm.polyPlane(n = nodeName, w = corner[0], h = corner[1], sx = 1, sy = 1, ax = (0, 0, 1), cuv = 1, ch = 1)
    pm.select(plane[0], replace = True)
    # Causes a warning... try to fix later
    cmds.sets(e = True, forceElement=texNodes[3])
    pm.xform(plane[0], ws=True, t=(corner[0] * 0.5, corner[1] * -0.5, 0))
    pm.makeIdentity(plane[0], apply=True, t=1, r=1, s=1)
    pm.xform(plane[0], ws = True, sp = (0, 0, 0), rp = (0, 0, 0))
    pixelDistance = corner[0] / texSize[0]
    print('****\t\tPixel Distance: %f' % pixelDistance)
    pm.xform(plane[0], ws=True, t=(offset[0] * -pixelDistance, offset[1] * pixelDistance, 0))
    pm.makeIdentity(plane[0], apply=True, t=1, r=1, s=1)
    pm.xform(plane[0], ws = True, sp = (0, 0, 0), rp = (0, 0, 0))
    # pm.xform(plane[0], ws=True, t=(offset[0], offset[1], 0))
    pm.parent(plane[0], 'renderCamera')
    pm.xform(plane[0], ws=True, t=pos)
    pm.xform(plane[0], ro = (0, 0, 0))
    scale = pm.getAttr(plane[0] + '.translateZ') * -1
    pm.xform(plane[0], s = (scale, scale, scale))
    
def rebuildHeightMesh(xmlHeightMesh):
    print('**** Rebuilding height mesh')
    width, height, offsetX, offsetY, divisions = (0, 0, 0, 0, 0)
    for element in xmlHeightMesh:
        if element.tag == 'width':
            width = int(element.text) - 1
        elif element.tag == 'height':
            height = int(element.text) - 1
        elif element.tag == 'minx':
            offsetX = int(element.text)
        elif element.tag == 'miny':
            offsetZ = int(element.text)
        elif element.tag == 'divisions':
            divisions = int(element.text)
    offsetX += width / 2.0
    offsetZ += height / 2.0
    print ('****\t\tWidth: %d' % width)
    print ('****\t\tHeight: %d' % height)
    print ('****\t\tOffsetX: %d' % offsetX)
    print ('****\t\tOffsetY: %d' % offsetY)
    print ('****\t\tDivisions: %d' % divisions)
    plane = cmds.polyPlane(width = width, height = height, sx = (width / divisions), sy = (height / divisions))
    plane[0] = cmds.rename(plane[0], 'MetaplaceHeightData')
    # pm.setAttr(plane[0] + '.rotateY', 180)
    # pm.makeIdentity(plane[0], apply=True, r = True)
    # pm.delete(plane[0], ch=True)
    
    vCount = pm.polyEvaluate(plane[0], vertex=True) - 1
    heightData = xmlHeightMesh.find('heightdata')
    for element in heightData:
        points = element.text.split(' ')
        points.reverse()
        for point in points:
            if point:
                cmds.xform(plane[0] + '.vtx[' + str(vCount) + ']', relative = True, t = [0, float(point), 0])
                vCount -= 1
    pm.setAttr(plane[0] + '.translateX', offsetX)
    pm.setAttr(plane[0] + '.translateZ', offsetZ)
    pm.setAttr(plane[0] + '.overrideEnabled', 1)
    pm.setAttr(plane[0] + '.overrideShading', 0)
    
def ImportXML(xmlPath = None, newScene = True):
    print('**** Begin ImportXML')
    if not xmlPath:
        print('No XML path provided, quitting')
        return None
    print('****\t' + xmlPath)
    xmlWorld = et.parse(xmlPath).getroot()
    xmlCamera = xmlWorld.find(".//camera")
    if xmlCamera is None:
        print('**** No camera data in XML, cannot continue')
        return None
    # et.dump(xmlCamera)
    if newScene:
        cmds.file(force=True, new=True)
        print('****\tStarting new scene...')
    roomSize = (int(xmlWorld.find('.//pixelWidth').text), int(xmlWorld.find('.//pixelHeight').text))
    print('****\tRoomSize: %d, %d' % roomSize)
    cmds.currentUnit( linear='m' )
    renderCamera = createRenderCamera()
    print('****\t\tCamera: ' + renderCamera)
    camDict = {
        'x' : 'translateX',
        'y' : 'translateY',
        'z' : 'translateZ',
        'h' : 'rotateY',
        'p' : 'rotateX',
        'r' : 'rotateZ',
        'focalLength' : 'focalLength',
        'near' : 'nearClipPlane',
        'far' : 'farClipPlane',
        } 
    for element in xmlCamera:
        if element.tag in camDict:
            print('****\t\t' + element.tag + ': ' + element.text) 
            pm.setAttr(renderCamera + '.' + camDict[element.tag], float(element.text))
        elif element.tag == 'aperture':
            for aperElem in element:
                if aperElem.tag in ['h', 'v']:
                    print('****\t\t' + aperElem.tag + ': ' + aperElem.text) 
                    pm.setAttr(renderCamera + '.' + aperElem.tag + 'fa', float(aperElem.text))
    pixelWidth = getXMLInt(xmlWorld, 'pixelWidth')
    pixelHeight = getXMLInt(xmlWorld, 'pixelHeight')
    pm.setAttr('defaultResolution.width', pixelWidth)
    pm.setAttr('defaultResolution.height', pixelHeight)
    if cmds.objExists('miDefaultFramebuffer') == 1:
        pm.setAttr('miDefaultFramebuffer.width', pixelWidth)
        pm.setAttr('miDefaultFramebuffer.height', pixelHeight)
    pm.setAttr('defaultResolution.width', pixelWidth)
    pm.setAttr('defaultResolution.height', pixelHeight)
    pm.setAttr('defaultResolution.deviceAspectRatio', pixelWidth / float(pixelHeight))
    for object in xmlWorld.find('.//objects'):
        createObjectBillboard(object, roomSize)
    for layer in xmlWorld.find('.//parallax'):
        createParallaxLayer(layer, roomSize)
    rebuildHeightMesh(xmlWorld.find('.//heightmapexport'))
    