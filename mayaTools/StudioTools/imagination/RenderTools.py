from elementtree.ElementTree import *
from PIL import Image
from PIL import ImageChops
import os
import math
import string
import AlienbrainMaya

class image2D:
    def __init__(self, path = "", offset = (0, 0), size = (0, 0)):
        self.imagePath = path
        self.offset = offset
        self.size = size
        
    def dump(self):
        print(str(self.offset[0]) + "\t" + str(self.offset[1]) + "\t" + self.imagePath)
        
    def getPath(self):
        return self.imagePath

    def getOffset(self):
        return self.offset

    def getSize(self):
        return self.size
        
class worldObject:
    def __init__(self, imagePath = "", ws = (0, 0, 0), reg = (0, 0), size = (0, 0)):
        self.imagePath = imagePath
        self.position = ws
        self.registration = reg
        self.size = size
        
    def getPath(self):
        return self.imagePath
        
    def getPos(self):
        return self.position

    def getRegistration(self):
        return self.registration

    def getSize(self):
        return self.size

def getAlphaBoundingBox(im):
    imBands = im.split()
    if len(imBands) == 4:
        return imBands[3].getbbox()
    return (0, 0, im.size[0], im.size[1])
    
def compositeOverGreen(im):
    green = ImageChops.constant(im, 128)
    black = ImageChops.constant(im, 0)
    green = Image.merge("RGB", (black, green, black))
    imBands = im.split()
    if(len(imBands) == 4):
        im = Image.composite(im, green, imBands[3])
    return im

def getImageThumbnail(inImage = None, maxSize = (400, 300)):
    if inImage:
        oldSize = inImage.size
        ratio = min(maxSize[0] / float(oldSize[0]), maxSize[1] / float(oldSize[1]))
        newSize = ((inImage.size[0] * ratio), (inImage.size[1] * ratio))
        outImage = inImage.resize(newSize, int(1))
        return outImage
    return None

def generateThumbnail(inPath = None, maxSize = (400, 300)):
    if inPath:
        im = Image.open(inPath)
        tn = getImageThumbnail(im, maxSize)
        tn.save(inPath[:-4] + '_tn' + inPath[-4:])
        return inPath[:-4] + '_tn' + inPath[-4:]
    return inPath
    
def indent(elem, level=0):
    i = "\n" + level*"  "
    if len(elem):
        if not elem.text or not elem.text.strip():
            elem.text = i + "  "
        for e in elem:
            indent(e, level+1)
            if not e.tail or not e.tail.strip():
                e.tail = i + "  "
        if not e.tail or not e.tail.strip():
            e.tail = i
    else:
        if level and (not elem.tail or not elem.tail.strip()):
            elem.tail = i
    
def createObjectXML(objects, objectInfo, frames = (1, 1)):
    object = None
    for sObject in objects:
        pathElem = sObject.find(".//path")
        if pathElem != None:
            if pathElem.text == objectInfo.getPath():
                print(pathElem.text + " already exists!")
                object = sObject
    if object != None:
        objects.remove(object)
    object = SubElement(objects, "object")
    makeTagWithText(object, 'path', objectInfo.getPath())
    makeTagWithText(object, 'x', objectInfo.getPos()[0])
    makeTagWithText(object, 'y', objectInfo.getPos()[1])
    makeTagWithText(object, 'z', objectInfo.getPos()[2])
    makeTagWithText(object, 'startFrame', frames[0])
    makeTagWithText(object, 'endFrame', frames[1])

    regElem = SubElement(object, 'registration')
    makeTagWithText(regElem, 'x', objectInfo.getRegistration()[0])
    makeTagWithText(regElem, 'y', objectInfo.getRegistration()[1])
    makeTagWithText(regElem, 'width', objectInfo.getSize()[0])
    makeTagWithText(regElem, 'height', objectInfo.getSize()[1])
    return object
    
def createImageXML(images, imageInfo):
    makeTagWithText(images, 'path', imageInfo.getPath())
    path = SubElement(image, 'path')
    makeTagWithText(image, 'x', imageInfo.getOffset()[0])
    makeTagWithText(image, 'y', imageInfo.getOffset()[1])
    return image
    
def createHeightmapXML(room, imageInfo):
    heightmapElem = room.find(".//heightmap")
    if heightmapElem == None:
        heightmapElem = SubElement(room, "heightmap")
    else:
        heightmapElem.clear()
    makeTagWithText(heightmapElem, 'width', imageInfo.getSize()[0])
    makeTagWithText(heightmapElem, 'height', imageInfo.getSize()[1])
    makeTagWithText(heightmapElem, 'path', imageInfo.getPath())
    offsetElem = SubElement(heightmapElem, 'offset')
    makeTagWithText(offsetElem, 'x', imageInfo.getOffset()[0])
    makeTagWithText(offsetElem, 'y', imageInfo.getOffset()[1])
    return heightmapElem
    
def addParallaxLayer(parallax, index = 0, speed = (0, 0), images = []):
    print('addParallaxLayer(..., ' + str(index) + ', (' + str(speed[0]) + ', ' + str(speed[1]) + ')')
    for image in images:
        print('...\t' + image.getPath())
    layer = None
    for pLayer in parallax:
        indexElem = pLayer.find(".//index")
        if indexElem != None:
            if indexElem.text == str(index):
                layer = pLayer
    if layer != None:
        if len(images) == 0:
            print('removing layer')
            parallax.remove(layer)
        else:
            print('clearing layer')
            layer.clear()
    else:
        if len(images) > 0:
            print('making new layer')
            layer = SubElement(parallax, "layer")
    if len(images) > 0:
        makeTagWithText(layer, 'index', index)
        makeTagWithText(layer, 'speedH', speed[0])
        makeTagWithText(layer, 'speedV', speed[1])
        imagesElem = SubElement(layer, "images")
        for image in images:
            imageElem = createImageXML(imagesElem, image)
    else:
        print('no images')
	#dump(parallax)
    return parallax
    
def createWorldXML(fileName = ""):
    if fileName == "" or not os.path.exists(fileName):
        world = Element("world")
        land = SubElement(world, "land")
        neighborhood = SubElement(land, "neighborhood")
        room = SubElement(neighborhood, "room")
    else:
        world = parse(fileName).getroot()
    return world

def getWorldXML(fileName = ""):
    if fileName == "" or not os.path.exists(fileName):
        return None
    else:
        world = parse(fileName).getroot()
    return world

def processParallaxImage(inPath, assetImage = None):
    print("Processing Parallax image:\t" + inPath)
    world = createWorldXML(inPath[:-7] + ".xml")
    if assetImage != None:
        print('\n\nSaving Asset Image: ' + assetImage)
        im.save(assetImage)
    parallaxElem = world.find(".//parallax")
    if parallaxElem == None:
        room = world.find(".//room")
        parallaxElem = SubElement(room, "parallax")
    # addParallaxLayer(parallax, index, speed, images)
    removeElements = []
    for element in parallaxElem:
        if element.tag == 'layer_unprocessed':
            if element.text == inPath:
                removeElements.append(element)
    for element in removeElements:
        parallaxElem.remove(element)
    makeTagWithText(parallaxElem, 'layer_unprocessed', inPath)
    indent(world)
    worldFile = ElementTree(world)
    #dump(world)
    worldFile.write(inPath[:-7] + ".xml")
    
def trimObjectImage(inPath, cropExtents, offset, ajpg):
    imFile = Image.open(inPath)
    size = imFile.size
    cropExtents = (max(0, cropExtents[0]), max(0, cropExtents[1]), min(cropExtents[2], size[0] - 1), min(cropExtents[3], size[1] - 1))
    imFile = imFile.crop(cropExtents)
    offset = (offset[0] - cropExtents[0], offset[1] - cropExtents[1])
    trimSize = getAlphaBoundingBox(imFile)
    if trimSize == None:
        return None
    else:
        AlienbrainMaya.checkOutFile(inPath, 'Automatic check-out from Render Tools', 1)
        imFile = imFile.crop(trimSize)
        imFile.save(inPath)
        AlienbrainMaya.checkInFile(inPath, 'Automatic check-in from Render Tools', 3)
        offset = (offset[0] - trimSize[0], offset[1] - trimSize[1])
        if ajpg:
            ajName = inPath[:-4] + ".ajpg"
            AlienbrainMaya.checkOutFile(ajName, 'Automatic check-out from Render Tools', 1)
            os.system('java Z:/Art_Tools/AJPG_Packer/ajpg-packer-exe.jar ' + inPath)
            AlienbrainMaya.checkInFile(ajName, 'Automatic check-in from Render Tools', 3)
            inPath = ajName
    size = imFile.size
    return offset, size
    
def processObjectImage(inPath, cropExtents = (0, 0, 2047, 1535), jpgQuality = 75, position = (0, 0, 0), offset = (0, 0), frames = (1, 1), ajpg = 0):
    print("Processing Object image:\t" + inPath)
    print(cropExtents[0], cropExtents[1], cropExtents[2], cropExtents[3], jpgQuality, position[0], position[1], position[2], offset[0], offset[1], frames[0], frames[1])
    xmlFile = os.path.split(inPath)[0] + '/' + os.path.split(inPath)[1][:11] + ".xml"
    world = createWorldXML(xmlFile)
    if frames[0] == frames[1]:
        offset, size = trimObjectImage(inPath, cropExtents, offset, ajpg)
    else:
        for i in range(frames[0], frames[1] + 1):
            imFile = (inPath.split('.')[0] + '_%03d.' + inPath.split('.')[1]) % i
            offset, size = trimObjectImage(imFile, cropExtents, offset, ajpg)
    if offset == None:
        print('Empty object image.')
        return
    objects = world.find(".//objects")
    if objects == None:
        room = world.find(".//room")
        objects = SubElement(room, "objects")
    newObject = worldObject(inPath, position, offset, size)
    createObjectXML(objects, newObject, frames)
    indent(world)
    worldFile = ElementTree(world)
    worldFile.write(xmlFile)

def processCameraData(inPath, size = (1024, 768), position = (0, -35, 8), rotation = (0, 350, 0), focalLength = 26.108, aperture = (1, 0.75)):
    print(inPath, size[0], size[1], position[0], position[1], position[2], rotation[0], rotation[1], rotation[2], focalLength, aperture[0], aperture[1])
    xmlFile = os.path.split(inPath)[0] + '/' + os.path.split(inPath)[1][:11] + ".xml"
    # xmlFile = inPath + ".xml"
    world = createWorldXML(xmlFile)
    landElem = world.find(".//land")
    setFoundTagText(landElem, 'name', os.path.split(inPath)[1][0:3])
    neighborhoodElem = world.find(".//neighborhood")
    setFoundTagText(neighborhoodElem, 'name', os.path.split(inPath)[1][0:7])

    roomElem = world.find(".//room")
    removeElements = []
    for element in roomElem:
        print("Element: " + element.tag)
        if element.tag == "pixelWidth":
            removeElements.append(element)
        if element.tag == "pixelHeight":
            removeElements.append(element)
        if element.tag == "width":
            removeElements.append(element)
        elif element.tag == "height":
            removeElements.append(element)
        elif element.tag == "camera":
            removeElements.append(element)
        elif element.tag == "name":
            removeElements.append(element)
    for element in removeElements:
        roomElem.remove(element)
        
    cameraElem = SubElement(roomElem, "camera")

    makeTagWithText(roomElem, 'width', str(size[0] / 1024.0))
    makeTagWithText(roomElem, 'height', str(size[1] / 768.0))
    makeTagWithText(roomElem, 'pixelWidth', size[0])
    makeTagWithText(roomElem, 'pixelHeight', size[1])
    makeTagWithText(roomElem, 'name', os.path.split(inPath)[1][0:11])
    
    makeTagWithText(cameraElem, 'x', position[0])
    makeTagWithText(cameraElem, 'y', position[1])
    makeTagWithText(cameraElem, 'z', position[2])
    makeTagWithText(cameraElem, 'h', rotation[0])
    makeTagWithText(cameraElem, 'p', rotation[1])
    makeTagWithText(cameraElem, 'r', rotation[2])
    makeTagWithText(cameraElem, 'focalLength', focalLength)

    apertureElem = SubElement(cameraElem, "aperture")
    makeTagWithText(apertureElem, 'h', aperture[0])
    makeTagWithText(apertureElem, 'v', aperture[1])
    
    makeTagWithText(cameraElem, 'type', 1)
    makeTagWithText(cameraElem, 'left', -1)
    makeTagWithText(cameraElem, 'right', 1)
    makeTagWithText(cameraElem, 'top', 1)
    makeTagWithText(cameraElem, 'bottom', -1)
    makeTagWithText(cameraElem, 'near', 0.1)
    makeTagWithText(cameraElem, 'far', 1000)

    indent(world)
    worldFile = ElementTree(world)
    worldFile.write(xmlFile)
    
def makeTagWithText(parent, tagName, text):
    subElem = SubElement(parent, tagName)
    subElem.text = str(text)
    
def setFoundTagText(parent, tagName, text):
    found = False
    for elem in parent:
        if elem.tag == tagName:
            elem.text = text
            found = True
    if not found:
        elem = SubElement(parent, tagName)
        elem.text = text

def processHeightmap(inPath, offset = (0, 0), size = (46, 46)):
    print(inPath, size[0], size[1], offset[0], offset[1])
    im = Image.open(inPath)
    green = Image.new("RGB", size, (0, 128, 0))
    imBands = im.split()
    if(len(imBands) == 4):
        im = Image.composite(im, green, imBands[3])
    if(size[0] > 90):
        margin = (im.size[0] - 90 + (im.size[0] % 2)) / 2
        # print margin, margin, im.size[0] - margin, im.size[1] - margin
        im = im.crop((margin, margin, im.size[0] - margin, im.size[1] - margin))    
        size = im.size
    im.transpose(1).save(inPath)
    #im.save(inPath)
    xmlFile = os.path.split(inPath)[0] + '/' + os.path.split(inPath)[1][:11] + ".xml"
    world = createWorldXML(xmlFile)
    room = world.find(".//room")
    heightmap = image2D(inPath, offset, size)
    heightmapElem = createHeightmapXML(room, heightmap)
    indent(world)
    #dump(world)
    worldFile = ElementTree(world)
    worldFile.write(xmlFile)
    
def parseObjectXML(object):
    wo = worldObject()
    pathElem = object.find('.//path')
    wo.imagePath = pathElem.text
    xElem = object.find('.//x')
    yElem = object.find('.//y')
    zElem = object.find('.//z')
    wo.position = (float(xElem.text), float(yElem.text), float(zElem.text))
    # print wo.position
    regElem = object.find('.//registration')
    rxElem = regElem.find('.//x')
    ryElem = regElem.find('.//y')
    wo.registration = (int(rxElem.text), int(ryElem.text))
    return wo
    
def getExistingObjectNames(xmlPath):
    world = createWorldXML(xmlPath)
    objects = world.find(".//objects")
    objectList = []
    if objects:
        for sObject in objects:
            objectList.append(parseObjectXML(sObject))
    objectPaths = []
    if objectList:
        for sObject in objectList:
            objectPaths.append(sObject.getPath())
    objectNames = []
    if objectPaths:
        for path in objectPaths:
            objectNames.append(path.split('_')[-1].split('.')[0])
    return objectNames
    
def removeObjectsFromXML(xmlPath, objectNames = []):
    print xmlPath
    print objectNames
    world = getWorldXML(xmlPath)
    removable = []
    if not world == None:
        objects = world.find(".//objects")
        if not objects == None:
            for object in objects:
                pathElem = object.find('.//path')
                objPath = pathElem.text
                if objPath.split('_')[-1].split('.')[0] in objectNames:
                    print('removing ' + objPath)
                    removable.append(object)
    for r in removable:
        objects.remove(r)
    if len(objects) == 0:
        world.find(".//room").remove(objects)
    worldFile = ElementTree(world)
    worldFile.write(xmlPath)

def getExistingParallaxLayers(xmlPath):
    world = createWorldXML(xmlPath)
    pLayers = world.find(".//parallax")
    parallaxList = []
    if not pLayers == None:
        for pLayer in pLayers:
            if pLayer.tag == 'layer_unprocessed':
                parallaxFile = os.path.split(pLayer.text)[1].split('.')[0]
                parallaxName = 'parallax_'
                if parallaxFile[-2] == 'b':
                    parallaxName += 'background' + parallaxFile[-1]
                elif parallaxFile[-2] == 'f':
                    parallaxName += 'foreground' + parallaxFile[-1]
                parallaxList.append(parallaxName)
    return parallaxList
    
def removeParallaxFromXML(xmlPath, parallaxNames = []):
    print xmlPath
    print parallaxNames
    world = getWorldXML(xmlPath)
    removable = []
    if not world == None:
        pLayers = world.find(".//parallax")
        for pLayer in pLayers:
            parallaxFile = os.path.split(pLayer.text)[1].split('.')[0]
            print(pLayer.tag + '\t' + parallaxFile)
            if pLayer.tag == 'layer_unprocessed':
                if parallaxFile in parallaxNames:
                    print('removing ' + parallaxFile)
                    removable.append(pLayer)
        for r in removable:
            pLayers.remove(r)
        if len(pLayers) == 0:
            world.find(".//room").remove(pLayers)
        worldFile = ElementTree(world)
        worldFile.write(xmlPath)

def inputXML(xmlPath):
    world = createWorldXML(xmlPath)

























