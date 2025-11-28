import runpy
import sys, os, subprocess, stat, shutil
import math
import subprocess
import datetime
from time import gmtime, strftime, ctime, strptime
import inspect
from threading import Thread
#sys.path.append("C:/Program Files/Autodesk/Maya2012/Python/lib/site-packages")
''' ------------ Configuration Section ---------------- '''
    
renderCamera = "renderCamera"
gRoomSize = [int(1024), int(768)]
pythonExe = "Z:/Art_Tools/python/Python26_32bit/python.exe"

metaplaceExportPath = 'Y://ms4_assets/' 
renderfarm_filePath = "Y:/renderfarm/renderfarm.txt"
AlienbrainPlugin = "Z:/Art_Tools/maya/plug-ins/2012x64/Alienbrain for Maya2012_x64.mll"
errorReportFile = "Y:/renderfarm/errorReport_renderTool.txt"
conceptArtFileFormat = ".png"
compression = 60

''' ----------------- Library Load ---------------------------------'''
'''-----------------------------------------------------------------'''

def mapDrive():
    if not os.path.exists("Y:"):
        try:
            summary = subprocess.Popen("C:\\Windows\\System32\\net.exe use y: \\\\dnhdevsb01.wdig.com\\imagination /user:WDIG\\ftp ", shell=True, stdout=subprocess.PIPE)
            out, err = summary.communicate()
        except:
            print("Y drive not mapped")

            
def reportError(msg):
    mapDrive()
    now = ctime()
    machineName = os.getenv('COMPUTERNAME')
    fileHandle = open(errorReportFile, "a")
    fileHandle.write(msg)
    fileHandle.write(", " + machineName + " , " + "   at : " + strftime("%a, %d %b %Y, %H:%M:%S +0000", strptime(now)))
    fileHandle.write("\r\n")
    fileHandle.close()
    print msg

''' ---- Open Maya Functions --------------------------------------'''
    
def nameToNode(name):
    selectionList = OpenMaya.MSelectionList()
    selectionList.add(name)
    node = OpenMaya.MObject()
    selectionList.getDependNode(0, node)
    return node
    
def nameToNodePlug(attrName, nodeObject):
    depNodeFn = OpenMaya.MFnDependencyNode(nodeObject)
    attrObject = depNodeFn.attribute(attrName)
    plug = OpenMaya.MPlug(nodeObject, attrObject)
    return plug   
    

''' ------------------------------------------------------------- '''

path = sys.path

''' Import Report Error Script File '''

newPath = "Z:/Art_Tools/maya/python/imagination/renderTool"
if not (newPath in path):
    sys.path.append(newPath)
try:
    #from renderTool import reportError as reportError
    import reportError
    reload(reportError)
except:
    reportError("ReportError Library not Loaded")
#sys.path.remove(newPath) - not removing this path because maya Render Shelf is removing it.



new_path = "C:/Program Files/Autodesk/Maya2012/Python/lib/site-packages"

if not (new_path in path):
    sys.path.append(new_path)
try:
    import maya.cmds as cmds
    import maya.mel as mel
    import maya.OpenMaya as OpenMaya
except:
    reportError.reportError("\n\nMaya Libraries not loaded\n\n" , inspect.stack()) 

try:
    import pymel.core as pm 
except:
    reportError.reportError("\n\nPyMel Libraries not loaded\n\n" , inspect.stack()) 
       
sys.path.remove(new_path) 

new_path = "Z:/Art_Tools/python/libs/2.7"
if not (new_path in path):
    sys.path.append(new_path)
try:
    from elementtree.ElementTree import *
    from xml.etree import ElementTree as eT
except:
    reportError.reportError("ElementTree Library not loaded" , inspect.stack())
try:
    from PIL import Image
    from PIL import ImageChops
except:
    reportError.reportError("Python Image Library not loaded" , inspect.stack())

sys.path.remove(new_path)

new_path = "Z:/Art_Tools/python/Libs/2.6/PyQt64bit/Lib/site-packages"
if not (new_path in path):
    sys.path.append(new_path)
try:
    from PyQt4 import QtGui, QtCore, uic

except:
    reportError.reportError("\n\npyQT Libraries not loaded\n\n" , inspect.stack())
sys.path.remove(new_path)

new_path = "Z:/Art_Tools/maya/python/libraries"
if not (new_path in path):
    sys.path.append(new_path)
try:
    try:
        if not cmds.pluginInfo(AlienbrainPlugin, query=True, loaded=True):
            cmds.loadPlugin(AlienbrainPlugin)
    except:
        reportError.reportError(str(sys.exc_info()).replace(",", "-") , inspect.stack())
    import AlienbrainMaya
    reload(AlienbrainMaya)
    
except:
    reportError.reportError(str(sys.exc_info()).replace(",", "-") , inspect.stack())
    print()
try:
    import HeightMesh
    reload(HeightMesh)

except:
    reportError.reportError(str(sys.exc_info()).replace(",", "-") + "Height Mesh Library not loaded" , inspect.stack())

#sys.path.remove(new_path) 
# as this path is being used by other tools as well 

new_path = "Z:/Art_Tools"
if not (new_path in path):
    sys.path.append(new_path)
try:
    from python.imagination import RenderTools as rts
    reload(rts)
    from python.imagination import xmlMover

except:
    reportError.reportError("RenderTools Libraries - For Art Export not loaded" , inspect.stack())
sys.path.remove(new_path)


''' import Height Map API '''
new_path = "Z:/Art_Tools/maya/python/imagination/renderTool"
if not (new_path in path):
    sys.path.append(new_path)
try:
    import exportHeightXML
    reload(exportHeightXML)
except:
    reportError.reportError("Heightmap API not loaded" , inspect.stack())
sys.path.remove(new_path)

''' import Parallax Optimize '''
new_path = "Z:/Art_Tools/python/imagination"
if not (new_path in path):
    sys.path.append(new_path)
try:
    import parallaxOptimize
    reload(parallaxOptimize)
except:
    reportError.reportError("Optimize Parallax not loaded" , inspect.stack())
sys.path.remove(new_path)

fileExt = "png"
ui_filename = os.path.dirname(__file__).replace("\\", "/") + "/renderTool.ui"
form_class, base_class = uic.loadUiType(ui_filename)

# Clear Text of script editor in Maya
try:
    cmds.scriptEditorInfo(clearHistory=True)
except:
    pass


def error(msg):
    print(msg)
    cmds.confirmDialog(t="Error", m=msg, button="Ok")
    cmds.error(msg)  





def readFileInfo(fileFullPath="", sender=""):
    if fileFullPath == "":
        fileFullPath = cmds.file(q=True, sn=True)
        file = ""
        fileName = ""
        fileExt = ""
        directoryPath = ""
        if (fileFullPath == ""):
            if sender == "reference":
                error("File must be saved before reading or writing any reference .")
            else:
                fd = QtGui.QFileDialog()
                try:
                    fd.setDirectory("Z:/ThemePark/maya/scenes/environment")
                except:
                    pass 
                fileFullPath = str(fd.getOpenFileName().replace("\\", "/")).strip("\n")
                print(fileFullPath)
                if not fileFullPath == "":
                    try:
                        #pass
                        cmds.file(fileFullPath, f=True, o=True)
                        file = fileFullPath.split("/")[len(fileFullPath.split("/")) - 1]
                        fileName = file.split(".")[0]
                        fileExt = file.split(".")[1]
                        directoryPath = (cmds.file(q=True, sn=True)).replace(cmds.file(q=True, sn=True, shn=True), "")
                    except:
                        print(fileFullPath)
                        msg = "Can not open file : " + fileFullPath
                        #reportError.reportError(msg)
                        #error(msg)
                        file = ""
                        fileName = ""
                        fileExt = ""
                        directoryPath = ""
                    
            #file = ""

         
        else:       
            file = fileFullPath.split("/")[len(fileFullPath.split("/")) - 1]
            fileName = file.split(".")[0]
            fileExt = file.split(".")[1]
            directoryPath = (cmds.file(q=True, sn=True)).replace(cmds.file(q=True, sn=True, shn=True), "")
    else:
        file = fileFullPath.split("/")[len(fileFullPath.split("/")) - 1]
        fileName = file.split(".")[0]
        fileExt = file.split(".")[1]
        tempPath = fileFullPath.split("/")[0:len(fileFullPath.split("/")) - 1]
        directoryPath = ""
        for i in tempPath:
            directoryPath += i + "/"
        directoryPath = directoryPath.rstrip("/")    
              
    fileDictionary = {'fileName':fileName, 'fileExt':fileExt, 'directoryPath':directoryPath, 'fileFullPath': fileFullPath }
    return(fileDictionary)

fileInfo = readFileInfo()



class ThreadWithReturnValue(Thread):
    def __init__(self, group=None, target=None, name=None,
                 args=(), kwargs={}, Verbose=None):
        Thread.__init__(self, group, target, name, args, kwargs, Verbose)
        self._return = None
    def run(self):
        if self._Thread__target is not None:
            self._return = self._Thread__target(*self._Thread__args,
                                                **self._Thread__kwargs)
    def join(self):
        Thread.join(self)
        return self._return




   
    



class image2D:
    def __init__(self, path="", offset=(0, 0), size=(0, 0)):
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
      
class WorldObject:
    def __init__(self, imagePath="", ws=(0, 0, 0), reg=(0, 0), size=(0, 0)):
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

class CameraOperations():
    
    def getRenderCamera(self):
        if cmds.objExists('renderCamera'):
            return "renderCamera"
        elif cmds.objExists("*:renderCamera"):
            cmds.select("*:renderCamera")
            renderCameras = cmds.ls(sl=True)
            if len(renderCameras) > 1:
                print("More than one renderCamera exist")
            else:
                return renderCameras[0]
        else:       
            #cmds.error("No render camera exists in the scene.")
            return None 
    
    def createRenderCamera(self):
        selected = cmds.ls(sl=True, l=True)
        cam = self.getRenderCamera()
        if not cam:
            cams = cmds.camera(hfa=1, vfa=0.75, fl=26.108, displayResolution=1)
            cmds.rename(cams[0], renderCamera)
            cmds.xform(renderCamera, t=(0, 8, 35), ro=(-10, 0, 0), s=(1, 1, 1))
        else:
            cmds.select(cam, r=True)
        try:
            cmds.select(selected, r=True)
        except:
            pass
        return cam
    
    def setCameraSettings(self, renderCamera="renderCamera", defaultHfo=0, defaultVfo=0, cameraHfo="", cameraVfo=""):
            filmOffset = []
            filmOffset.append(cmds.getAttr(renderCamera + "Shape.horizontalFilmOffset"))
            filmOffset.append(cmds.getAttr(renderCamera + "Shape.verticalFilmOffset"))    
            
            multiplier = int(self.objectRenderSize_doubleSpinBox.value())
            #try:
            cmds.setAttr("defaultResolution.width", gRoomSize[0] * multiplier)
            cmds.setAttr("defaultResolution.height", gRoomSize[1] * multiplier)
            cmds.setAttr("defaultResolution.deviceAspectRatio", (gRoomSize[0] / float(gRoomSize[1])))
            #except:
            #    print "Could not set defaultResolution properties"
            
            cmds.setAttr(renderCamera + "Shape.preScale", 1)
            
            if not (cameraHfo == ""):
                cmds.setAttr(renderCamera + "Shape.horizontalFilmOffset", cameraHfo)
            else:
                cmds.setAttr(renderCamera + "Shape.horizontalFilmOffset", filmOffset[0])
            if not (cameraVfo == ""):
                cmds.setAttr(renderCamera + "Shape.horizontalFilmOffset", cameraVfo)
            else:
                cmds.setAttr(renderCamera + "Shape.horizontalFilmOffset", filmOffset[1])          

            return filmOffset
               
class RenderTool(base_class, form_class, CameraOperations):
    def __init__(self):
        super(base_class, self).__init__()
        self.setupUi(self)
        self.setObjectName('renderTool')
        self.setDockNestingEnabled(True)
        self.connect_interface()
        self.refreshParallaxList()
        ''' setting multiple selection ON for listwidget '''
        #self.parallaxImages_listWidget.setSelectionMode(QtGui.QAbstractItemView.ExtendedSelection)
        #self.objects_listWidget.setSelectionMode(QtGui.QAbstractItemView.ExtendedSelection)
        
        cam = CameraOperations.createRenderCamera(self)
        self.setUI()
        #self.fileInfo = readFileInfo()     

    
    def connect_interface(self):
        print("Render Tool")
        ''' ---- Reload UI ---- '''  
        QtCore.QObject.connect(self.reloadUI_btn, QtCore.SIGNAL("clicked()"), main)        
        
        ''' ---- Interface : ImagePlane ---- '''
        QtCore.QObject.connect(self.createScene_btn, QtCore.SIGNAL("clicked()"), self.createScene)
        QtCore.QObject.connect(self.importImageplane_btn, QtCore.SIGNAL("clicked()"), self.importImagePlane)
        QtCore.QObject.connect(self.removeImageplane_btn, QtCore.SIGNAL("clicked()"), self.removeImagePlane)
        
        ''' ---- Room/Camera Layout ---- '''
        
        
        #QtCore.QObject.connect(self.seekSlider, QtCore.SIGNAL('valueChanged(QString)'), seekSliderV)
        QtCore.QObject.connect(self.overscan_doubleSpinBox, QtCore.SIGNAL('valueChanged(double)'), self.cameraOverscan)
        QtCore.QObject.connect(self.horizontalFO_doubleSpinBox, QtCore.SIGNAL('valueChanged(double)'), self.cameraHorizontalFO)
        QtCore.QObject.connect(self.verticalFO_doubleSpinBox, QtCore.SIGNAL('valueChanged(double)'), self.cameraVerticalFO)
        
        
        QtCore.QObject.connect(self.overscan_horizontalSlider, QtCore.SIGNAL("sliderMoved(int)"), self.cameraOverscan)
        QtCore.QObject.connect(self.horizontalFO_horizontalSlider, QtCore.SIGNAL('sliderMoved(int)'), self.cameraHorizontalFO)
        QtCore.QObject.connect(self.verticalFO_verticalSlider, QtCore.SIGNAL('sliderMoved(int)'), self.cameraVerticalFO)       
        
        ''' ---- Parallax Layers ---- ''' 
        QtCore.QObject.connect(self.importParallaxImages_btn, QtCore.SIGNAL("clicked()"), self.importLayers)
        QtCore.QObject.connect(self.refreshParallaxImages_btn, QtCore.SIGNAL("clicked()"), self.refreshParallaxList)
        QtCore.QObject.connect(self.allPreviewOn_btn, QtCore.SIGNAL("clicked()"), lambda:self.togglePreviewLayers(0))     
        QtCore.QObject.connect(self.allPreviewOff_btn, QtCore.SIGNAL("clicked()"), lambda:self.togglePreviewLayers(1))     
        QtCore.QObject.connect(self.previewParallax_checkBox, QtCore.SIGNAL("clicked()"), self.toggleParallaxPreview)  

        QtCore.QObject.connect(self.parallaxImages_listWidget, QtCore.SIGNAL("itemSelectionChanged()"), self.selectParallaxLayer) 
        QtCore.QObject.connect(self.reference_btn, QtCore.SIGNAL("clicked()"), lambda:self.referenceParallaxLayer("reference"))
        QtCore.QObject.connect(self.dereference_btn, QtCore.SIGNAL("clicked()"), lambda:self.referenceParallaxLayer("dereference"))
        
        QtCore.QObject.connect(self.renderSelectedLayer_btn, QtCore.SIGNAL("clicked()"), self.renderSelectedParallaxLayer)  
        QtCore.QObject.connect(self.renderAllLayers_btn, QtCore.SIGNAL("clicked()"), self.renderAllParallaxLayers)  
        QtCore.QObject.connect(self.saveRenderImage_btn, QtCore.SIGNAL("clicked()"), self.saveRenderImage)    
        QtCore.QObject.connect(self.removeXMLInfo_btn, QtCore.SIGNAL("clicked()"), self.removeXMLInfo)    
        
        
        ''' ---- Object functions ----'''
        QtCore.QObject.connect(self.objects_listWidget, QtCore.SIGNAL("itemSelectionChanged()"), self.selectObjects) 
        QtCore.QObject.connect(self.refreshObjectList_btn, QtCore.SIGNAL("clicked()"), self.refreshObjectList) 
        QtCore.QObject.connect(self.renderSelectedObject_btn, QtCore.SIGNAL("clicked()"), lambda:self.renderObjects())
        QtCore.QObject.connect(self.setAsGround_btn, QtCore.SIGNAL("clicked()"), lambda:self.setAsGround())
        
        #QtCore.QObject.connect(self.renderSelectedObjectComplete_btn, QtCore.SIGNAL("clicked()"), lambda:self.renderObjects("complete"))
        QtCore.QObject.connect(self.removeObject_btn, QtCore.SIGNAL("clicked()"), self.removeObjects)
        
        ''' ---- Height Map functions ----'''
        QtCore.QObject.connect(self.addSelectedHeightMesh_btn, QtCore.SIGNAL("clicked()"), self.addHeightMapObject)
        QtCore.QObject.connect(self.removeSelectedHeightMesh_btn, QtCore.SIGNAL("clicked()"), self.removeHeightMapOject)
        QtCore.QObject.connect(self.updateHeightMesh_btn, QtCore.SIGNAL("clicked()"), self.updateHeightMapMesh)
        QtCore.QObject.connect(self.updateHeightData_btn, QtCore.SIGNAL("clicked()"), self.updateHeightMapXml)
        QtCore.QObject.connect(self.horizontalSlider_qslider, QtCore.SIGNAL("valueChanged(int)"), lambda:self.heightMeshDensity_lineEdit.setText(str(self.horizontalSlider_qslider.value())))
        
        ''' --- Painting Height Map ----'''
        # Walkable - Green
        QtCore.QObject.connect(self.tile_walkable_btn, QtCore.SIGNAL("clicked()"), lambda:self.paintHeightMapMesh(colorRgbaValue=(0.0, 1.0, 0.0, 1.0)))
        # Blocking - Red
        QtCore.QObject.connect(self.tile_blocking_btn, QtCore.SIGNAL("clicked()"), lambda:self.paintHeightMapMesh(colorRgbaValue=(1.0, 0.0, 0.0, 1.0)))
        # Water - Blue
        QtCore.QObject.connect(self.tile_water_btn, QtCore.SIGNAL("clicked()"), lambda:self.paintHeightMapMesh(colorRgbaValue=(0.0, 0.0, 1.0, 1.0)))
        # Swimming - Light Blue
        QtCore.QObject.connect(self.tile_swimming_btn, QtCore.SIGNAL("clicked()"), lambda:self.paintHeightMapMesh(colorRgbaValue=(0.0, 0.80, 1.0, 1.0)))
        # Fishing - Aqua Blue
        QtCore.QObject.connect(self.tile_fishing_btn, QtCore.SIGNAL("clicked()"), lambda:self.paintHeightMapMesh(colorRgbaValue=(0.0, 0.70, 0.50, 1.0)))       
        # Snow - White
        QtCore.QObject.connect(self.tile_snow_btn, QtCore.SIGNAL("clicked()"), lambda:self.paintHeightMapMesh(colorRgbaValue=(1.0, 1.0, 1.0, 1.0)))
        # Dance - Pink
        QtCore.QObject.connect(self.tile_dance_btn, QtCore.SIGNAL("clicked()"), lambda:self.paintHeightMapMesh(colorRgbaValue=(0.5, 0.0, 0.5, 1.0)))
        # Ice Skating - Darker White
        QtCore.QObject.connect(self.tile_iceSkating_btn, QtCore.SIGNAL("clicked()"), lambda:self.paintHeightMapMesh(colorRgbaValue=(0.5, 0.5, 0.5, 1.0))) 
        # Skate Boarding - Darker White
        QtCore.QObject.connect(self.tile_skateBoarding_btn, QtCore.SIGNAL("clicked()"), lambda:self.paintHeightMapMesh(colorRgbaValue=(0.9, 0.4, 0.0, 1.0)))            
        # Grinding - Darker White
        QtCore.QObject.connect(self.tile_grinding_btn, QtCore.SIGNAL("clicked()"), lambda:self.paintHeightMapMesh(colorRgbaValue=(0.2, 0.2, 0.4, 1.0)))              
        # Mid Ramp - Light Black
        QtCore.QObject.connect(self.tile_midRamp_btn, QtCore.SIGNAL("clicked()"), lambda:self.paintHeightMapMesh(colorRgbaValue=(0.2, 0.2, 0.2, 1.0)))    
        # Ramp - Light Black
        QtCore.QObject.connect(self.tile_ramp_btn, QtCore.SIGNAL("clicked()"), lambda:self.paintHeightMapMesh(colorRgbaValue=(0.2, 0.0, 0.2, 1.0)))                             
        
        self.heightMeshDensity_lineEdit.setText(str(self.horizontalSlider_qslider.value()))
        
        
        ''' ---- Export to Metaplace ---- '''
        
        QtCore.QObject.connect(self.sendToRenderFarm_btn, QtCore.SIGNAL("clicked()"), self.sendScene)
        QtCore.QObject.connect(self.exportToMetaplace_btn, QtCore.SIGNAL("clicked()"), self.exportToMetaplace)
        
        ''' ---- Render Folder ---- '''
        QtCore.QObject.connect(self.assetFolderBrowser_btn, QtCore.SIGNAL("clicked()"), self.assetFolderBrowser)
        
        QtCore.QObject.connect(self.mapDrive_btn, QtCore.SIGNAL("clicked()"), mapDrive)
        

        '''
        ---------------------------------------------------------------------------------------------
         RENDER TOOL . Py FUNCTIONS
        ---------------------------------------------------------------------------------------------         
        '''     
    '''   
    def seekSliderV(self):
        print(str(self.seekSlider.value()))
    '''
    
    def assetFolderBrowser(self):
        fd = QtGui.QFileDialog(self)
        renderFolder = fileInfo['directoryPath'].replace("maya/scenes", "renders")
        try:
            fd.setDirectory(renderFolder)
        except:
            pass 
        directoryPath = fd.getExistingDirectory().replace("\\", "/")
        self.assetFolderPath_lineEdit.setText(directoryPath)    
    
    def resetOverscanHVOffset(self):
        if self.resetOverscanHVOffset_checkBox.isChecked():
            self.overscan_horizontalSlider.setValue(1.0)
            self.overscan_doubleSpinBox.setValue(1.0)
            self.horizontalFO_horizontalSlider.setValue(0)
            self.horizontalFO_doubleSpinBox.setValue(0)
            self.verticalFO_verticalSlider.setValue(0)
            self.verticalFO_doubleSpinBox.setValue(0)
        else:
            pass
        
    def renderToolInit(self, imagePath="", ws=(0, 0, 0), reg=(0, 0), size=(0, 0)):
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

    def getAlphaBoundingBox(self, im):
        imBands = im.split()
        if len(imBands) == 4:
            return imBands[3].getbbox()
        return (0, 0, im.size[0], im.size[1])
        
    def compositeOverGreen(self, im):
        green = ImageChops.constant(im, 128)
        black = ImageChops.constant(im, 0)
        green = Image.merge("RGB", (black, green, black))
        imBands = im.split()
        if(len(imBands) == 4):
            im = Image.composite(im, green, imBands[3])
        return im
    
    def getImageThumbnail(self, inImage=None, maxSize=(400, 300)):
        if inImage:
            oldSize = inImage.size
            ratio = min(maxSize[0] / float(oldSize[0]), maxSize[1] / float(oldSize[1]))
            newSize = ((inImage.size[0] * ratio), (inImage.size[1] * ratio))
            outImage = inImage.resize(newSize, int(1))
            return outImage
        return None
    
    def generateThumbnail(self, inPath=None, maxSize=(400, 300)):
        if inPath:
            im = Image.open(inPath)
            tn = getImageThumbnail(im, maxSize)
            tn.save(inPath[:-4] + '_tn' + inPath[-4:])
            return inPath[:-4] + '_tn' + inPath[-4:]
        return inPath
        
    def indent(self, elem, level=0):
        i = "\n" + level * "  "
        if len(elem):
            if not elem.text or not elem.text.strip():
                elem.text = i + "  "
            for e in elem:
                self.indent(e, level + 1)
                if not e.tail or not e.tail.strip():
                    e.tail = i + "  "
            if not e.tail or not e.tail.strip():
                e.tail = i
        else:
            if level and (not elem.tail or not elem.tail.strip()):
                elem.tail = i
        
    def createObjectXML(self, objects, objectInfo, frames=(1, 1)):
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
        self.makeTagWithText(object, 'path', objectInfo.getPath())
        self.makeTagWithText(object, 'x', objectInfo.getPos()[0])
        self.makeTagWithText(object, 'y', objectInfo.getPos()[1])
        self.makeTagWithText(object, 'z', objectInfo.getPos()[2])
        self.makeTagWithText(object, 'startFrame', frames[0])
        self.makeTagWithText(object, 'endFrame', frames[1])
    
        regElem = SubElement(object, 'registration')
        self.makeTagWithText(regElem, 'x', objectInfo.getRegistration()[0])
        self.makeTagWithText(regElem, 'y', objectInfo.getRegistration()[1])
        self.makeTagWithText(regElem, 'width', objectInfo.getSize()[0])
        self.makeTagWithText(regElem, 'height', objectInfo.getSize()[1])
        return object
        
    def createImageXML(self, images, imageInfo):
        self.makeTagWithText(images, 'path', imageInfo.getPath())
        path = SubElement(image, 'path')
        self.makeTagWithText(image, 'x', imageInfo.getOffset()[0])
        self.makeTagWithText(image, 'y', imageInfo.getOffset()[1])
        return image
        
    def createHeightmapXML(self, room, imageInfo):
        heightmapElem = room.find(".//heightmap")
        if heightmapElem == None:
            heightmapElem = SubElement(room, "heightmap")
        else:
            heightmapElem.clear()
        self.makeTagWithText(heightmapElem, 'width', imageInfo.getSize()[0])
        self.makeTagWithText(heightmapElem, 'height', imageInfo.getSize()[1])
        self.makeTagWithText(heightmapElem, 'path', imageInfo.getPath())
        offsetElem = SubElement(heightmapElem, 'offset')
        self.makeTagWithText(offsetElem, 'x', imageInfo.getOffset()[0])
        self.makeTagWithText(offsetElem, 'y', imageInfo.getOffset()[1])
        return heightmapElem
        
    def addParallaxLayer(self, parallax, index=0, speed=(0, 0), images=[]):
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
            self.makeTagWithText(layer, 'index', index)
            self.makeTagWithText(layer, 'speedH', speed[0])
            self.makeTagWithText(layer, 'speedV', speed[1])
            imagesElem = SubElement(layer, "images")
            for image in images:
                imageElem = createImageXML(imagesElem, image)
        else:
            print('no images')
        #dump(parallax)
        return parallax
        
    def createWorldXML(self, fileName=""):
        if fileName == "" or not os.path.exists(fileName):
            world = Element("world")
            land = SubElement(world, "land")
            neighborhood = SubElement(land, "neighborhood")
            room = SubElement(neighborhood, "room")
        else:
            world = parse(fileName).getroot()
        return world
    
    def getWorldXML(self, fileName=""):
        if fileName == "" or not os.path.exists(fileName):
            return None
        else:
            world = parse(fileName).getroot()
        return world
    
    def processParallaxImage(self, inPath, assetImage=None):
        print("Processing Parallax image:\t" + inPath)
        world = self.createWorldXML(inPath[:-7] + ".xml")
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
        self.makeTagWithText(parallaxElem, 'layer_unprocessed', inPath)
        self.indent(world)
        worldFile = ElementTree(world)
        #dump(world)
        worldFile.write(inPath[:-7] + ".xml")
        
    def trimObjectImage(self, inPath, cropExtents, offset, ajpg, trimSize=""):
        imFile = Image.open(inPath)
        
        size = imFile.size
        cropExtents = (max(0, cropExtents[0]), max(0, cropExtents[1]), min(cropExtents[2], size[0] - 1), min(cropExtents[3], size[1] - 1))
        imFile = imFile.crop(cropExtents)
        offset = (offset[0] - cropExtents[0], offset[1] - cropExtents[1])
         
        if trimSize == "":
            trimSize = self.getAlphaBoundingBox(imFile)
        
        if trimSize == None:
            return None, None, None
        else:
            AlienbrainMaya.checkOutFile(inPath, 'Automatic check-out from Render Tools', 1)
            imFile = imFile.crop(trimSize)
            imFile.save(inPath)
            '''''''''''
            if self.checkInRenderedObject_checkBox.isChecked():
                AlienbrainMaya.checkInFile(inPath, 'Automatic check-in from Render Tools', 3)
            '''''''''
            offset = (offset[0] - trimSize[0], offset[1] - trimSize[1])
            if ajpg:
                ajName = inPath[:-4] + ".ajpg"
                AlienbrainMaya.checkOutFile(ajName, 'Automatic check-out from Render Tools', 1)
                os.system('c:\windows\system32\java Z:/Art_Tools/AJPG_Packer/ajpg-packer-exe.jar ' + inPath)
                AlienbrainMaya.checkInFile(ajName, 'Automatic check-in from Render Tools', 3)
                inPath = ajName
        size = imFile.size
        return offset, size, trimSize
        
    def processObjectImage(self, inPath, cropExtents=(0, 0, 2047, 1535), jpgQuality=75, position=(0, 0, 0), offset=(0, 0), frames=(1, 1), trimSize="", ajpg=0, xmlEdit=True):
        print(cropExtents[0], cropExtents[1], cropExtents[2], cropExtents[3], jpgQuality, position[0], position[1], position[2], offset[0], offset[1], frames[0], frames[1])
        
        xmlFile = os.path.split(inPath)[0] + '/' + os.path.split(inPath)[1][:11] + ".xml"
        world = self.createWorldXML(xmlFile)
        if frames[0] == frames[1]:
            offset, size, trimSize = self.trimObjectImage(inPath, cropExtents, offset, ajpg, trimSize)
        else:
            for i in range(frames[0], frames[1] + 1):
                imFile = (inPath.split('.')[0] + '_%03d.' + inPath.split('.')[1]) % i
                offset, size, trimSize = self.trimObjectImage(imFile, cropExtents, offset, ajpg, trimSize)
        if offset == None:
            print('Empty object image.')
            return
        objects = world.find(".//objects")
        if objects == None:
            room = world.find(".//room")
            objects = SubElement(room, "objects")
        if(xmlEdit):
            newObject = WorldObject(inPath, position, offset, size)
            self.createObjectXML(objects, newObject, frames)
            self.indent(world)        
            worldFile = ElementTree(world)        
            AlienbrainMaya.checkOutFile(xmlFile, "Automatic check-out from Render Tools")
            worldFile.write(xmlFile)
        return trimSize
    
    def processCameraData(self, inPath, size=(1024, 768), position=(0, -35, 8), rotation=(0, 350, 0), focalLength=26.108, aperture=(1, 0.75)):
        xmlFile = os.path.split(inPath)[0] + '/' + os.path.split(inPath)[1][:11] + ".xml"
        # xmlFile = inPath + ".xml"
        world = self.createWorldXML(xmlFile)
        landElem = world.find(".//land")
        self.setFoundTagText(landElem, 'name', os.path.split(inPath)[1][0:3])
        neighborhoodElem = world.find(".//neighborhood")
        self.setFoundTagText(neighborhoodElem, 'name', os.path.split(inPath)[1][0:7])
    
        roomElem = world.find(".//room")
        removeElements = []
        for element in roomElem:
            #print("Element: " + element.tag)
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
        '''
        if cmds.objExists("parallax_background1_preview"):
            shaderGroups = cmds.listSets(object="parallax_background1_preview", type=1, ets=1)
            materials = cmds.listConnections((shaderGroups[0] + ".surfaceShader"), destination=False, source=True)
            fileNode = cmds.listConnections((materials[0] + ".color"), destination=False, source=True)
            size = []
            if os.path.exists(cmds.getAttr(fileNode[0] + ".fileTextureName")):
                size = cmds.getAttr(fileNode[0] + ".outSize")
                gRoomSize = [int(size[0][0]), int(size[0][1])] 
            size = [int(size[0][0]), int(size[0][1])]
                
        '''                 
        cameraElem = SubElement(roomElem, "camera")
         
        self.makeTagWithText(roomElem, 'width', str(size[0] / 1024.0))
        self.makeTagWithText(roomElem, 'height', str(size[1] / 768.0))
        self.makeTagWithText(roomElem, 'pixelWidth', size[0])
        self.makeTagWithText(roomElem, 'pixelHeight', size[1])
        self.makeTagWithText(roomElem, 'name', os.path.split(inPath)[1][0:11])
        
        self.makeTagWithText(cameraElem, 'x', position[0])
        self.makeTagWithText(cameraElem, 'y', position[1])
        self.makeTagWithText(cameraElem, 'z', position[2])
        #self.makeTagWithText(cameraElem, 'h', 360 - int(rotation[0])) - this got fixed after Metaplace server build 2373
        self.makeTagWithText(cameraElem, 'h', int(rotation[0]))
        self.makeTagWithText(cameraElem, 'p', rotation[1])
        self.makeTagWithText(cameraElem, 'r', rotation[2])
        self.makeTagWithText(cameraElem, 'focalLength', focalLength)
    
        apertureElem = SubElement(cameraElem, "aperture")
        self.makeTagWithText(apertureElem, 'h', aperture[0])
        self.makeTagWithText(apertureElem, 'v', aperture[1])
        
        self.makeTagWithText(cameraElem, 'type', 1)
        self.makeTagWithText(cameraElem, 'left', -1)
        self.makeTagWithText(cameraElem, 'right', 1)
        self.makeTagWithText(cameraElem, 'top', 1)
        self.makeTagWithText(cameraElem, 'bottom', -1)
        self.makeTagWithText(cameraElem, 'near', 0.1)
        self.makeTagWithText(cameraElem, 'far', 1000)
    
        self.indent(world)
        worldFile = ElementTree(world)

        worldFile.write(xmlFile)
        
    def makeTagWithText(self, parent, tagName, text):
        subElem = SubElement(parent, tagName)
        subElem.text = str(text)
        
    def setFoundTagText(self, parent, tagName, text):
        found = False
        for elem in parent:
            if elem.tag == tagName:
                elem.text = text
                found = True
        if not found:
            elem = SubElement(parent, tagName)
            elem.text = text
    
    def processHeightmap(self, inPath, offset=(0, 0), size=(46, 46)):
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
        world = self.createWorldXML(xmlFile)
        room = world.find(".//room")
        heightmap = image2D(inPath, offset, size)
        heightmapElem = createHeightmapXML(room, heightmap)
        self.indent(world)
        #dump(world)
        worldFile = ElementTree(world)
        worldFile.write(xmlFile)
        
    def parseObjectXML(self, object):
        wo = WorldObject()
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
        
    def getExistingObjectNames(self, xmlPath):
        world = self.createWorldXML(xmlPath)
        objects = world.find(".//objects")
        objectList = []
        if objects:
            for sObject in objects:
                objectList.append(self.parseObjectXML(sObject))
        objectPaths = []
        if objectList:
            for sObject in objectList:
                objectPaths.append(sObject.getPath())
        objectNames = []
        if objectPaths:
            for path in objectPaths:
                objectNames.append(path.split('_')[-1].split('.')[0])
        return objectNames
        
    def removeObjectsFromXML(self, xmlPath, objectNames=[]):
        world = self.getWorldXML(xmlPath)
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
        self.refreshObjectList()
    
    def getExistingParallaxLayers(self, xmlPath):
        world = self.createWorldXML(xmlPath)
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
        
    def removeParallaxFromXML(self, xmlPath, parallaxNames=[]):
        world = self.getWorldXML(xmlPath)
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
                print(pLayers)
                world.find(".//room").remove(pLayers)
        worldFile = ElementTree(world)
        worldFile.write(xmlPath)
        

    def inputXML(self, xmlPath):
        world = self.createWorldXML(xmlPath)
        
    '''-------------------------------------------------------------------------------'''    
   


    def clamp(self, min, max, value):
        ''' Clamp function : as clamp function does not exist in Python Math library'''
        if value > max:
            return max
        elif value < min:
            return min
        else:
            return value


    def cameraOverscan(self):
        if(cmds.objExists(renderCamera)):
            sender = QtCore.QObject.sender(self)
            if sender == self.overscan_horizontalSlider:
                QtCore.QObject.disconnect(self.overscan_doubleSpinBox, QtCore.SIGNAL("valueChanged(double)"), self.cameraOverscan)
                self.overscan_doubleSpinBox.setValue(self.clamp(0.01, 2.00, self.overscan_horizontalSlider.value() * 0.01))
                cmds.setAttr((renderCamera + "Shape.overscan"), (self.clamp(0.01, 2.00, self.overscan_horizontalSlider.value() * 0.01)))
                QtCore.QObject.connect(self.overscan_doubleSpinBox, QtCore.SIGNAL("valueChanged(double)"), self.cameraOverscan)
                
            if sender == self.overscan_doubleSpinBox:
                QtCore.QObject.disconnect(self.overscan_horizontalSlider, QtCore.SIGNAL("sliderMoved(int)"), self.cameraOverscan)
                self.overscan_horizontalSlider.setValue(self.clamp(0.01, 200.00, self.overscan_doubleSpinBox.value() * 100))
                cmds.setAttr((renderCamera + "Shape.overscan"), (self.clamp(0.01, 200.00, self.overscan_doubleSpinBox.value())))
                QtCore.QObject.connect(self.overscan_horizontalSlider, QtCore.SIGNAL("sliderMoved(int)"), self.cameraOverscan)

    def cameraHorizontalFO(self):
        if(cmds.objExists(renderCamera)):
            sender = QtCore.QObject.sender(self)
            if sender == self.horizontalFO_horizontalSlider:
                QtCore.QObject.disconnect(self.horizontalFO_doubleSpinBox, QtCore.SIGNAL("valueChanged(double)"), self.cameraHorizontalFO)
                self.horizontalFO_doubleSpinBox.setValue(self.horizontalFO_horizontalSlider.value() * 0.01)
                cmds.setAttr((renderCamera + "Shape.horizontalFilmOffset"), self.horizontalFO_horizontalSlider.value() * 0.01)
                QtCore.QObject.connect(self.horizontalFO_doubleSpinBox, QtCore.SIGNAL("valueChanged(double)"), self.cameraHorizontalFO)
                
            if sender == self.horizontalFO_doubleSpinBox:
                QtCore.QObject.disconnect(self.horizontalFO_horizontalSlider, QtCore.SIGNAL("sliderMoved(int)"), self.cameraHorizontalFO)
                QtCore.QObject.disconnect(self.horizontalFO_horizontalSlider, QtCore.SIGNAL("valueChanged(int)"), self.cameraHorizontalFO)
                self.horizontalFO_horizontalSlider.setValue(self.horizontalFO_doubleSpinBox.value() * 100)
                cmds.setAttr((renderCamera + "Shape.horizontalFilmOffset"), float(self.horizontalFO_doubleSpinBox.value()))
                QtCore.QObject.connect(self.horizontalFO_horizontalSlider, QtCore.SIGNAL("sliderMoved(int)"), self.cameraHorizontalFO)
                QtCore.QObject.connect(self.horizontalFO_horizontalSlider, QtCore.SIGNAL("valueChanged(int)"), self.cameraHorizontalFO)

    def cameraVerticalFO(self):
        if(cmds.objExists(renderCamera)):
            sender = QtCore.QObject.sender(self)
            if sender == self.verticalFO_verticalSlider:
                QtCore.QObject.disconnect(self.verticalFO_doubleSpinBox, QtCore.SIGNAL("valueChanged(double)"), self.cameraVerticalFO)
                self.verticalFO_doubleSpinBox.setValue(self.verticalFO_verticalSlider.value() * 0.01)
                cmds.setAttr((renderCamera + "Shape.verticalFilmOffset"), self.verticalFO_verticalSlider.value() * 0.01)
                QtCore.QObject.connect(self.verticalFO_doubleSpinBox, QtCore.SIGNAL("valueChanged(double)"), self.cameraVerticalFO)
                
            if sender == self.verticalFO_doubleSpinBox:
                QtCore.QObject.disconnect(self.verticalFO_verticalSlider, QtCore.SIGNAL("sliderMoved(int)"), self.cameraVerticalFO)
                self.verticalFO_verticalSlider.setValue(self.verticalFO_doubleSpinBox.value() * 100)
                cmds.setAttr((renderCamera + "Shape.verticalFilmOffset"), float(self.verticalFO_doubleSpinBox.value()))
                QtCore.QObject.connect(self.verticalFO_verticalSlider, QtCore.SIGNAL("sliderMoved(int)"), self.cameraVerticalFO)
                
                   

    def keyPressEvent(self, event):
        k = event.key()
        if k == QtCore.Qt.Key_Return or k == QtCore.Qt.Key_Enter:
            #self.validateInput()
            event.accept()
        elif k == 16777235:
            print("up")
        elif k == 16777237:
            print("down")
            #print self.getFocusWidget()
            #val = str(self.overscan_doubleSpinBox.text())
            
            #self.overscan_doubleSpinBox.value(int(val) + int(1))
        else:
            print(event.key())
            #QtGui.QLineEdit.keyPressEvent(self, event)  
            
    def eventFilter(self, obj, event):
        print(PyQt4.QtCore.QEvent.Type)
        if event.type() == QtCore.QEvent.ToolTip:
            print(object)
            QtGui.QToolTip.hideText() #Hide the old tooltip, so that it can move
            QtGui.QToolTip.showText(event.globalPos(), '%04f, %04f' % (event.globalX(), event.globalY()), obj)
            return False
        return True   

    def createScene(self):
        
            import re
            conceptDirectoryBrowser = QtGui.QFileDialog(self)
            try:
                conceptDirectoryBrowser.setDirectory("Z:/ThemePark/conceptFinal/environment")
            except:
                pass 
            ConceptDirectoryPath = str(conceptDirectoryBrowser.getExistingDirectory()).replace("/", "\\")
            #ConceptDirectoryPath = "Z:\\ThemePark\\conceptFinal\\environment\\north\\hub\\nor_hub_mai"
            ConceptDirectoryPath = ConceptDirectoryPath.replace("\\", "/")
            
            
            
            sceneDirectoryPath = ConceptDirectoryPath.replace("conceptFinal", "maya/scenes")
            renderDirectoryPath = ConceptDirectoryPath.replace("conceptFinal", "renders")
            #re.compile(r'/_b')
            
            if not os.path.exists(sceneDirectoryPath):
                os.mkdir(sceneDirectoryPath)
            if not os.path.exists(renderDirectoryPath):
                os.mkdir(renderDirectoryPath)

            
        
            # 1. read render camera rotations & scale and store them
            # 2. set Render Camera to translation 0,0,0 and Rotation 0,0,0
            renderCamera = "renderCamera"
            cameraTranslate = cmds.getAttr(renderCamera + ".translate")[0]
            cameraRotate = cmds.getAttr(renderCamera + ".rotate")[0]
            
            cmds.setAttr(renderCamera + ".translate", 0, 0, 0)
            cmds.setAttr(renderCamera + ".rotate", 0, 0, 0)

            
            #print(ConceptDirectoryPath) 
            files = os.listdir(ConceptDirectoryPath) 
            print ConceptDirectoryPath
            print files
            conceptArt = []
            matchObj = ""
            background = []
            foreground = []
            for file in files :
                if conceptArtFileFormat in file : 
                    conceptArt.append(file)
                    if re.compile(r'_b').findall(file):
                        background.append(file)
                    elif re.compile(r'_f').findall(file):
                        foreground.append(file)
                          
            #print background
            #print foreground
            zAxis = 0
            imageCounter = 1
            previewPlanes = []
            for imageFile in background:
                img = Image.open(ConceptDirectoryPath + "/" + imageFile)
                # get the image's width and height in pixels                
                width, height = img.size
                width = width / 100
                height = height / 100
                #planeName = imageFile.replace(conceptArtFileFormat, "") + "_preview"
                planeName = "parallax_background" + str(imageCounter) + "_preview"
                previewPlanes.append(planeName)
                plane = cmds.polyPlane(w=width, h=height, name=planeName, sw=1, sh=1)
                cmds.move(0, 0, -25, plane[0])
                cmds.makeIdentity(planeName, apply=True, t=1)
                cmds.rotate(90, 0, 0)    
                zAxis = zAxis - 10 
                
                try:   
                    self.createShader(name=("parallax_background" + str(imageCounter) + "_material"), color=(ConceptDirectoryPath + "/" + imageFile), attachToObject=plane[0], shaderType="lambert")          
                except:
                    print(sys.exc_info())
                
                
                # Connect scaleZ and scaleX of the plane with translateZ
                '''
                try:
                    cmds.expression(name=planeName + "_expression", object=planeName, s=planeName + ".scaleZ = abs(" + planeName + ".translateZ);\n" + planeName + ".scaleX = abs(" + planeName + ".translateZ); ", ae=1, uc="all")
                except:
                    pass
                ''' 
                
                if not cmds.objExists("parallax_background" + str(imageCounter)):
                    cmds.group(name="parallax_background" + str(imageCounter), empty=True)[0]
                    
                cmds.move(0, 0, zAxis, plane[0])     
                imageCounter = imageCounter + 1
            self.importImagePlane(ConceptDirectoryPath + "/" + background[0])

            zAxis = 5
            imageCounter = 1
                        
            for imageFile in foreground:
                img = Image.open(ConceptDirectoryPath + "/" + imageFile)
                # get the image's width and height in pixels                
                width, height = img.size
                width = width / 100
                height = height / 100
                #planeName = imageFile.replace(conceptArtFileFormat, "") + "_preview"
                planeName = "parallax_foreground" + str(imageCounter) + "_preview"
                previewPlanes.append(planeName)
                plane = cmds.polyPlane(w=width, h=height, name=planeName, sw=1, sh=1) 
                cmds.move(0, 0, zAxis, plane[0])
                #cmds.move(0, 0, -25, plane[0])
                cmds.makeIdentity(planeName, apply=True, t=1)  
                cmds.rotate(90, 0, 0)    
                zAxis = zAxis + 5
                try:   
                    self.createShader(name=("parallax_foreground" + str(imageCounter) + "_material"), color=(ConceptDirectoryPath + "/" + imageFile), attachToObject=plane[0], shaderType="lambert")          
                except:
                    print(sys.exc_info())
                
                # Connect scaleZ and scaleX of the plane with translateZ
                '''
                try:
                    cmds.expression(name=planeName + "_expression", object=planeName, s=planeName + ".scaleZ = abs(" + planeName + ".translateZ);\n" + planeName + ".scaleX = abs(" + planeName + ".translateZ); ", ae=1, uc="all")
                except:
                    pass 
                '''
                
                if not cmds.objExists("parallax_foreground" + str(imageCounter)):
                    cmds.group(name="parallax_foreground" + str(imageCounter), empty=True)[0]
                
                
                imageCounter = imageCounter + 1 

                          
            cmds.parent(previewPlanes, renderCamera)
            
            
            # 3. set rotations and translation of Render-Camera back to original     
            cmds.setAttr("renderCamera" + ".translate", cameraTranslate[0], cameraTranslate[1], cameraTranslate[2])
            cmds.setAttr("renderCamera" + ".rotate", cameraRotate[0], cameraRotate[1], cameraRotate[2])
                
    def importImagePlane(self, imageFile=""):
        # ---- Select Render Camera in the scene and look throught it
        try:
            cmds.select(renderCamera, r=True)
            cmds.lookThru(renderCamera)
        except:
            #reportError.reportError("There is no Render Camera in the scene. Relaunch the RenderTool to create one." , inspect.stack())
            cam = self.createRenderCamera()
            cmds.select(renderCamera, r=True)
            cmds.lookThru(renderCamera)
            #error("There is no Render Camera in the scene. Relaunch the RenderTool to create one.")


        # ---- Setting up the image plane and attaching it to the render camera
        imagePlaneName = cmds.createNode("imagePlane", n="renderImagePlane")
        if imageFile == "":
            fd = QtGui.QFileDialog(self)
            try:
                fd.setDirectory("Z:/ThemePark")
            except:
                pass 
            imageFile = fd.getOpenFileName().replace("/", "\\")
            print(imageFile) 
        
        cmds.setAttr((imagePlaneName + ".imageName"), imageFile, type="string")  
        cmds.connectAttr("renderImagePlane.imageName", "renderCameraShape.imagePlane[0]", f=True)   
        
        # ---- setting Camera Vertical Film aperture based on the width and height of the image in imageplane
         
        cmds.expression(s="renderCameraShape.verticalFilmAperture = renderImagePlane.coverageY/renderImagePlane.coverageX ;", o=True, n="updateVertical_Aperture", ae=True, uc="all")
        
        # ---- setting ImagePlane sizeX and sizeY is important otherwise incorrect values will be set if imagePlane is recreated
        
        cmds.setAttr("renderImagePlane.sizeX", 1)
        cmds.setAttr("renderImagePlane.sizeY", 0.75)
        self.removeImageplane_btn.setEnabled(True)
        self.importImageplane_btn.setEnabled(False)
            
    def removeImagePlane(self):
            cmds.delete("renderImagePlane")
            cmds.delete("updateVertical_Aperture")
            self.removeImageplane_btn.setEnabled(False)
            self.importImageplane_btn.setEnabled(True)
            
    def lockTranforms(self, node, value):
        cmds.setAttr((node + ".tx"), lock=value)
        cmds.setAttr((node + ".ty"), lock=value)
        cmds.setAttr((node + ".tz"), lock=value)
        cmds.setAttr((node + ".rx"), lock=value)
        cmds.setAttr((node + ".ry"), lock=value)
        cmds.setAttr((node + ".rz"), lock=value)
        cmds.setAttr((node + ".sx"), lock=value)
        cmds.setAttr((node + ".sy"), lock=value)
        cmds.setAttr((node + ".sz"), lock=value)
    
    def setLockedAttr(self, node, value):
        if cmds.referenceQuery(node, inr=True):
            return
        cmds.setAttr(node, lock=False)
        cmds.setAttr(node, value)
        # cmds.setAttr(node, lock = True)
    
    def lockRenderGlobals(self, locked):
        cmds.setAttr('defaultResolution.width', lock=locked)
        cmds.setAttr('defaultResolution.height', lock=locked)
        cmds.setAttr('defaultResolution.deviceAspectRatio', lock=locked)
        if(cmds.objExists('miDefaultFramebuffer')):
            cmds.setAttr('miDefaultFramebuffer.width', lock=locked)
            cmds.setAttr('miDefaultFramebuffer.height', lock=locked)
    
    def getFrustumCorner(self, cam, distance):
        if not cmds.objExists(cam):
            return (0, 0)
        foc = cmds.getAttr(cam + '.focalLength')
        hfa = cmds.getAttr(cam + '.horizontalFilmAperture')
        roomSize = self.getRoomSize()
        ratio = roomSize[1] / float(roomSize[0])
        # vfa = cmds.getAttr(cam + '.verticalFilmAperture')
        vfa = hfa * ratio
        h_fov = (0.5 * hfa) / (foc * 0.03937)
        v_fov = (0.5 * vfa) / (foc * 0.03937)
        return (distance * h_fov * 0.5, distance * v_fov * 0.5)
    
    def connectAttr(self, outC, inC):
        if not cmds.isConnected(outC, inC):
            cmds.connectAttr(outC, inC, force=True)

    ''' 
    -----------------------------------------------------------------------------------------------------------
          RENDER CAMERA FUNCTIONS 
    -----------------------------------------------------------------------------------------------------------   
    '''


    def removeXMLInfo(self):
        indexes = self.parallaxImages_listWidget.selectedIndexes()
        layer = []
        for index in indexes:
            tmp_item = str(self.parallaxImages_listWidget.item(index.row()).text()).replace("(missing from scene)", "")
            item = fileInfo['fileName'] + "_" + tmp_item.split("_")[1][0] + tmp_item.split("_")[1][len(tmp_item.split("_")[1]) - 1]
            layer.append(item)
        xmlFile = str(self.assetFolderPath_lineEdit.text()).rstrip("/") + "/" + fileInfo['fileName'] + ".xml"
        comment = "Removing missing parallax layer information."
        AlienbrainMaya.checkOutFile(xmlFile, comment=comment)
        self.removeParallaxFromXML(xmlFile, layer)
        print("-------------------------------------")
        print("Checking in Xml File : ")
        AlienbrainMaya.checkInFile(xmlFile, comment=comment)
        print("-------------------------------------")
        self.refreshParallaxList()
        
        
    def createRenderCamera(self):
        selected = cmds.ls(sl=True, l=True)
        cam = 'renderCamera'
        if cmds.objExists(cam) == 1:
            cmds.select(cam, replace=True)
        else:
            cams = cmds.camera(hfa=1, vfa=0.75, fl=26.108, displayResolution=1)
            cam = cmds.rename(cams[0], cam)
        self.setLockedAttr('defaultResolution.width', 2048)
        self.setLockedAttr('defaultResolution.height', 1536)
        if cmds.objExists('miDefaultFramebuffer') == 1:
            self.setLockedAttr('miDefaultFramebuffer.width', 2048)
            self.setLockedAttr('miDefaultFramebuffer.height', 1536)
        #self.createCameraMatte(cam)
        cmds.select(selected, replace=True)
        return cam

    def lockRenderGlobals(self, lockVal):
        ''' Locks properties On and Off '''
        if(lockVal):
            pass
        else:
            cmds.setAttr("defaultResolution.width", lock=lockVal)
            cmds.setAttr("defaultResolution.height", lock=lockVal)
            cmds.setAttr("defaultResolution.deviceAspectRatio", lock=lockVal)
            if cmds.objExists("miDefaultFramebuffer"):
                cmds.setAttr("miDefaultFramebuffer.width", lock=lockVal)
                cmds.setAttr("miDefaultFramebuffer.height", lock=lockVal)
    
    ''' 
    -----------------------------------------------------------------------------------------------------------
          PARALLAX FUNCTIONS 
    -----------------------------------------------------------------------------------------------------------   
    ''' 
            
    def createParallaxTextureNetwork(self, filePath, layerName):
        # print('createParallaxTextureNetwork(' + filePath + ', ' + layerName + ')')
        abbr = layerName[12:14]
        # print filePath
        if(not os.path.exists(filePath + layerName)):
            raise ('File does not exist: ' + filePath)
    
        node = 'parallax_' + abbr + '_MAT';
        if not cmds.objExists(node):
            node = cmds.shadingNode('lambert', name=node, asShader=True)
    
        group = 'parallax_' + abbr + '_SG';
        if not cmds.objExists(group):
            group = cmds.sets(renderable=True, noSurfaceShader=True, empty=True, name=group)
    
        fileNode = 'parallax_' + abbr + '_FILE'
        if not cmds.objExists(fileNode):
            fileNode = cmds.shadingNode('file', asTexture=True, name=fileNode)
        
        place2D = 'parallax_' + abbr + '_PLACE2D';
        if not cmds.objExists(place2D):
            place2D = cmds.shadingNode('place2dTexture', asUtility=True, name=place2D)
            
        self.connectAttr((node + '.outColor'), (group + '.surfaceShader'))
        self.connectAttr((fileNode + '.outColor'), (node + '.color'))
        self.connectAttr((fileNode + '.outTransparency'), (node + '.transparency'))
    
        for c in ['coverage', 'translateFrame', 'rotateFrame', 'mirrorU', 'mirrorV', 'stagger', 'wrapU', 'wrapV', 'repeatUV',
                'rotateUV', 'noiseUV', 'vertexUvOne', 'vertexUvTwo', 'vertexUvThree', 'vertexCameraOne', 'uvFilterSize']:
            self.connectAttr((place2D + '.' + c), (fileNode + '.' + c))
    
        cmds.setAttr((place2D + '.mirrorU'), True)
        cmds.setAttr((place2D + '.mirrorV'), True)
        cmds.setAttr((place2D + '.wrapU'), False)
        cmds.setAttr((place2D + '.wrapV'), False)
    
        self.connectAttr((place2D + '.outUV'), (fileNode + '.uv'))
        cmds.setAttr((fileNode + '.fileTextureName'), filePath + layerName, type='string')
        return [place2D, fileNode, node, group];
    
    def setParallaxDistance(self, group, distance):
        print('setParallaxDistance(' + group + ', ' + str(distance) + ')')
        if not cmds.objExists(group + '_preview'):
            print(group + '_preview does not exist.')
            return
        cmds.setAttr((group + '.parallaxDistance'), distance)
        self.setLockedAttr((group + '_preview.translateZ'), (-distance))
        self.setLockedAttr((group + '_preview.scaleX'), distance)
        self.setLockedAttr((group + '_preview.scaleY'), distance)
    
    def createParallaxGroup(self, groupName, size, parallaxSize, basename):
        #print('createParallaxGroup(' + groupName + ', (' + size[0] + ', ' + size[1] + '), ' + basename + ')')
        if not cmds.objExists(groupName):
            cmds.group(name=groupName, empty=True)[0]
        if not cmds.objExists(groupName + ".parallaxDistance"):
            cmds.addAttr(groupName, k=0, h=1, at='float', ln='parallaxDistance', sn='pd', min=0, max=10000, dv=1)
    
        ratio = (size[0] / float(parallaxSize[0]), size[1] / float(parallaxSize[1]))
        corner = self.getFrustumCorner('renderCamera', 1)
        corner = (corner[0] * ratio[0], corner[1] * ratio[1])
        selected = cmds.ls(sl=True)
        if cmds.objExists(groupName + "_preview"):
            cmds.delete(groupName + '_preview')
        plane = cmds.polyPlane(w=corner[0] * 4, h=corner[1] * 4, sx=1, sy=1, ax=(0, 0, 1), cuv=1, ch=1)
        cmds.select(plane[0], replace=True)
        # Causes a warning... try to fix later
        cmds.sets(e=True, forceElement=("parallax_" + basename + "_SG"))
        plane[0] = cmds.rename(plane[0], (groupName + "_preview"))
        # cmds.setAttr((plane[0] + ".visibility"), 0)
        rangeNode = cmds.shadingNode('setRange', asUtility=True)
        rangeNode = cmds.rename(rangeNode, (groupName + "_range"))
        cmds.parent(plane[0], 'renderCamera', relative=True)
        if(len(selected) > 0):
            cmds.select(selected, replace=True)
        else:
            cmds.select(clear=True)
    
    def getRoomSize(self):
        print("Room size : " + str(int(float(self.renderResolutionY_lineEdit.text()))) + "  :    " + str(int(float(self.renderResolutionX_lineEdit.text()))))
        return(int(float(self.renderResolutionY_lineEdit.text())), int(float(self.renderResolutionX_lineEdit.text())))
    
    def setParallaxSize(self, size=(1024, 768)):
        self.lockRenderGlobals(0)
        self.renderResolutionX_lineEdit.setText(str(size[1])) 
        self.renderResolutionY_lineEdit.setText(str(size[0])) 
         
        cmds.setAttr('defaultResolution.width', lock=False)
        cmds.setAttr('defaultResolution.height', lock=False)
        cmds.setAttr('defaultResolution.pixelAspect', lock=False)
        cmds.setAttr('defaultResolution.width', size[0])
        cmds.setAttr('defaultResolution.height', size[1])
        cmds.setAttr('defaultResolution.deviceAspectRatio', size[0] / float(size[1]))
        #cmds.setAttr('renderCamera.verticalFilmAperture', size[1] / float(size[0]))
        # self.lockRenderGlobals(1)
        
    def doLayerImport(self, folder, background, layers):
        print('Importing parallax layers from: ' + folder)
        if(not os.path.exists(folder)):
            raise ('Folder does not exist: ' + folder)
        size = (1024, 768)
        texNodes = self.createParallaxTextureNetwork(folder, background)
        size = cmds.getAttr(texNodes[1] + '.outSize')[0]
        self.setParallaxSize(size)
        for layer in layers:
            print(layer)
            groupName = 'parallax_'
            if layer[12] == 'b':
                groupName += 'background' + layer[13]
            elif layer[12] == 'f':
                groupName += 'foreground' + layer[13]
            else:
                continue
            texNodes = self.createParallaxTextureNetwork(folder, layer)
            layerSize = cmds.getAttr(texNodes[1] + '.outSize')[0]
            
            group = self.createParallaxGroup(groupName, layerSize, size, layer[12:14])
            if layer[12] == 'f':
                self.setParallaxDistance(groupName, (1 / float(layer[13])) + 10)
            elif layer[12] == 'b':
                self.setParallaxDistance(groupName, 36 * (float(layer[13]) + 1))
        self.setUI()
           
    def importLayers(self):
        multipleFilters = "Middleground Layer (*_b1." + fileExt + ");;All Files (*.*)"
        result = cmds.fileDialog2(cap="Select walk-able layer to import", fileFilter=multipleFilters, ds=2, fm=1, okc="Select")
        folder = os.path.split(result[0])[0] + '/'
        file = os.path.split(result[0])[1]
        if not file[12:14] == 'b1':
            result = cmds.confirmDialog(t='Problem!', m='Selected file is not background1. Cannot continue.', button=['OK'])
        else:
            layers = cmds.getFileList(fld=folder, fs=(file[0:12] + '??.' + fileExt))
            print(file[0:12] + '??.' + fileExt)
            print(layers)
            self.doLayerImport(folder, file, layers)
        
    def setUI(self):
        

        cam = self.createRenderCamera()
        #fileInfo = readFileInfo()
        self.assetFolderPath_lineEdit.setText(fileInfo['directoryPath'].replace("maya/scenes", "renders"))
        
        ''' Sync Scene, Renders and Textures folder '''
        try:
            if not fileInfo['directoryPath'] == "": 
                AlienbrainMaya.getLatest(fileInfo['directoryPath'])
                print("Scene folder sync-ed")
        except:
            reportError.reportError("Could not sync: " + fileInfo['directoryPath'] , inspect.stack())
        try:
            if not fileInfo['directoryPath'] == "": 
                AlienbrainMaya.getLatest(fileInfo['directoryPath'].replace("maya/scenes", "renders"))
                print("Scene folder sync-ed")
        except:
            reportError.reportError("Could not sync :" + fileInfo['directoryPath'].replace("maya/scenes", "renders") , inspect.stack())
        try:
            if not fileInfo['directoryPath'] == "": 
                AlienbrainMaya.getLatest(fileInfo['directoryPath'].replace("scenes", "texture"))
                print("Scene folder sync-ed")
        except:            
            reportError.reportError("Could not sync :" + fileInfo['directoryPath'].replace("scenes", "texture") , inspect.stack())           

        global gRoomSize        
        if cmds.objExists("parallax_background1_preview"):
            shaderGroups = cmds.listSets(object="parallax_background1_preview", type=1, ets=1)
            materials = cmds.listConnections((shaderGroups[0] + ".surfaceShader"), destination=False, source=True)
            fileNode = cmds.listConnections((materials[0] + ".color"), destination=False, source=True)
            size = []
            try:
                if os.path.exists(cmds.getAttr(fileNode[0] + ".fileTextureName")):
                    size = cmds.getAttr(fileNode[0] + ".outSize")
                    gRoomSize = [int(size[0][0]), int(size[0][1])]    
                else:
                    cmds.select(fileNode[0])
                    error("File does not exists : " + cmds.getAttr(fileNode[0] + ".fileTextureName") + " used in " + fileNode[0])
            except:
                reportError.reportError("No image file attached to parallax_background1_preview", inspect.stack())
            self.lockRenderGlobals(0)
            
            #try:
            print(gRoomSize)
            cmds.setAttr("defaultResolution.width", gRoomSize[0])
            cmds.setAttr("defaultResolution.height", gRoomSize[1])
            cmds.setAttr("defaultResolution.deviceAspectRatio", (gRoomSize[0] / float(gRoomSize[1])))
            #except:
            #    print "Could not set defaultResolution properties"

        else:
            width = cmds.getAttr("defaultResolution.width")
            height = cmds.getAttr("defaultResolution.height")
            gRoomSize = [int(width), int(height)]
            
        self.horizontalFO_doubleSpinBox.setValue(cmds.getAttr(renderCamera + "Shape.horizontalFilmOffset"))
        self.verticalFO_doubleSpinBox.setValue(cmds.getAttr(renderCamera + "Shape.verticalFilmOffset"))
        self.overscan_doubleSpinBox.setValue(cmds.getAttr(renderCamera + "Shape.overscan"))
        self.renderResolutionX_lineEdit.setText(str(gRoomSize[0])) 
        self.renderResolutionY_lineEdit.setText(str(gRoomSize[1]))
        self.refreshParallaxList()
        self.refreshObjectList()
        
        ''' Fix for Render View Error '''
        mel.eval("$gUseSaveScenePanelConfig = false;file -uc false;")
        mel.eval("$gUseScenePanelConfig = false;file -uc false;")
        
 
    def getParallaxLayers(self):
        ''' Returns all the transform nodes with name parallax_foreground or parallax_background '''
        transforms = cmds.ls(dag=True)
        groupNodes = []
        for transform in transforms:
            if not cmds.listRelatives(transform, p=True):
                if ("parallax_background" in transform) or ("parallax_foreground" in transform):
                    groupNodes.append(transform)
        groupNodes.sort()
        return groupNodes

    def reloadUI(self):
        self.setUI()
        #self.refreshParallaxList()

    def refreshParallaxList(self):
        #self.parallaxImages_listWidget.addItem("One")
        self.parallaxImages_listWidget.clear()
        groupNodes = self.getParallaxLayers()
        #print "Group Nodes : "
        #print groupNodes
        #for item in groupNodes:
        #    self.parallaxImages_listWidget.addItem(item)        
        xmlFile = str(self.assetFolderPath_lineEdit.text()).replace("\\", "/") + "/" + cmds.file(q=True, sn=True, shn=True).split(".")[0] + ".xml"
        print(xmlFile)
        oldLayers = []
        if os.path.exists(xmlFile):
            oldLayers = self.getExistingParallaxLayers(xmlFile)
        
        for layer in oldLayers:
            if not (layer in groupNodes):
                groupNodes.append(layer + "(missing from scene)")
        groupNodes.sort()       
        for group in groupNodes:
            self.parallaxImages_listWidget.addItem(group)
          
    def togglePreviewLayers(self, mode):
        self.previewParallax_checkBox.setEnabled(int(mode))
        count = self.parallaxImages_listWidget.count()                
        for index in range(count): 
            item = self.parallaxImages_listWidget.item(index).text()
            cmds.setAttr(str(item) + ".visibility", int(mode))
            cmds.setAttr(str(item) + "_preview.visibility", int(not mode))

    def toggleParallaxPreview(self):
        visibile = not self.previewParallax_checkBox.isChecked()
        #item = self.parallaxImages_listWidget.currentItem().text()
                
        ''' finding out list of selected items in a multiple selection list '''
        indexes = self.parallaxImages_listWidget.selectedIndexes()
        for index in indexes:
            item = self.parallaxImages_listWidget.item(index.row()).text()
            cmds.setAttr(str(item) + ".visibility", visibile)
            cmds.setAttr(str(item) + "_preview.visibility", not visibile) 
                   
    def referenceParallaxLayer(self, mode):
        ''' finding out list of selected items in a multiple selection list '''
        indexes = self.parallaxImages_listWidget.selectedIndexes()
        for index in indexes:
            item = str(self.parallaxImages_listWidget.item(index.row()).text())     
            self.referenceObjects(mode, str(item))
            self.selectParallaxLayer()
            
                
    def selectParallaxLayer(self):
        ''' this function sets :
            1. Preview Parallax button On & Off based on layer.visibility. 
            2. reads parallaxSpeed, parallaxDistance and updates the UI.
            3. Enable or disable "Reference" and "Dereference" button on UI
        
        '''
        cmds.editRenderLayerGlobals(currentRenderLayer="defaultRenderLayer", enableAutoAdjustments=True)
        indexes = self.parallaxImages_listWidget.selectedIndexes()
        for index in indexes:
            item = str(self.parallaxImages_listWidget.item(index.row()).text())
            ''' Selects multiple and single parallax layer objects in the scene '''
            if len(indexes) > 1:
                cmds.select(item, add=True)
            else:
                cmds.select(item)
                
            if cmds.objExists(item + "_preview"):
                print(int(cmds.getAttr(item + "_preview.visibility")))
                self.previewParallax_checkBox.setEnabled(not int(cmds.getAttr(item + "_preview.visibility")))
            if cmds.objExists(item + ".parallaxSpeed"):                
                speed = self.clamp(-2, 1, float(cmds.getAttr(item + ".parallaxSpeed")))
                self.parallaxSpeed_lineEdit.setText(str(speed))
            if cmds.objExists(item + ".parallaxDistance"):                
                speed = self.clamp(-2, 1, float(cmds.getAttr(item + ".parallaxDistance")))
                self.distance_lineEdit.setText(str(speed))
                
            fileInfo = readFileInfo()            
            referenceFileName = str(r'' + fileInfo['directoryPath'] + fileInfo['fileName'] + item.replace("parallax", "") + "." + fileInfo['fileExt'])
            referenceNodeName = ""
            try:
                referenceNodeName = cmds.file(referenceFileName, q=True, referenceNode=True)
            except:
                pass
            if (referenceNodeName):
                self.reference_btn.setEnabled(False)
                self.dereference_btn.setEnabled(True)
            else:
                self.reference_btn.setEnabled(True)
                self.dereference_btn.setEnabled(False)
                
      
    def referenceObjects(self, mode, object):             
        if (cmds.file(q=True, sn=True)) == "":
            error("File must be saved before referencing can be done.")
 
        file = cmds.file(q=True, sn=True, shn=True)
        fileName = file.split(".")[0]
        fileExt = file.split(".")[1]
        directoryPath = (cmds.file(q=True, sn=True)).replace(cmds.file(q=True, sn=True, shn=True), "")
        referenceFileName = r'' + directoryPath + fileName + object.replace("parallax", "") + "." + fileExt
        
        fileType = "mayaBinary"
        if(fileExt == "ma"):
            fileType = "mayaAscii" 
 
        if(mode == "reference"):            
            if not cmds.objExists(object):
                error("Cannot find object for export: " + object)
                
            ''' Check if Reference already exist '''    
            referenceNodeName = ""  
            try:
                referenceNodeName = cmds.file(referenceFileName, q=True, referenceNode=True)
                print("Already referenced")
            except:
                pass
            if (referenceNodeName == ""):
            #selected = cmds.ls(sl=True, l=True)
                cmds.select(object)
                cmds.file(referenceFileName, exportSelected=True, type=fileType)
                cmds.delete(object)
                cmds.file(referenceFileName, force=True, reference=True, gr=True, gn=object, type=fileType)
                print("Exporting " + object + " and then importing as reference from: " + referenceFileName + "\n");
            
        elif(mode == "dereference"):
            referenceNodeName = ""
            try:
                referenceNodeName = cmds.file(referenceFileName, q=True, referenceNode=True) 
            except:
                reportError.reportError("Either already De-referenced or scene file does not exist" , inspect.stack())                       
            if (referenceNodeName != ""):
                cmds.file(referenceFileName, importReference=True)

    ''' 
    -----------------------------------------------------------------------------------------------------------
          OBJECT FUNCTIONS 
    -----------------------------------------------------------------------------------------------------------   
    ''' 

    def selectObjects(self):
        indexes = self.objects_listWidget.selectedIndexes()
        for index in indexes:
            item = str(self.objects_listWidget.item(index.row()).text())
            ''' Selects multiple and single parallax layer objects in the scene '''
            if len(indexes) > 1:
                try:
                    cmds.select(item, add=True)
                except:
                    pass
            else:
                try:
                    cmds.select(item)
                except:
                    pass
                       


    def refreshObjectList(self):
        #self.parallaxImages_listWidget.addItem("One")
        self.objects_listWidget.clear()
        #fileInfo = readFileInfo()
        xmlFile = str(self.assetFolderPath_lineEdit.text()).replace("\\", " / ").rstrip("/") + "/" + fileInfo['fileName'] + ".xml"
        oldObjects = []
        if os.path.exists(xmlFile):
            oldObjects = self.getExistingObjectNames(xmlFile)
        children = []
        if cmds.objExists(" | objects"):
            children = cmds.listRelatives(" | objects", children=True)
            children.sort()
            for child in children:
                self.objects_listWidget.addItem(child)
                if not cmds.objExists(child + ".animated"):
                    cmds.addAttr(child, longName="animated", attributeType="bool", keyable=True)
                if not cmds.objExists(child + ".startFrame"):
                    cmds.addAttr(child, longName="startFrame", attributeType="long", keyable=True, defaultValue=1, minValue=1, hasMaxValue=False) 
                if not cmds.objExists(child + ".endFrame"):
                    cmds.addAttr(child, longName="endFrame", attributeType="long", keyable=True, defaultValue=1, minValue=1, hasMaxValue=False) 
        oldObjects.sort()
        for object in oldObjects:
            #print(object)
            if object not in children:
                self.objects_listWidget.addItem(object + " (missing from scene)")

    


    def getScreenSpaceFromPoint(self, pos):
        cam = self.getRenderCamera()
        ''' get the world space position of the point into a vector '''
        ''' multiply by 100 to convert units to centimeters, necessary for matrix multiplication '''
        ptVecWs = [pos[0] * 100, pos[1] * 100, pos[2] * 100]
        
        ''' Grab the worldInverseMatrix from cam_main '''
        invCamMatrix = cmds.getAttr(cam + ".worldInverseMatrix")
        
        cM = invCamMatrix              
        v1 = [ptVecWs[0], ptVecWs[1], ptVecWs[2], 1]
        
        v2 = [(cM[0] * v1[0] + cM[4] * v1[1] + cM[8] * v1[2] + cM[12] * v1[3]) ,
              (cM[1] * v1[0] + cM[5] * v1[1] + cM[9] * v1[2] + cM[13] * v1[3]) ,
              (cM[2] * v1[0] + cM[6] * v1[1] + cM[10] * v1[2] + cM[14] * v1[3]) ,
              (cM[3] * v1[0] + cM[7] * v1[1] + cM[11] * v1[2] + cM[15] * v1[3]) ]
        
        ptVecCs = [v2[0], v2[1], v2[2]]
        
        '''// Adjust the point's position for the camera perspective'''
        hfv = float(cmds.camera(cam, q=True, hfv=True))
        vfv = float(cmds.camera(cam, q=True, vfv=True))
        
        #thfv = float(math.degrees((math.tan(hfv / 2))))  --->  mel.eval("tand(" + str(hfv) + " / 2)")
        #tvfv = float(math.degrees((math.tan(vfv / 2))))  --->  mel.eval("tand(" + str(vfv) + " / 2)")

        thfv = float(math.tan((math.radians(hfv / 2))))
        tvfv = float(math.tan((math.radians(vfv / 2))))
         
        ptx = self.clamp(0.0, 1.0, ((ptVecCs[0] / (-ptVecCs[2])) / thfv) / 2.0 + 0.5);
        pty = self.clamp(0.0, 1.0, ((ptVecCs[1] / (-ptVecCs[2])) / tvfv) / 2.0 + 0.5);
        return [ptx, pty];       
      
      
    def getRenderExtents(self, object, start, end):
        extents = [gRoomSize[0], 0, gRoomSize[1], 0 ]
        for frame in range(start, end + 1):
            print(frame)
            
            cmds.currentTime(frame)
            bbox = cmds.exactWorldBoundingBox(object, ignoreInvisible=True)
            #boundingBox = cmds.curve(d=1, p=[(bbox[0], bbox[4], bbox[5]), (bbox[3], bbox[4], bbox[5]), (bbox[3], bbox[4], bbox[2]), (bbox[0], bbox[4], bbox[2]), (bbox[0], bbox[1], bbox[5]), (bbox[3], bbox[1], bbox[5]), (bbox[3], bbox[1], bbox[2]), (bbox[0], bbox[1], bbox[2])])

            for i in range(0, 4, 3):
                for j in range(1, 5, 3):
                    for k in range(2, 6, 3):
                        xy = self.getPixelFromPoint([bbox[i], bbox[j], bbox[k]])
                        #print i, j, k, xy, extents
                        #loc = cmds.spaceLocator()
                        #cmds.xform(loc, ws=True, t=(bbox[i], bbox[j], bbox[k]))
                        if xy[0] < extents[0]:
                            extents[0] = xy[0]
                        if xy[0] > extents[1]:
                            extents[1] = xy[0]
                        if xy[1] < extents[2]:
                            extents[2] = xy[1]
                        if xy[1] > extents[3]:
                            extents[3] = xy[1]
            extents[0] = self.clamp(0, gRoomSize[0] - 1, extents[0] - 1);
            extents[1] = self.clamp(0, gRoomSize[0] - 1, extents[1] + 1);
            extents[2] = self.clamp(0, gRoomSize[1] - 1, extents[2] - 1);
            extents[3] = self.clamp(0, gRoomSize[1] - 1, extents[3] + 1);  
            print "_________________________"
            print extents
            print "_________________________"
        return extents;


    def getPixelFromPoint(self, pos):
        pixels = []
        screenPoints = self.getScreenSpaceFromPoint(pos)
        print screenPoints
        pixels.append(int(gRoomSize[0] * screenPoints[0]))
        pixels.append(int(gRoomSize[1] * (1 - screenPoints[1])))
        return pixels 
    
    def getPixelFromPivot(self, object):
        pos = cmds.xform(object, q=True, worldSpace=True, rotatePivot=True)
        return self.getPixelFromPoint(pos)
    

    def setAsGround(self):
        items = cmds.ls(sl=True)
        for item in items:
            itemShapeNode = cmds.listRelatives(item)
            cmds.addAttr(itemShapeNode, longName='setGround', attributeType='bool', keyable=True, defaultValue=True)
            print(item + " set as ground")


    def setAttribute(self, objects, attribute, switchTo):
        if len(objects) > 1:
            for objName in objects:
                mObj = OpenMaya.MObject()
                mSelectionList = OpenMaya.MSelectionList()
                mSelectionList.add(objName)
                mSelectionList.getDependNode(0, mObj)
                
                # Dag Path
                mDagPath = OpenMaya.MDagPath()
                OpenMaya.MFnDagNode(mObj).getPath(mDagPath)
                
                
                #print mDagPath.fullPathName()
                try:
                    mDagPath.extendToShape()
                    mFnMesh = OpenMaya.MFnMesh(mDagPath)
                    mFnDagNode = OpenMaya.MFnDagNode(mObj)
                    #print mFnDagNode.fullPathName()
                    #print mFnMesh.fullPathName()
                    
                    # Dependency Node                
                    mFnDependencyNode = OpenMaya.MFnDependencyNode(mObj)
                    mFnDependencyNode.name()
                      
                    
                    #mPlugArray = OpenMaya.MPlugArray()
                    #mFnMesh.getConnections(mPlugArray)
                    
                    try:
                        cmds.editRenderLayerAdjustment(mFnDependencyNode.name() + "." + attribute)
                        primaryVisibility = mFnMesh.findPlug(attribute)
                        primaryVisibility.setBool(switchTo)
                    except:
                        primaryVisibility = mFnMesh.findPlug(attribute)
                        primaryVisibility.setBool(switchTo)
                    #print mDagPath.fullPathName()
    
                except:
                    pass

    def renderAndSave(self, frames, objectFile, renderLayer, alpha=False):
        '''
        1. Check-out file to be rendered and saved.
        2. Delete the copy existing on drive.
        3. Render and Save file
        '''
        static = False
        if frames[0] == frames[1]:
            static = True
        if not alpha:
            try:
                AlienbrainMaya.checkOutFile(objectFile, "Automatic check-out from Render Tools")
            except:
                print "Could not check out " + objectFile

        try:
            summary = subprocess.Popen("del " + objectFile.replace("/", "\\") + " /f", shell=True, stdout=subprocess.PIPE)
            out, err = summary.communicate()
        except:
            reportError.reportError("could not delete : " + objectFile + "while Rendering Object" , inspect.stack())
        if not static:
            for i in range(frames[0], frames[1] + 1):
                cmds.currentTime(i, update=True)
                cmds.editRenderLayerGlobals(currentRenderLayer=matteLayer, enableAutoAdjustments=True)
                self.doRender(1)
                saveFile = objectFile.replace(("." + fileExt), (i.zfill(3) + ("." + fileExt)))
                saveFile = objectFile
                #AlienbrainMaya.checkOutFile(saveFile, "Automatic check-out from Render Tools")
                cmds.renderWindowEditor("renderView", e=True, writeImage=saveFile)
                """if self.checkInRenderedObject_checkBox.isChecked():
                    AlienbrainMaya.checkInFile(saveFile, "Automatic check-out from Render Tools")"""
            cmds.currentTime(frames[0], update=True)
        else:
            cmds.currentTime(frames[0], update=True)
            cmds.editRenderLayerGlobals(currentRenderLayer=renderLayer, enableAutoAdjustments=True)
            self.doRender(1)
            saveFile = objectFile
            cmds.renderWindowEditor("renderView", e=True, writeImage=saveFile)        
        print "File Saved on disk"



        
    def renderSelectedObjects_NewMethod(self, ajpg=0, xmlFile=""):
        if xmlFile == "":
            fileInfo = readFileInfo()
            xmlFile = str(self.assetFolderPath_lineEdit.text()).replace("\\", " / ").rstrip("/") + "/" + fileInfo['fileName'] + ".xml"
        selected = cmds.ls(selection=True, long=True)
        listRender = True
        object = []
        
        ''' finding selected items in QwidgetList ------------------------------------------------'''
        selectedIndexes = self.objects_listWidget.selectedIndexes()
        selectedItems = []
        if not len(selectedIndexes):
                selectedItems = cmds.ls(sl=True, long=True)
                listRender = False   
                if not len(selectedItems):
                    error("Please select at least one object to render!");
        else:
            for index in selectedIndexes:
                selectedItems.append(str("|objects|" + self.objects_listWidget.item(index.row()).text()))
                
        
        '''-----------------------------------------------------------------------------------------''' 
                      
        ''' finding all Parallax Layers in the scene ----------------------------------------------------------'''
        cam = self.getRenderCamera() 

        allItems = cmds.listRelatives(cam, allDescendents=True, type="transform")
        
        
        ''' deleting all existing Render Layers '''
        self.deleteExtraRenderLayers()
  
        print("createObjectsInRenderLayerComplete") 
        #selectedItems = cmds.ls(sl=True)
        alldag = cmds.ls(dag=True, long=True)
        tempRelatives = []
        dagRelatives = []
        tempRelatives.append(cmds.listRelatives(alldag, allDescendents=True, allParents=True, fullPath=True))
        for i in tempRelatives[0]:
            if not (i in dagRelatives):
                dagRelatives.append(i)
                

        selectedObjectsRelatives = (cmds.listRelatives(selectedItems, fullPath=True, allDescendents=True))
        for i in selectedObjectsRelatives:
            if i in dagRelatives:
                dagRelatives.remove(i)

        renderLayer = cmds.createRenderLayer(dagRelatives, name="tempRenderLayer", number=1, noRecurse=True)
        cmds.editRenderLayerGlobals(currentRenderLayer=renderLayer, enableAutoAdjustments=True)
        
        # Turn Primary Visibility - Off
        self.setAttribute(objects=dagRelatives, attribute="primaryVisibility", switchTo=False)
        
       
        # Turn 'Visible in Transparency' off
        cmds.editRenderLayerGlobals(currentRenderLayer=renderLayer, enableAutoAdjustments=True)
        self.setAttribute(objects=dagRelatives, attribute="miTransparencyCast", switchTo=False)
        
        
        # find Ground Objects
        ground = []        
        for objName in dagRelatives:
            mObj = OpenMaya.MObject()
            mSelectionList = OpenMaya.MSelectionList()
            mSelectionList.add(objName)
            mSelectionList.getDependNode(0, mObj)
            
            # Dag Path
            mDagPath = OpenMaya.MDagPath()
            OpenMaya.MFnDagNode(mObj).getPath(mDagPath)
            
            
            #print mDagPath.fullPathName()
            try:
                mDagPath.extendToShape()
                mFnMesh = OpenMaya.MFnMesh(mDagPath)
                mFnDagNode = OpenMaya.MFnDagNode(mObj)
                #print mFnDagNode.fullPathName()
                #print mFnMesh.fullPathName()
                
                # Dependency Node                
                mFnDependencyNode = OpenMaya.MFnDependencyNode(mObj)
                mFnDependencyNode.name()
                  
                
                #mPlugArray = OpenMaya.MPlugArray()
                #mFnMesh.getConnections(mPlugArray)
                

                try:
                    setGround = mFnMesh.findPlug("setGround")
                    print "Set Ground : " + str(setGround.asBool())                    
                    
                    if setGround.asBool() == "True":
                        primaryVisibility = mFnMesh.findPlug("primaryVisibility")
                        primaryVisibility.setBool(True)
                        ground.append(mDagPath.fullPathName())

                    else:
                        ground.append(mDagPath.fullPathName())

                except:
                    pass
            except:
                pass
                        
        ''' - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -'''
            
        ''' Hide all the objects inside 'Hidden' group - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -'''


        '''
        if cmds.objExists('Hidden'):
            alldag = cmds.ls('Hidden', dag=True, long=True)
            objects = cmds.listRelatives(alldag, allDescendents=True, allParents=False, fullPath=True)
            for object in objects:
                try:
                    objNode = nameToNode(object)
                    #if objNode.apiTypeStr() == 'kTransform':
                    attributePlug = nameToNodePlug("visibility", objNode)
                    attributePlug.setBool(False)
                except:
                    reportError.reportError("Could not Hide Object : " + i)
        '''
        ''' - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -'''


        # Create Alpha Channel for the object.
        ItemsForMatteLayer = []
        for item in ground:
            ItemsForMatteLayer.append(item)
        #for item in selectedItems:
        #    ItemsForMatteLayer.append(item)    
        
        filmOffset = CameraOperations.setCameraSettings(self)
        
        for item in selectedItems:
            ItemsForMatteLayer.append(item)
            self.deleteExtraRenderLayers("matteLayer")
            # 1. create a blank layer with Selected objects and ground objects.
            #matteLayer = cmds.createRenderLayer(ItemsForMatteLayer, name="matteLayer", number=2, noRecurse=True)
            matteLayer = cmds.createRenderLayer(ItemsForMatteLayer, name="matteLayer", noRecurse=True)
            cmds.editRenderLayerGlobals(currentRenderLayer=matteLayer, enableAutoAdjustments=True)
            
            for groundItem in ground:
                self.createShader(name="blackSurfaceShader", color=(0, 0, 0), attachToObject=groundItem, shaderType="surfaceShader", currentLayer=matteLayer)
            #for item in selectedItems:
            #    self.createShader(name="whiteSurfaceShader", color=(1, 1, 1), attachToObject=item)
            self.createShader(name="whiteSurfaceShader", color=(1, 1, 1), attachToObject=item, shaderType="surfaceShader", currentLayer=matteLayer)   
            
                    
            print("Rendering :" + item + "\n")
            xyz = cmds.xform((item), q=True, worldSpace=True, rotatePivot=True)            
            frames = [1, 1]


            multiplier = int(self.objectRenderSize_doubleSpinBox.value())
            extents = self.getRenderExtents(item, frames[0], frames[1])
            
            cmds.setAttr("defaultRenderGlobals.left", extents[0] * multiplier)
            cmds.setAttr("defaultRenderGlobals.rght", extents[1] * multiplier)
            cmds.setAttr("defaultRenderGlobals.bot", (gRoomSize[1] - extents[3]) * multiplier)
            cmds.setAttr("defaultRenderGlobals.top", (gRoomSize[1] - extents[2]) * multiplier)
            '''
            cmds.setAttr("defaultRenderGlobals.left", extents[0])
            cmds.setAttr("defaultRenderGlobals.rght", extents[1])
            cmds.setAttr("defaultRenderGlobals.bot", (gRoomSize[1] - extents[3]))
            cmds.setAttr("defaultRenderGlobals.top", (gRoomSize[1] - extents[2]))
            '''
            cmds.setAttr("defaultRenderGlobals.imageFormat", 32) 
            fileInfo = readFileInfo()
            itemName = item
            try:
                itemName = item.split("|")
                itemName = itemName[len(itemName) - 1]
            except:
                pass
            directoryPath = str(self.assetFolderPath_lineEdit.text()).rstrip("/") + "/"
            objectFile = directoryPath + fileInfo['fileName'] + "_" + itemName + "." + fileExt

            try:
                summary = subprocess.Popen("del " + directoryPath.replace("/", "\\") + "*_alpha.* /f", shell=True, stdout=subprocess.PIPE)
                out, err = summary.communicate()
            except:
                reportError.reportError("could not delete : " + b + "while exporting to Metaplace" , inspect.stack())
                print "could not delete :" + b.replace("/", "\\")
            
            ''' Rendering ALPHA map '''
            static = False
            print "Frames : "
            print frames[0]
            print frames[1]
            if frames[0] == frames[1]:
                static = True            
            objectAlphaFile = str(self.assetFolderPath_lineEdit.text()).rstrip("/") + "/" + fileInfo['fileName'] + "_" + itemName + "_alpha." + fileExt

            try:
                self.renderAndSave(frames=frames, objectFile=objectAlphaFile, renderLayer=matteLayer, alpha=True)
                # this is to compensate Maya bug in which Maya does not update Layer overrides without switching to different layers multiple times.
                cmds.editRenderLayerGlobals(currentRenderLayer=matteLayer)
                cmds.editRenderLayerGlobals(currentRenderLayer=renderLayer)
                cmds.evalDeferred("cmds.editRenderLayerGlobals(currentRenderLayer=\"defaultRenderLayer\")")
                cmds.editRenderLayerGlobals(currentRenderLayer="defaultRenderLayer")
                
                self.renderAndSave(frames=frames, objectFile=objectFile, renderLayer=renderLayer, alpha=False)
            except:
                reportError.reportError("Render of Object : " + itemName + " Failed" , inspect.stack())
                cmds.error()
 
            '''
            for i in range(frames[0], frames[1] + 1):
                cmds.currentTime(i, update=True)
                cmds.editRenderLayerGlobals(currentRenderLayer=matteLayer)
                self.doRender(1)
                if not static :
                    saveFile = objectAlphaFile.replace(("." + fileExt), (i.zfill(3) + ("_alpha." + fileExt)))
                saveFile = objectAlphaFile
                #AlienbrainMaya.checkOutFile(saveFile, "Automatic check-out from Render Tools")
                cmds.renderWindowEditor("renderView", e=True, writeImage=saveFile)
                """if self.checkInRenderedObject_checkBox.isChecked():
                    AlienbrainMaya.checkInFile(saveFile, "Automatic check-out from Render Tools")"""
            cmds.currentTime(frames[0], update=True)
            
            '''
            ''' Rendering COLOR Map '''
            '''
            for i in range(frames[0], frames[1] + 1):
                cmds.currentTime(i, update=True)
                cmds.editRenderLayerGlobals(currentRenderLayer=renderLayer)
                self.doRender(1)
                if not static :
                    saveFile = objectFile.replace(("." + fileExt), (i.zfill(3) + ("." + fileExt)))
                saveFile = objectFile
                AlienbrainMaya.checkOutFile(saveFile, "Automatic check-out from Render Tools")
                cmds.renderWindowEditor("renderView", e=True, writeImage=saveFile)
            cmds.currentTime(frames[0], update=True)
            '''
       
 
            offset = self.getPixelFromPivot(item) 
            print("-------------------------------------")   
            print("Checking out Xml File : " + xmlFile)
            AlienbrainMaya.checkOutFile(xmlFile, comment="Adding/Updating Object Render :" + item)
            print("-------------------------------------")                             
            self.updateRoomXML()
            tempExt = [extents[0] * multiplier, extents[2] * multiplier, extents[1] * multiplier, extents[3] * multiplier]
            
            ''' find Trim size of Color pass file and pass it to Alpha pass file so that both have same exact image size '''

            trimSize = self.processObjectImage(objectFile, tempExt, 75, xyz, offset, frames, "", ajpg)
            ItemsForMatteLayer.remove(item)
            self.processObjectImage(objectAlphaFile, tempExt, 75, xyz, offset, frames, trimSize, ajpg, False)
            
            #cmds.setAttr(renderCamera + "Shape.horizontalFilmOffset", filmOffset[0] * multiplier)
            #cmds.setAttr(renderCamera + "Shape.verticalFilmOffset", filmOffset[1] * multiplier)
            cmds.setAttr(renderCamera + "Shape.horizontalFilmOffset", filmOffset[0])
            cmds.setAttr(renderCamera + "Shape.verticalFilmOffset", filmOffset[1])
        

            ''' Combining ALPHA and COLOR map in one image. '''
            rgb_image = Image.open(objectFile)
            alpha_image = Image.open(objectAlphaFile)
            
            rgb_image_channels = rgb_image.split()
            alpha_image_channels = alpha_image.split()
            
            # To check if height and width of alpha image and rgb images matches or not.
            # PIL can not combine 2 images of different sizes.
            alphaWidth, alphaHeight = alpha_image.size
            rgbWidth, rgbHeight = rgb_image.size
            if (not alphaWidth == rgbWidth) and (not alphaHeight == rgbHeight):
                print "Alpha Image and RGB Image Size Mismatch : Re-rendering Images."
                # If mismatch delete both the files and re-render both files. 
                try:
                    summary = subprocess.Popen("del " + objectFile.replace("/", "\\") + " /f", shell=True, stdout=subprocess.PIPE)
                    out, err = summary.communicate()
                except:
                    reportError.reportError("could not delete : " + objectFile + "while exporting to Metaplace" , inspect.stack())
                try:
                    summary = subprocess.Popen("del " + objectAlphaFile.replace("/", "\\") + " /f", shell=True, stdout=subprocess.PIPE)
                    out, err = summary.communicate()
                except:
                    reportError.reportError("could not delete : " + objectAlphaFile + "while exporting to Metaplace" , inspect.stack())
                try:
                    self.renderAndSave(frames=frames, objectFile=objectAlphaFile, renderLayer=matteLayer, alpha=True)
                    self.renderAndSave(frames=frames, objectFile=objectFile, renderLayer=renderLayer, alpha=False)
                except:
                    reportError.reportError("Re-rendering of the objects failed, Please restart Maya : ", inspect.stack())   
            try:               
                # Does not work - as channels are PIL objects.
                #newAlpha = alpha_image_channels[3] - rgb_image_channels[3]
                #combined_Image = Image.merge("RGBA", (rgb_image_channels[0], rgb_image_channels[1], rgb_image_channels[2], alpha_image_channels[3]))
                
                newAlpha = ImageChops.multiply(alpha_image_channels[3], rgb_image_channels[3])
                combined_Image = Image.merge("RGBA", (rgb_image_channels[0], rgb_image_channels[1], rgb_image_channels[2], newAlpha))
                
                combined_Image.save(objectFile)
            except:
                reportError.reportError("could not Combine Alpha and RGB Images, Please restart Maya : ", inspect.stack())
                
            if self.checkInRenderedObject_checkBox.isChecked():
                AlienbrainMaya.checkInFile(objectFile, "Automatic check-out from Render Tools")
                print "File Checked in : " + objectFile
                print("-------------------------------------")
                print("Checking in Xml File : ")
                AlienbrainMaya.checkInFile(xmlFile, comment="Added/Updated Object Render :" + item)
                print("-------------------------------------")
            else:
                print "File not checked in : " + objectFile
                print("-------------------------------------") 
                print("Undo Check-out Xml File : ")
                AlienbrainMaya.undoCheckOutFile(xmlFile)
                print("-------------------------------------")                
               
            try:
                os.remove(objectAlphaFile)
            except:
                pass
            
            print "Finished Rendering : " + str(item) 
                    

        

    def renderSelectedObjects(self, renderType):
        selected = cmds.ls(selection=True, long=True)
        listRender = True
        object = []
        ''' finding selected items in QwidgetList ------------------------------------------------'''
        selectedIndexes = self.objects_listWidget.selectedIndexes()
        selectedItems = []
        if not len(selectedIndexes):
                selectedItems = cmds.ls(sl=True, long=True)
                listRender = False   
                if not len(selectedItems):
                    error("Please select at least one object to render!");
        else:
            for index in selectedIndexes:
                selectedItems.append(str("|objects|" + self.objects_listWidget.item(index.row()).text()))

        '''-----------------------------------------------------------------------------------------''' 
                      
        ''' finding all Parallax Layers in the scene ----------------------------------------------------------'''
        cam = self.getRenderCamera() 

        allItems = cmds.listRelatives(cam, allDescendents=True, type="transform")
  
        previews = []
        for item in allItems:
            previews.append(cmds.getAttr(item + ".visibility"))
            cmds.setAttr((item + ".visibility"), 0)           
        ''' --------------------------------------------------------------------------------------------------'''
            
        ''' Hide all the objects inside 'Hidden' group ----------------------------------------'''

        if cmds.objExists('Hidden'):
            alldag = cmds.ls('Hidden', dag=True, long=True)
            objects = cmds.listRelatives(alldag, allDescendents=True, allParents=False, fullPath=True)
            for object in objects:
                try:
                    objNode = nameToNode(object)
                    #if objNode.apiTypeStr() == 'kTransform':
                    attributePlug = nameToNodePlug("visibility", objNode)
                    attributePlug.setBool(False)
                except:
                    reportError.reportError("Could not Hide Object : " + i , inspect.stack())
        ''' ----------------------------------------------------------------------------------'''

        filmOffset = CameraOperations.setCameraSettings(self)
        
        
        for item in selectedItems:
            print("Rendering :" + item + "\n")
            xyz = cmds.xform((item), q=True, worldSpace=True, rotatePivot=True)            
            frames = [1, 1]
                
   
            if renderType == "complete":
                print("COMPLETE RENDER")
                renderLayer = self.createObjectsInRenderLayerComplete((item), 1)
            else:
                if listRender:
                    renderLayer = self.createObjectsInRenderLayer((item), 1)
                else:
                    renderLayer = self.createSceneObjectsInRenderLayer((item), 1)

          

            if(cmds.objExists("|objects|" + item + ".animated")):
                if cmds.getAttr("|objects|" + item + ".animated") == 1:
                    frames[0] = cmds.getAttr("|objects|" + item + ".startFrame")
                    frames[1] = cmds.getAttr("|objects|" + item + ".endFrame")
               
            static = 0
            if frames[0] == frames[1]:
                static = 1
            multiplier = int(self.objectRenderSize_doubleSpinBox.value())
            extents = self.getRenderExtents(item, frames[0], frames[1])
            
            cmds.setAttr("defaultRenderGlobals.left", extents[0] * multiplier)
            cmds.setAttr("defaultRenderGlobals.rght", extents[1] * multiplier)
            cmds.setAttr("defaultRenderGlobals.bot", (gRoomSize[1] - extents[3]) * multiplier)
            cmds.setAttr("defaultRenderGlobals.top", (gRoomSize[1] - extents[2]) * multiplier)
            '''
            cmds.setAttr("defaultRenderGlobals.left", extents[0])
            cmds.setAttr("defaultRenderGlobals.rght", extents[1])
            cmds.setAttr("defaultRenderGlobals.bot", (gRoomSize[1] - extents[3]))
            cmds.setAttr("defaultRenderGlobals.top", (gRoomSize[1] - extents[2]))
            '''
            cmds.setAttr("defaultRenderGlobals.imageFormat", 32) 
            fileInfo = readFileInfo()
            itemName = item
            try:
                itemName = item.split("|")
                itemName = itemName[len(itemName) - 1]
            except:
                pass
            objectFile = str(self.assetFolderPath_lineEdit.text()).rstrip("/") + "/" + fileInfo['fileName'] + "_" + itemName + "." + fileExt
            for i in range(frames[0], frames[1] + 1):
                cmds.currentTime(i, update=True)
                cmds.editRenderLayerGlobals(currentRenderLayer=renderLayer, enableAutoAdjustments=True)
                self.doRender(1)
                if not static :
                    saveFile = objectFile.replace(("." + fileExt), (i.zfill(3) + ("." + fileExt)))
                saveFile = objectFile
                AlienbrainMaya.checkOutFile(saveFile, "Automatic check-out from Render Tools")
                cmds.renderWindowEditor("renderView", e=True, writeImage=saveFile)
                ''''if self.checkInRenderedObject_checkBox.isChecked():
                    AlienbrainMaya.checkInFile(saveFile, "Automatic check-out from Render Tools")'''
            cmds.currentTime(frames[0], update=True)
            offset = self.getPixelFromPivot(item)
            '''
            try:
                cmds.delete(renderLayer)
            except:
                pass
            '''
            self.updateRoomXML()
            tempExt = [extents[0] * multiplier, extents[2] * multiplier, extents[1] * multiplier, extents[3] * multiplier]
            #tempExt = [extents[0] , extents[2] , extents[1] , extents[3] ]
            
            self.processObjectImage(objectFile, tempExt, 75, xyz, offset, frames, 0, "")
      
            #cmds.setAttr(renderCamera + "Shape.horizontalFilmOffset", filmOffset[0] * multiplier)
            #cmds.setAttr(renderCamera + "Shape.verticalFilmOffset", filmOffset[1] * multiplier)
            cmds.setAttr(renderCamera + "Shape.horizontalFilmOffset", filmOffset[0])
            cmds.setAttr(renderCamera + "Shape.verticalFilmOffset", filmOffset[1])       
   
                                  
    def renderObjects(self, renderType="semi"):
        message = ""
        ''' finding out list of selected items in a multiple selection list '''
        self.resetOverscanHVOffset()
        indexes = self.objects_listWidget.selectedIndexes()
        for index in indexes:
            item = self.objects_listWidget.item(index.row()).text()
            message += (item + ",")
        message = message[0:len(message) - 2]
        print self.checkOutXML("checkOut", "Rendering single object: " + message)
        fileInfo = readFileInfo()
        saveFile = str(self.assetFolderPath_lineEdit.text()).rstrip("/") + "/" + fileInfo['fileName'] + ".xml"
        if not os.path.exists(saveFile):
            self.updateRoomXML()
        self.renderSelectedObjects_NewMethod(xmlFile=saveFile)
        #self.checkOutXML("checkIn", "Render single object: " + message)

    def deleteExtraRenderLayers(self, layerName="tempRenderLayer"):
        cmds.editRenderLayerGlobals(currentRenderLayer="defaultRenderLayer")
        try:
            existingRenderLayers = cmds.ls(layerName + "*")
            for renderLayer in existingRenderLayers :
                try:
                    cmds.delete(renderLayer)
                    print renderLayer + " deleted "
                except:
                    pass
        except:
            pass
        
        
    def creatMatteMaterial(self):
        node = "matteBorder_MAT"
        group = "matteBorder_SG"
        if not (cmds.objExists(node)):
            node = cmds.shadingNode("lambert", name="matteBorder_MAT", asShader=True)
        if not (cmds.objExists(group)):
            group = cmds.sets(name="matteBorder_SG", empty=True, renderable=True, noSurfaceShader=True)
        if not (cmds.isConnected((node + ".outColor"), (group + ".surfaceShader"))):
            cmds.connectAttr((node + ".outColor"), (group + ".surfaceShader"), force=True)
        cmds.setAttr((node + ".matteOpacityMode") , 0)
        return group

    def createShader(self, name="surfaceShader", color=(0, 0, 0), attachToObject="", shaderType="surfaceShader", currentLayer=""):
        if not currentLayer == "":
            cmds.editRenderLayerGlobals(currentRenderLayer=currentLayer, enableAutoAdjustments=True)    
        shaderExists = False
        mObj = OpenMaya.MObject()
        mSelectionList = OpenMaya.MSelectionList()
        
        try:
            mSelectionList.add(name)
            shaderExists = True
        except RuntimeError:
            pass
            ''' shader does not exists'''
        
        shadingNodeName = name
        shadingGroupName = name + 'Group'
        dagModifier = OpenMaya.MDagModifier()
                
        if not shaderExists:
            ''' Create Shading Node and Shading Group '''
            # Create the shading node.            
            dagModifier.commandToExecute('shadingNode -asShader -name ' + shadingNodeName + ' ' + shaderType + ';')
            # Create the shading group.            
            dagModifier.commandToExecute('sets -renderable true -noSurfaceShader true -empty -name ' + shadingGroupName + ';')    
            try:
                dagModifier.commandToExecute('connectAttr -f ' + shadingNodeName + '.outColor ' + shadingGroupName + '.surfaceShader;')
            except:
                pass
        
        if shaderType == "surfaceShader" :
            dagModifier.commandToExecute('setAttr "' + shadingNodeName + '.outColor" -type double3 ' + str(color[0]) + " " + str(color[1]) + " " + str(color[2]) + ';')
            dagModifier.commandToExecute('setAttr "' + shadingNodeName + '.outMatteOpacity" -type double3 ' + str(color[0]) + " " + str(color[1]) + " " + str(color[2]) + ';')
        
        if shaderType == "lambert" :
            if isinstance(color, str):                
                # if fileNode already exists.
                fileNode = shadingNodeName + 'File'
                fileNodeExists = False
                try:
                    mSelectionList.add(name)
                    fileNodeExists = True
                except RuntimeError:
                    pass
                if not fileNodeExists:
                    dagModifier.commandToExecute('shadingNode -asTexture file -name \"' + fileNode + '\";')
                    
                dagModifier.commandToExecute('setAttr -type "string"  \"' + fileNode + '.fileTextureName"  \"' + color + '\";')
                try:
                    dagModifier.commandToExecute('connectAttr -f ' + fileNode + '.outColor ' + shadingNodeName + '.color ;')
                    dagModifier.commandToExecute('connectAttr -f ' + fileNode + '.outTransparency ' + shadingNodeName + '.transparency ;')

                except:
                    pass
        dagModifier.doIt()
        
        if not attachToObject == "":
            print "Objects to be attached"
            print attachToObject
            if shaderType == "surfaceShader" :
                try:
                    cmds.sets(attachToObject, forceElement=shadingGroupName, e=True) 
                    #dagModifier.commandToExecute('sets -e -forceElement ' + shadingGroupName + ' ' + attachToObject)
                except:
                    try:
                        # try once again
                        cmds.sets(attachToObject, edit=True, forceElement=shadingGroupName)
                    except:
                        print "----------------------------"
                        print "print Objects to be attached"
                        print attachToObject
                        print "----------------------------"
                        # if multiple objects are in attachToObject try applying material one by one.
                        if isinstance(attachToObject, (list, tuple)):
                            for object in attachToObject:
                                print "Object Name :" + str(object)
                                try:
                                    cmds.sets(object, forceElement=shadingGroupName)
                                except:
                                    print "No matte material applied on" + str(object)
                                print"-----------------------"
                        else:
                            try:
                                try:
                                    cmds.sets(attachToObject, edit=True, remove=shadingGroupName)
                                except:
                                    pass
                                cmds.sets(attachToObject, edit=True, forceElement=shadingGroupName)
                            except:
                                attachToObject = attachToObject.strip("\n").strip("\t").strip("\r\n")
                                print "No " + shadingGroupName + " material applied on" + str(attachToObject)
                                print sys.exc_info()
                                print"-----------------------"                            
                    #dagModifier.commandToExecute('sets -forceElement ' + shadingGroupName + ' ' + attachToObject)
            if shaderType == "lambert" :
                cmds.sets(attachToObject, forceElement=shadingGroupName, e=True)
                #dagModifier.commandToExecute('sets -forceElement ' + shadingGroupName + ' ' + attachToObject)
                    
        
        

    def createObjectsInRenderLayerComplete(self, selectedItems, mode):
        ''' This function collects all the passed objects, its parents & children and camera 
            and puts it in a Render Layer.
        '''   
        print("createObjectsInRenderLayerComplete")     
        alldag = cmds.ls(dag=True, long=True)
        tempRelatives = []
        dagRelatives = []
        tempRelatives.append(cmds.listRelatives(alldag, allDescendents=True, allParents=True, fullPath=True))
        for i in tempRelatives[0]:
            if not (i in dagRelatives):
                dagRelatives.append(i)
                
        selectedObjectsRelatives = (cmds.listRelatives(selectedItems, fullPath=True))
        for i in selectedObjectsRelatives:
            if i in dagRelatives:
                dagRelatives.remove(i)
        
        renderLayer = cmds.createRenderLayer(dagRelatives, name="tempRenderLayer", number=1, noRecurse=True)
        cmds.editRenderLayerGlobals(currentRenderLayer=renderLayer, enableAutoAdjustments=True)
        for item in dagRelatives:
            try:
                cmds.editRenderLayerAdjustment((item + ".primaryVisibility"), layer=renderLayer)
                cmds.setAttr((item + ".primaryVisibility"), 0)
            except:
                pass
            try:
                cmds.editRenderLayerAdjustment((item + ".miTransparencyCast"), layer=renderLayer)
                cmds.setAttr((item + ".miTransparencyCast"), 0)
            except:
                pass
        
        objectRelatives = cmds.listRelatives(selectedItems, fullPath=True)
        print("Object Relatives :")
        print(objectRelatives)
        '''
        for item in cmds.listRelatives(selectedItems, fullPath=True):
            try:
                cmds.editRenderLayerAdjustment((item + ".primaryVisibility"), layer=renderLayer)
                cmds.editRenderLayerGlobals(currentRenderLayer=renderLayer)
                cmds.setAttr((item + ".primaryVisibility"), 1)
            except:
                print item
            try:
                cmds.editRenderLayerAdjustment((item + ".miTransparencyCast"), layer=renderLayer)
                cmds.setAttr((item + ".miTransparencyCast"), 1)
            except:
                print item
        '''
        return renderLayer
    
    
    
    
    
    def createSceneObjectsInRenderLayer(self, selectedItems, mode):
        ''' This function collects all the passed objects, its parents & children and camera 
            and puts it in a Render Layer.
        '''
        print("createObjectsInRenderLayer")
        dagObjects = cmds.ls(dag=True, l=True) 
        ''' Delete existing Render Layers from the scene '''
        try:
            existingRenderLayers = cmds.ls("tempRenderLayer*")
            for renderLayer in existingRenderLayers :
                try:
                    cmds.delete(renderLayer)
                except:
                    pass
        except:
            pass 
            '''no render layer present'''
        renderLayer = cmds.createRenderLayer(dagObjects, name="tempRenderLayer", number=1, noRecurse=True)
        
        temp_selectedItems = []

        ''' if selectedItem is an Array '''
        if isinstance(selectedItems, (list, tuple)):
            for item in selectedItems:
                temp_selectedItems.append(item)
                temp_selectedItems.append(cmds.listRelatives(item, allDescendents=True, fullPath=True))
                temp_selectedItems.append(cmds.listRelatives(item, allParents=True, fullPath=True))       
        else:
            temp_selectedItems.append(selectedItems)
            try:
                for i in cmds.listRelatives(selectedItems, allDescendents=True, fullPath=True):
                    temp_selectedItems.append(i)
            except:
                pass
            try:    
                for i in cmds.listRelatives(selectedItems, allParents=True, fullPath=True):
                    temp_selectedItems.append(i)
            except:
                pass
            
       
        camera = self.getRenderCamera()
        try: 
            for i in cmds.listRelatives(camera, allDescendents=True, fullPath=True):
                temp_selectedItems.append(i)
        except:
            pass  
  
        '''-------------- remove Dag objects from the list'''
        '''-------------- equivalent of MEL stringArrayRemove($temp_selectedItems, $dagObjects); ''' 
        temp_objects = dagObjects
        for i in temp_selectedItems:
            try:
                temp_objects.remove(i)
            except:
                pass     
        cmds.editRenderLayerGlobals(currentRenderLayer=renderLayer, enableAutoAdjustments=True)
  
        '''  list of materials on which 'material opacity' will be over-ridden'''
        materialList = []

        for item in temp_objects:
            '''
            if cmds.objExists(item + ".primaryVisibility"):
                cmds.editRenderLayerAdjustment((item + ".primaryVisibility"), layer=renderLayer)
                cmds.setAttr((item + ".primaryVisibility"), 0)
            if cmds.objExists(item + ".miTransparencyCast"):
                cmds.editRenderLayerAdjustment((item + ".miTransparencyCast"), layer=renderLayer)
                cmds.setAttr((item + ".miTransparencyCast"), 0)
            ''' 
            try:
                shaderGroups = cmds.listSets(object=(item), type=1, ets=1)
                materials = cmds.listConnections((shaderGroups[0] + ".surfaceShader"), destination=False, source=True)
                if not (materials[0] in materialList):
                    materialList.append(materials[0])
            except:
                pass
          
        ''' removing materials of Selected object from material list which are to be rendered '''        
        for item in temp_selectedItems:
            try:
                shaderGroups = cmds.listSets(object=(item), type=1, ets=1)
                materials = cmds.listConnections((shaderGroups[0] + ".surfaceShader"), destination=False, source=True)
                if (materials[0] in materialList):
                    materialList.remove(materials[0]) 
            except:
                pass          
        
        print("Materials :")
        for material in materialList:
            print(material)
            try:                
                cmds.editRenderLayerAdjustment((material + ".matteOpacityMode"), layer=renderLayer)
                #cmds.editRenderLayerAdjustment((material + ".color"), layer=renderLayer)

            except:
                reportError.reportError(str(sys.exc_info()).replace(",", "-") + "Couldn't override : " + material , inspect.stack())
            try:
                cmds.setAttr((material + ".matteOpacityMode"), 0)
                
            except:
                reportError.reportError("Couldn't set to Black Hole : " + material , inspect.stack())
                #print "Opacity could not be adjusted for : " + item
        
        return renderLayer
    
    
    
    def createObjectsInRenderLayer(self, selectedItems, mode):
        ''' This function collects all the passed objects, its parents & children and camera 
            and puts it in a Render Layer.
        '''
        print("createObjectsInRenderLayer")
        dagObjects = cmds.ls(dag=True, l=True) 
        
        ''' Delete existing Render Layers from the scene '''
        try:
            existingRenderLayers = cmds.ls("tempRenderLayer*")
            for renderLayer in existingRenderLayers :
                try:
                    cmds.delete(renderLayer)
                except:
                    pass
        except:
            pass 
            '''no render layer present'''
        renderLayer = cmds.createRenderLayer(dagObjects, name="tempRenderLayer", number=1, noRecurse=True)
        
        temp_selectedItems = []

        ''' if selectedItem is an Array '''
        if isinstance(selectedItems, (list, tuple)):
            for item in selectedItems:
                temp_selectedItems.append(item)
                temp_selectedItems.append(cmds.listRelatives(item, allDescendents=True, fullPath=True))
                temp_selectedItems.append(cmds.listRelatives(item, allParents=True, fullPath=True))       
        else:
            temp_selectedItems.append(selectedItems)
            try:
                for i in cmds.listRelatives(selectedItems, allDescendents=True, fullPath=True):
                    temp_selectedItems.append(i)
            except:
                pass
            try:    
                for i in cmds.listRelatives(selectedItems, allParents=True, fullPath=True):
                    temp_selectedItems.append(i)
            except:
                pass
       
        camera = self.getRenderCamera()
        
        
        try: 
            for i in cmds.listRelatives(camera, allDescendents=True, fullPath=True):
                temp_selectedItems.append(i)
        except:
            pass  
  
        
        '''-------------- remove Dag objects from the list'''
        '''-------------- equivalent of MEL stringArrayRemove($temp_selectedItems, $dagObjects); ''' 
        temp_objects = dagObjects
        for i in temp_selectedItems:
            try:
                temp_objects.remove(i)
            except:
                pass
                    
        cmds.editRenderLayerGlobals(currentRenderLayer=renderLayer, enableAutoAdjustments=True)
        
        
        if (int(mode) == 1) and (cmds.objExists("|parallax_background1")):
            matte = self.creatMatteMaterial()
            middleGround = cmds.listRelatives("|parallax_background1", allDescendents=True, fullPath=True)
            '''
            putting same command in try and except bcz in some cases Maya fails to execute command for the first time and it runs fine second time

            '''
            try:
                cmds.sets("|parallax_background1", edit=True, noWarnings=True, forceElement=matte)
            except:
                reportError.reportError(str(sys.exc_info()).replace(",", "-") + "cmds.sets(\"|parallax_background1\", edit=True, noWarnings=True, forceElement=matte)" , inspect.stack())
                try:
                    cmds.sets("|parallax_background1", edit=True, noWarnings=True, forceElement=matte)
                except:
                    # if Maya does not apply Matte material on the meshes, skip those meshes and keep on proceeding.           
                    cmds.select("parallax_background1", hierarchy=True)
                    items = cmds.ls(sl=True)         
                    for item in items:
                        try:
                            cmds.sets(item, edit=True, noWarnings=True, forceElement=matte)
                        except:
                            print "Can not apply Matte Material to :" + item
                            pass
                    
            for i in middleGround:
                try:
                    temp_objects.remove(i)
                except:
                    reportError.reportError("Not Removed :" + i , inspect.stack())
     
            
        '''  list of materials on which 'material opacity' will be over-ridden'''
        materialList = []

        for item in temp_objects:
            if cmds.objExists(item + ".primaryVisibility"):
                cmds.editRenderLayerAdjustment((item + ".primaryVisibility"), layer=renderLayer)
                cmds.setAttr((item + ".primaryVisibility"), 0)
            if cmds.objExists(item + ".miTransparencyCast"):
                cmds.editRenderLayerAdjustment((item + ".miTransparencyCast"), layer=renderLayer)
                cmds.setAttr((item + ".miTransparencyCast"), 0) 
            try:
                shaderGroups = cmds.listSets(object=(item), type=1, ets=1)
                materials = cmds.listConnections((shaderGroups[0] + ".surfaceShader"), destination=False, source=True)
                if not (materials[0] in materialList):
                    materialList.append(materials[0])
            except:
                pass
            
        ''' removing materials of Selected object from material list which are to be rendered '''
        for item in temp_selectedItems:
            try:
                shaderGroups = cmds.listSets(object=(item), type=1, ets=1)
                materials = cmds.listConnections((shaderGroups[0] + ".surfaceShader"), destination=False, source=True)
                if (materials[0] in materialList):
                    materialList.remove(materials[0]) 
            except:
                pass          
        
        for material in materialList:
            try:                
                cmds.editRenderLayerAdjustment((materials[0] + ".matteOpacityMode"), layer=renderLayer)
                cmds.setAttr((materials[0] + ".matteOpacityMode"), 0)
            except:
                pass
                #print "Opacity could not be adjusted for : " + item
 
        return renderLayer
    
    
    

    def removeObjects(self):
        indexes = self.objects_listWidget.selectedIndexes()
        objects = []
        for index in indexes:
            item = self.objects_listWidget.item(index.row()).text()
            objects.append(item.replace(" (missing from scene)", ""))
        xmlFile = str(self.assetFolderPath_lineEdit.text()).rstrip("/") + "/" + fileInfo['fileName'] + ".xml"
        print(xmlFile)
        comment = "Removing missing object information."
        AlienbrainMaya.checkOutFile(xmlFile, comment=comment)
        self.removeObjectsFromXML(xmlFile, objects)
        print("-------------------------------------")
        print("Checking in Xml File : ")
        AlienbrainMaya.checkInFile(xmlFile, comment=comment)
        print("-------------------------------------")
        self.refreshObjectList()
  
  
  
  
    ''' 
    -----------------------------------------------------------------------------------------------------------
          HEIGHT MAP FUNCTIONS 
    -----------------------------------------------------------------------------------------------------------   
    ''' 
        
        
         
    def addHeightMapObject(self):
        allIndexes = []
        allItems = []
        for i in range(0, int(self.heightMapObjects_listWidget.count())):
            allItems.append(str(self.heightMapObjects_listWidget.item(i).text()))      
          
        selected = cmds.ls(selection=True)
        for each in selected:
            try:
                cmds.addAttr(each, longName="heightmesh")
                print ("Adding " + each + " from height mesh.\n")
            except:
                try: 
                    if cmds.objExists(each + ".heightmesh"):
                      print(" Height Mesh attribute already exists ")  
                except:
                    reportError.reportError("Couldn't add height mesh attribute" , inspect.stack())           
            if each not in allItems:
                self.heightMapObjects_listWidget.addItem(each)

        
        
    def removeHeightMapOject(self):
        for SelectedItem in self.heightMapObjects_listWidget.selectedItems():
            self.heightMapObjects_listWidget.takeItem(self.heightMapObjects_listWidget.row(SelectedItem))
    
    def updateDensity(self):
        print("Value : ")
        print(self.horizontalSlider_qslider.value())
        #self.horizontalSlider_qslider.
    
    def paintHeightMapMesh(self, colorRgbaValue=(1.0, 1.0, 1.0, 1.0)):
        cmds.PaintVertexColorTool()
        cmds.setToolTo("artAttrColorPerVertexContext")
        cmds.artAttrPaintVertexCtx("artAttrColorPerVertexContext", e=True, selectedattroper="absolute", paintRGBA=True, colorRGBAValue=colorRgbaValue, opacity=1)   
        
        
    def updateHeightMapMesh(self):
        meshes = []
        for i in range(0, int(self.heightMapObjects_listWidget.count())):
            item = str(self.heightMapObjects_listWidget.item(i).text())
            transform = cmds.ls(item, type="transform")
            #if cmds.objExists(transform[0] + ".heightmesh"):
            print(transform[0])
            meshes.append(transform[0])
        print(meshes)   
        if len(meshes) :
            density = int(self.horizontalSlider_qslider.value())
            print("Density")
            print(density)
            #if cmds.objExists ("|MetaplaceHeightData"):
            #   cmds.delete("|MetaplaceHeightData")
            HeightMesh.heightMeshGenerate(density, geo=meshes)
    def updateHeightMapXml(self):
        
        fileInfo = readFileInfo()
        xmlFile = fileInfo['fileFullPath']
        xmlFile = xmlFile.replace(("." + fileInfo['fileExt']), ".xml").replace("maya/scenes", "renders")
        
        
        ''' checking if Render Camera lies with in Height Map bounding box 
            if yes then don't generate Heightmap data (Metaplace has a bug)        
        '''
        bbox = cmds.exactWorldBoundingBox('MetaplaceHeightData', ignoreInvisible=True)
        tx = cmds.getAttr(renderCamera + '.translateX')
        ty = cmds.getAttr(renderCamera + '.translateY')
        tz = cmds.getAttr(renderCamera + '.translateZ')
        if  (tx > bbox[0] and tx < bbox[3]) and (ty > bbox[1] and ty < bbox[4]) and (tz > bbox[2] and tz < bbox[5]):
            error("Render Camera is in HeightMap limits")
        else:
            try:
                AlienbrainMaya.checkOutFile(xmlFile, comment='Adding Height Map data - using Render Tool')
                result = exportHeightXML.generateCode(xmlFile, int(str(self.horizontalSlider_qslider.value())))  
                if result:
                    print(result)
                if self.checkInHeightMapXml_checkBox.isChecked() :
                    try:
                        ''' this parsing is to check if recently written HeightMap data is good or not '''
                        ''' if parsing fails, xml file will not be checked-in                          '''
                        parse(xmlFile).getroot()
                        print("-------------------------------------")
                        print("Checking in Xml File : ")
                        print AlienbrainMaya.checkInFile(xmlFile, comment='Adding Height Map data - using Render Tool')
                        print("-------------------------------------")
                    except:
                        reportError.reportError("Corrupted data on your XML, contact Technical Artist" , inspect.stack())
                        error("Corrupted data on your XML, contact Technical Artist")
            except:
                print(sys.exc_info())
                print("Could not generate Heightmap XML data")

        '''
        allIndexes = []
        allItems = []
        
        for i in range(0, int(self.heightMapObjects_listWidget.count())):
            self.heightMapObjects_listWidget.setCurrentRow(i)
            allIndexes.append(self.heightMapObjects_listWidget.selectedIndexes())    
        for index in allIndexes:
            allItems.append(str(self.heightMapObjects_listWidget.item(index[0].row()).text()))   
        
        
        
        selected = cmds.ls(selection=True, long=True)
        for each in selected:
            if cmds .objExists(each + '.heightmesh'):
                cmds.deleteAttr(each + '.heightmesh')
                print ("Removing " + each + " from height mesh.\n")
            if each in allItems:
                self.heightMapObjects_listWidget.takeItem(each)
            
        indexes = self.heightMapObjects_listWidget.selectedIndexes()
        for index in indexes:
            print(index)
            print(str(self.heightMapObjects_listWidget.item(index[0].row()).text()))
            #self.heightMapObjects_listWidget.removeItemWidget(str(self.heightMapObjects_listWidget.item(index[0].row()).text()))
            #item = str(self.parallaxImages_listWidget.item(index.row()).text())
        '''   
        
    ''' 
    -----------------------------------------------------------------------------------------------------------
          RENDER FUNCTIONS 
    -----------------------------------------------------------------------------------------------------------   
    ''' 
    def heightMapClampOff(self):
        try:
            connections = cmds.listConnections("MetaplaceHeightDataShape", destination=False, source=True)
            for item in connections:
                if "polyColorPerVertex" in item:
                    try:
                        cmds.setAttr(item + ".clamped", 0)
                    except:
                        pass
        except:
            pass

   
    def doRender(self, mode):   
        self.heightMapClampOff()

        mel.eval("RenderViewWindow;")
        try:
            mel.eval("setTestResolutionVar(1);")
        except:
            pass 
        renderPanel = ""
        renderPanels = cmds.getPanel(scriptType="renderWindowPanel")
        if len(renderPanels) == 0:
            renderPanel = cmds.scriptedPanel(type="renderWindowPanel", unParent=True)
            cmds.scriptedPanel(renderPanel, e=True, label=("interToUI " + renderPanel))
        else:
            renderPanel = renderPanels[0]
        cam = self.getRenderCamera()
        cmds.renderWindowEditor(renderPanel, e=True, currentCamera=cam)
        if int(mode) == 0:
            mel.eval("renderWindowRender \"\" " + renderPanel)
        else:
            mel.eval("renderWindowRenderRegion " + renderPanel)
        cmds.editRenderLayerGlobals(currentRenderLayer="defaultRenderLayer")
                

    '''  Not used any more  
    def makeScrollerImage(self, filePath):
        print "make Scroller Image ::::::"
        path = filePath + "/asset/"
        layers = self.getParallaxLayers()
        newPath = path + "layer"
        fileInfo = readFileInfo(filePath)
        print filePath
        print fileInfo
        
        pName = fileInfo['fileName'][12:len(fileInfo['fileName'])]
        for i in layers:            
            lName = i[9] + i[19:len(i)]
            print pName
            print lName
            
    
    proc makeScrollerImage(string $filePath)
    {
        string $path = dirname($filePath) + "/assets/";
        string $layers[] = getParallaxLayers();
        // print $layers;
        string $newPath = $path + "layer";
        for($i=0; $i < size($layers); $i + +)
        {
            string $pName = substring(basenameEx($filePath), 13, size(basenameEx($filePath)));
            string $lName = substring($layers[$i], 10, 10) + substring($layers[$i], 20, size($layers[$i]));
            // print($pName + "\t" + $lName + "\n");
            if($pName == $lName)
                $newPath += (size($layers) - $i - 1) + ".png";
        }
        if(endsWith($newPath, ".png"))
        {
            if(`file - q - ex $path` == 0)
                sysFile - md $path;
            renderWindowEditor - e - wi ($newPath) renderView;
        }
        // print($newPath + "\n");
    }   
    '''
 
    def updateRoomXML(self):
        global gRoomSize  
        fileInfo = readFileInfo()
        saveFile = str(self.assetFolderPath_lineEdit.text()).rstrip("/") + "/" + fileInfo['fileName']
        pos = cmds.xform(renderCamera, q=True, worldSpace=True, translation=True)
        rot = cmds.xform(renderCamera, q=True, worldSpace=True, rotation=True)
        print "\n\n\nRotation : " + str(rot)
        for i in range(0, len(rot) - 1):
            if(int(rot[i]) < 0):
                rot[i] = rot[i] + 360
                print rot[i]
        focalLength = cmds.getAttr(renderCamera + ".focalLength") 
        aperture = [float(cmds.getAttr(renderCamera + ".hfa")), float(cmds.getAttr(renderCamera + ".vfa"))] 
        self.processCameraData(saveFile, gRoomSize, pos, (rot[1], rot[0], rot[2]), focalLength, aperture)

    def  renderSelectedParallaxLayer(self, layer=""):
        ''' This function renders and saves the rendered image of selected Parallax layer objects.'''
        if layer:
                self.checkOutXML("checkOut", "Rendering single parallax layer: " + layer)   
                self.renderParallaxLayer(layer, forceOverwrite=1)
                print("Checking in Xml File : ")
                self.checkOutXML("checkIn", "Rendering single parallax layer: " + layer)            
        else:
            indexes = self.parallaxImages_listWidget.selectedIndexes()
            for index in indexes:
                item = str(self.parallaxImages_listWidget.item(index.row()).text())
                self.checkOutXML("checkOut", "Rendering single parallax layer: " + item)   
                self.renderParallaxLayer(item)
                print("Checking in Xml File : ")
                self.checkOutXML("checkIn", "Rendering single parallax layer: " + item)
             
    def renderAllParallaxLayers(self):
        self.checkOutXML("checkOut", "Rendering all parallax layers")
        indexes = []
        for i in range(0, int(self.parallaxImages_listWidget.count())):
            self.parallaxImages_listWidget.setCurrentRow(i)
            indexes.append(self.parallaxImages_listWidget.selectedIndexes())
        counter = 0
        for index in indexes:
            item = str(self.parallaxImages_listWidget.item(index[0].row()).text()) 
            self.parallaxImages_listWidget.setCurrentRow(counter)
            counter += 1
            self.renderParallaxLayer(item)
        print("Checking in Xml File : ")
        self.checkOutXML("checkIn", "Render all parallax layers")

    def checkOutXML(self, operation, comment):
        exportPath = str(self.assetFolderPath_lineEdit.text())
        exportPath = exportPath.rstrip("/")
        fileInfo = readFileInfo()
        saveXML = exportPath + "/" + fileInfo['fileName'] + ".xml"
        result = ""
        if(operation.lower() == "checkout"):
            result = AlienbrainMaya.checkOutFile(saveXML, comment=comment, forceOverwrite=0, co_failed=1, co_mult=2, multipleCheckOut=1)
            if result == [u'1'] : 
                try:
                    fileAttribute = os.stat(saveXML)[0]
                    if fileAttribute == 33060:
                        reportError.reportError("Alienbrain Inconsistency " + saveXML + " : checked-out but still read-only on the drive." , inspect.stack())
                        print("Alienbrain Inconsistency " + saveXML + " : checked-out but still read-only on the drive.")
                except:
                    pass
            if "Path not managed " in result:
                reportError.reportError("Alienbrain Inconsistency " + saveXML + " : file mappinng fail." , inspect.stack())
                print("Alienbrain Inconsistency " + saveXML + " : file mappinng fail.")
                
        elif(operation.lower() == "checkin"):
            print("-------------------------------------")
            print("Checking in Xml File : ")
            result = AlienbrainMaya.checkInFile(saveXML, comment=comment)
            print result
            print("-------------------------------------")
            if not result:
                reportError.reportError("Alienbrain Inconsistency " + saveXML + " : couldn't not be checked-in." , inspect.stack())
                print("Alienbrain Inconsistency " + saveXML + " : couldn't not be checked-in.")
        return result
        
    
    def renderParallaxLayer(self, layer, forceOverwrite=0):
        self.resetOverscanHVOffset()
        global gRoomSize
        fileInfo = readFileInfo()
        if (fileInfo['fileFullPath'] == ""):
            error("Scene must be saved before rendering.");
        layerVisibility = []
        indexes = self.parallaxImages_listWidget.selectedIndexes()
        for index in indexes:
            item = str(self.parallaxImages_listWidget.item(index.row()).text())
            layerVisibility.append(cmds.getAttr(item + "_preview.visibility"))
            cmds.setAttr(item + "_preview.visibility", 0)


        if (cmds.objExists(layer)):
            self.previewParallax_checkBox.setEnabled(False)
            cmds.select(layer, r=True)
            self.setRenderSize(layer)
            renderLayer = self.createObjectsInRenderLayer(layer, 0)
            filmOffset = []
            filmOffset.append(cmds.getAttr(renderCamera + "Shape.horizontalFilmOffset"))
            filmOffset.append(cmds.getAttr(renderCamera + "Shape.verticalFilmOffset"))
            cmds.setAttr(renderCamera + "Shape.horizontalFilmOffset", 0)
            cmds.setAttr(renderCamera + "Shape.verticalFilmOffset", 0)
            self.doRender(0)
            try:
                pass
                #cmds.delete(renderLayer)
            except:
                reportError.reportError("render layer might not be deleted." , inspect.stack())
            fileInfo = readFileInfo()
            print("File Extension : " + fileExt)
            saveFile = str(self.assetFolderPath_lineEdit.text()).rstrip("/") + "/" + fileInfo['fileName'] + "_" + layer[9] + layer[len(layer) - 1] + "." + fileExt
            cmds.setAttr("defaultRenderGlobals.imageFormat", 32)
            if not os.path.exists(saveFile):
                createFile = open(saveFile, 'w')
                createFile.close()
 
            ''' Check if file already exists in the server 
                If it exists check it out
            '''            
            #if AlienbrainMaya.itemExists(saveFile):
            if AlienbrainMaya.getVersionInfo(saveFile):
                AlienbrainMaya.checkOutFile(saveFile, forceOverwrite, "Automatic check-out from Render Tools: Rendering Parallax Image")
            else:
                pass
            cmds.renderWindowEditor("renderView", writeImage=saveFile, e=True) 
    
            ''' Not used any more  
            if self.createParallaxFolderCheckBox.isChecked():
                self.makeScrollerImage(saveFile)
            '''
            self.updateRoomXML()
            self.processParallaxImage(saveFile)
            if self.checkInRenderedImage_checkBox.isChecked or forceOverwrite:
                AlienbrainMaya.checkInFile(saveFile, "Automatic check-out from Render Tools: Rendering Parallax Image")
                print("ForceCheckIn :" + saveFile)

            self.lockRenderGlobals(0)
            multiplier = int(self.objectRenderSize_doubleSpinBox.value())
            try:
                cmds.setAttr("defaultResolution.width", gRoomSize[0] * multiplier)
                cmds.setAttr("defaultResolution.height", gRoomSize[1] * multiplier)
                cmds.setAttr("defaultResolution.deviceAspectRatio", (gRoomSize[0] / float(gRoomSize[1])))
            except:
                reportError.reportError("Could not set defaultResolution properties" , inspect.stack())
            try:
                cmds.setAttr(renderCamera + "Shape.horizontalFilmOffset", filmOffset[0])
                cmds.setAttr(renderCamera + "Shape.verticalFilmOffset", filmOffset[1])
                cmds.setAttr(renderCamera + "Shape.preScale", 1)
            except:
                reportError.reportError("Could not set Render Camera properties" , inspect.stack())
        counter = 0
        for index in indexes:
            item = str(self.parallaxImages_listWidget.item(index.row()).text())
            layerVisibility.append(cmds.getAttr(item + "_preview.visibility"))
            cmds.setAttr(item + "_preview.visibility", layerVisibility[counter])
            counter += 1

    def saveRenderImage(self):
        
        renderPanel = ""
        '''
        if len(renderPanels) == 0:
            renderPanel = cmds.scriptedPanel(type="renderWindowPanel", unParent=True)
            cmds.scriptedPanel(renderPanel, e=True, label=("interToUI " + renderPanel))
        else:
            renderPanel = renderPanels[0]
        '''
        fileInfo = readFileInfo()
        indexes = self.parallaxImages_listWidget.selectedIndexes()
        if (len(indexes) > 1 or len(indexes) < 1):
            error("Select single parallax layer to Save the image.")
        layer = ""
        for index in indexes:
            layer = str(self.parallaxImages_listWidget.item(index.row()).text())
            #self.checkOutXML("checkOut", "Rendering single parallax layer: " + item)   
            #self.renderParallaxLayer(item)
            #self.checkOutXML("checkIn", "Rendering single parallax layer: " + item)
        saveFile = str(self.assetFolderPath_lineEdit.text()).rstrip("/") + "/" + fileInfo['fileName'] + "_" + layer[9] + layer[len(layer) - 1] + "." + fileExt
        try:
            cmds.renderWindowEditor(cmds.getPanel(scriptType="renderWindowPanel")[0], e=True, writeImage=saveFile)
        except:
            reportError.reportError("Could not save" , inspect.stack())
        
        '''
        import maya.OpenMaya as api
        import maya.OpenMayaUI as apiUI
        
        #Grab the last active 3d viewport
        view = apiUI.M3dView.active3dView()
        try:
            view = renderPanel
        except:
            #view = apiUI.MRenderView.
            print sys.exc_info()
        #read the color buffer from the view, and save the MImage to disk
        image = api.MImage()
        view.readColorBuffer(image, True)
        #image.writeToFile('C:/test.jpg', 'jpg')
        saveFile = str(self.assetFolderPath_lineEdit.text()).rstrip("/") + "/" + fileInfo['fileName'] + "_" + layer[9] + layer[len(layer) - 1] + "_temp" + ".png"
        image.writeToFile(saveFile, 'png')
        '''
    def setRenderSize(self, layer):
        global gRoomSize
        multiplier = int(self.objectRenderSize_doubleSpinBox.value())
        renderSize = self.getLayerSize(layer)
        print("gRoomSize : ")
        print(gRoomSize[0])
        print(gRoomSize[1])
        print("RenderSize")
        print(renderSize[0])
        print(renderSize[1])
        ratio = 1.0
        '''  check if gRoomSize is bigger than renderSize      '''
        ''' 
            if gRoomSize > RenderSize
                ratio = max ratio
            else
                ratio = min ratio
        '''         
        if (gRoomSize[0] <= renderSize[0]) and (gRoomSize[1] <= renderSize[1]):
            ratio = max(renderSize[0] / gRoomSize[0], renderSize[1] / gRoomSize[1])
        else:
            ratio = min(renderSize[0] / gRoomSize[0], renderSize[1] / gRoomSize[1])    
        '''   
            
            ratio = max(float(renderSize[0]) / float(gRoomSize[0]), float(renderSize[1]) / float(gRoomSize[1]))
        else:
            ratio = min(float(renderSize[0]) / float(gRoomSize[0]), float(renderSize[1]) / float(gRoomSize[1]))       
        '''
        
        cmds.setAttr("defaultRenderGlobals.left", 0)
        cmds.setAttr("defaultRenderGlobals.rght", renderSize[0] - 1)
        cmds.setAttr("defaultRenderGlobals.bot", 0)
        cmds.setAttr("defaultRenderGlobals.top", renderSize[1] - 1);
        print(cmds.getAttr("renderCameraShape.preScale"))
        cmds.setAttr("renderCameraShape.preScale", (float(1) / float(ratio)))
        print(cmds.getAttr("renderCameraShape.preScale"))
        print("Setting resolution to: " + str(renderSize[0]) + " " + str(renderSize[1]) + "\n");
        self.lockRenderGlobals(0);
        
        cmds.setAttr("defaultResolution.width", renderSize[0] * multiplier)
        cmds.setAttr("defaultResolution.height", renderSize[1] * multiplier)
        cmds.setAttr("defaultResolution.deviceAspectRatio", renderSize[0] / float(renderSize[1]))
        


    def getLayerSize(self, layer):
        global gRoomSize
        size = [0.0, 0.0]
        
        if cmds.objExists(layer + "_preview"):
            shaderGroups = cmds.listSets(object=(layer + "_preview"), type=1, ets=1)
            materials = cmds.listConnections((shaderGroups[0] + ".surfaceShader"), destination=False, source=True)
            fileNode = cmds.listConnections((materials[0] + ".color"), destination=False, source=True)
            textureFile = cmds.getAttr(fileNode[0] + ".fileTextureName")
            ''' check if image file exists on drive '''
            if os.path.exists(cmds.getAttr(fileNode[0] + ".fileTextureName")):
                size = cmds.getAttr(fileNode[0] + ".outSize")
                #gRoomSize = [int(size[0][0]), int(size[0][1])]      
            else:
                cmds.select(fileNode[0])
                error("File does not exists : " + cmds.getAttr(fileNode[0] + ".fileTextureName") + " used in " + fileNode[0])
        return size[0]

    ''' 
    -----------------------------------------------------------------------------------------------------------
          EXPORT TO METAPLACE FUNCTIONS 
    -----------------------------------------------------------------------------------------------------------   
    '''   

    def roomAssetCopy(self, xmlFile, ajpg=1):
        print("roomAssetCopy") 
        self.exportToMetaplace_progressBar.setValue(0)        
        moveList = []
        unprocessedLayers = []
        timestampFolder = datetime.datetime.today()


        #Read the xml file's path (dirName) and save it in a variable.
        oldDirectory = (os.path.dirname(xmlFile) + "/")
        oldDirectory = oldDirectory.replace("\\", "/")
        baseDirectory = oldDirectory[21:]
        xmlBaseExt = os.path.basename(xmlFile)
        removeXmlExt = xmlBaseExt.split ('.')
        xmlBase = removeXmlExt[0]
        self.exportToMetaplace_status.setText("Processing ...")
        self.exportToMetaplace_progressBar.setValue(10)

        #from xml file, read unprocessed Layer paths and put them in a list
        unprocessedLayers.append(xmlFile)

        world = eT.parse(xmlFile).getroot()
        parallaxElem = world.find(".//parallax")
        objectElem = world.find(".//objects")
        if not parallaxElem == None:       
            for each in parallaxElem:
                if each.tag == "layer_unprocessed":
                    imagePath = each.text
                    unprocessedLayers.append(imagePath)
            #self.exportToMetaplace_progressBar.setValue(20)
        if not objectElem == None:
            for each in objectElem:
                for eachObj in each:                        
                    if eachObj.tag == "path":
                        imagePath = eachObj.text
                        unprocessedLayers.append(imagePath)
            #self.exportToMetaplace_progressBar.setValue(25)           


        #Create a folder called C:\Temp\renders\ *(baseName of xml file)
        if not os.path.exists ('C:/Temp/renders/' + xmlBase):
            os.makedirs ('C:/Temp/renders/' + xmlBase)
        #self.exportToMetaplace_progressBar.setValue(30)

        #Copy folders in the list to the new folder.
        for eachFile in unprocessedLayers:
            oldBase = os.path.basename(eachFile)
            newPath = ('C:/Temp/renders/' + xmlBase + '/' + oldBase)
            moveList.append(newPath)
            copyingList = ""
        self.exportToMetaplace_status.setText("Optimizing Layers ...")
        self.exportToMetaplace_status.text()

        try:  
            copyingList = zip(unprocessedLayers, moveList)
        except:
            reportError.reportError(str(sys.exc_info()).replace(",", "-") + " : can not run zip function" , inspect.stack())
        for each in copyingList:
            a, b = each
            a = a.replace("\\", "/")
            b = b.replace("\\", "/")
            if os.path.isfile(a):
                try:
                    shutil.copy(a, b)
                except:
                    try:
                        summary = subprocess.Popen("del " + b.replace("/", "\\") + " /f", shell=True, stdout=subprocess.PIPE)
                        out, err = summary.communicate()
                    except:
                        reportError.reportError("could not delete : " + b + "while exporting to Metaplace" , inspect.stack())
                        print "could not delete :" + b.replace("/", "\\")
                    shutil.copy(a, b)
                    #reportError.reportError("could not copy files")
        
        for movedFile in moveList:
            if not os.access(movedFile, os.W_OK): 
                os.chmod(movedFile, stat.S_IWRITE) 
        self.exportToMetaplace_progressBar.setValue(int(self.exportToMetaplace_progressBar.value()) + 100 - (int(self.exportToMetaplace_progressBar.value()) / 7))

        
        for newXml in [newCheck for newCheck in moveList if newCheck.endswith(".xml")]:
            #Edit the xml to point to the new temp images
            world = eT.parse(newXml).getroot()
            parallaxElem = world.find(".//parallax")
            pLayerPaths = []
            if parallaxElem != None:
                for each in parallaxElem:
                    if each.tag == "layer_unprocessed":
                        oldULPath = each.text
                        fileName = os.path.basename(oldULPath)
                        newULPath = ('C:/Temp/renders/' + xmlBase + '/' + fileName)
                        pLayerPaths.append(newULPath)
                        each.text = newULPath
                
                # Crop hidden pixels from Parallax Images
                step = 5
                ac = 253 
                pLayerPaths = parallaxOptimize.layerSort(pLayerPaths)
                totalLayers = len(pLayerPaths)
                addToCounter = (float(20) / float(totalLayers)) / 2
                #print pLayerPaths 
                #try:
                if self.layerOptimization_checkBox.isChecked():
                    for i in range(1, len(pLayerPaths)):
                        print(pLayerPaths[i])
                        #n = parallaxOptimize.optimizeImage(pLayerPaths[0], pLayerPaths[i], step, ac)
                        twrv = []
                        twrv = ThreadWithReturnValue(target=parallaxOptimize.optimizeImage, args=(pLayerPaths[0], pLayerPaths[i], step, ac,))
                        twrv.start()
                        print twrv.join()                        
                        
                        for j in range(1, i):
                            twrv = ThreadWithReturnValue(target=parallaxOptimize.optimizeImage, args=(pLayerPaths[j], pLayerPaths[i], step, ac, self.exportToMetaplace_progressBar, self.exportToMetaplace_status))
                            twrv.start()
                            print twrv.join()   # prints foo
                            #n = parallaxOptimize.optimizeImage(pLayerPaths[j], pLayerPaths[i], step, ac, self.exportToMetaplace_progressBar, self.exportToMetaplace_status)
                            self.exportToMetaplace_progressBar.setValue(int(self.exportToMetaplace_progressBar.value()) + addToCounter)
                #except:
                #    reportError.reportError(str(sys.exc_info()).replace(",", "-") , inspect.stack())
                try:
                    for layer in pLayerPaths:
                        if os.path.exists (layer.replace(".", "_optimized.")):
                            print layer + " ............... "           
                            os.remove(layer)
                            print("os.rename(" + layer.replace(".", "_optimized.") + ", " + layer + ")")
                            os.rename(layer.replace(".", "_optimized."), layer)
                except:
                    reportError.reportError(str(sys.exc_info()).replace(",", "-") , inspect.stack())

            objectElem = world.find(".//objects")
            if objectElem != None:
                ''' counter for progress bar  '''
                totalObjects = len(objectElem)
                addToCounter = float(20) / float(totalObjects)

                for each in objectElem:
                    for eachObj in each:                        
                        if eachObj.tag == "path":
                            oldULPath = eachObj.text
                            fileName = os.path.basename(oldULPath)
                            print "File Name:" + fileName
                            newULPath = ('C:/Temp/renders/' + xmlBase + '/' + fileName)
                            eachObj.text = newULPath 
                            self.exportToMetaplace_progressBar.setValue(int(self.exportToMetaplace_progressBar.value()) + addToCounter)

                #self.exportToMetaplace_progressBar.setValue(int(self.exportToMetaplace_progressBar.value()) + addToCounter)         

            self.indent(world)
            tree = eT.ElementTree(world)
            tree.write(newXml)

            #Send the new xml file to the Chopper.       
            #rts.processXML(newXml, ajpg=0)
            rts.processXML(newXml, ajpg=ajpg, jpgQuality=compression, progressBar=self.exportToMetaplace_progressBar, progressLabel=self.exportToMetaplace_status)
            xmlChopped = newXml
                #parallaxOptimize.
            self.exportToMetaplace_progressBar.setValue(int(self.exportToMetaplace_progressBar.value()) + 100 - (int(self.exportToMetaplace_progressBar.value()) / 4))    
            #Create a folder in Y:\\ms*_assets\*(dirName)\* (timestamp variable written year_month_date)
            timestampStringLong = str(timestampFolder)
            timestampString = timestampStringLong[:10]
            yPath = (metaplaceExportPath + baseDirectory + timestampString + '/')
            if not os.path.exists (yPath):
                os.makedirs (yPath)
            self.exportToMetaplace_progressBar.setValue(int(self.exportToMetaplace_progressBar.value()) + 100 - (int(self.exportToMetaplace_progressBar.value()) / 3))  
            #Copy xml file from the C: folder to the Y: folder.
            xmlBasename = os.path.basename(xmlChopped)
            finalXml = yPath + xmlBasename
            shutil.copy (xmlChopped, finalXml)
            self.exportToMetaplace_progressBar.setValue(int(self.exportToMetaplace_progressBar.value()) + 100 - (int(self.exportToMetaplace_progressBar.value()) / 2))  
            #Run xmlMover on that xml file.
            self.exportToMetaplace_status.setText("Deploying to Y Drive ...")
            xmlMover.xmlMover(finalXml)
            #self.exportToMetaplace_progressBar.setValue(90)
            #Edit xml file to change all Y:\\ to http://dnhdevsb01.wdig.com/  and make sure that all slashes in the xml are /.
            f = open(finalXml, 'r')
            contents = f.read()
            f.close()
            contents = contents.replace("Y://", "http://dnhdevsb01.wdig.com/")
            f = open(finalXml, 'w')
            f.write(contents)
            f.close()
            print "XML BASE :" + xmlBase

            metaplaceExportVersionControl = "Z:/ThemePark/metaplaceExport"
            metaplaceExportVersionControl = metaplaceExportVersionControl.rstrip("/") + "/"
            print "Version Control checkbox"
            print self.versionControl_checkBox.isChecked()
            if self.versionControl_checkBox.isChecked() == True:
                print"Version Control"
                try:
                    if os.path.exists(metaplaceExportVersionControl + xmlBase + "/"):
                        try:
                            AlienbrainMaya.getLatest(metaplaceExportVersionControl + xmlBase, force=True)
                        except:
                            reportError.reportError("Couldn't getlatest for version control on :" + metaplaceExportVersionControl + xmlBase + " " + str(sys.exc_info()).replace(",", "-") , inspect.stack())
                        try:
                            AlienbrainMaya.checkOutFile(metaplaceExportVersionControl + xmlBase, forceOverwrite=1, multipleCheckOut=1)
                        except:
                            reportError.reportError("Could not check out " + metaplaceExportVersionControl + xmlBase + "/" + "  " + str(sys.exc_info()).replace(",", "-") , inspect.stack())
                        
                        try:
                            shutil.rmtree(metaplaceExportVersionControl + xmlBase + "/")
                        except:
                            reportError.reportError("Could not delete " + metaplaceExportVersionControl + xmlBase + "/" + "  " + str(sys.exc_info()).replace(",", "-") , inspect.stack())

                    try:
                        shutil.copytree('C:/Temp/renders/' + xmlBase + "/", metaplaceExportVersionControl + xmlBase + "/")
                    except:
                        reportError.reportError("Could not copy file from \"C:/Temp/renders\" to " + metaplaceExportVersionControl + "  " + str(sys.exc_info()).replace(",", "-") , inspect.stack())
                    
                    #AlienbrainMaya.checkInFile(metaplaceExportVersionControl + xmlBase)
                    
                    for dirname, dirnames, filenames in os.walk(metaplaceExportVersionControl + xmlBase):
                        for filename in filenames:        
                            if not "temp" in filename.lower():
                                now = ctime()
                                try:
                                    mel.eval('abFlush"' + dirname + "/" + filename + '" -r 0 -f 3')
                                    AlienbrainMaya.checkInFile(dirname + "/" + filename, comment=strftime("Version Control : %Y-%m-%d,%H:%M:%S+0000,%a", strptime(now)), force=True)
                                except:
                                    reportError.reportError("Could not check in Version Control File : " + filename + " " + str(sys.exc_info()).replace(",", "-") , inspect.stack())
                                ''' To make sure that all the files get undo-check out if any error occurs while checking-in '''
                                try:
                                    AlienbrainMaya.undoCheckOutFile(dirname + "/" + filename)
                                except:
                                    reportError.reportError("Could not undo check out version Control File : " + filename + " " + str(sys.exc_info()).replace(",", "-") , inspect.stack())

                except:
                    reportError.reportError("Version Control submittion failed " + str(sys.exc_info()).replace(",", "-") , inspect.stack())
            else:
                print"No Version Control" 
            #shutil.rmtree('C:/Temp/renders/' + xmlBase)
            self.exportToMetaplace_progressBar.setValue(100)
            self.exportToMetaplace_status.setText("Finished Successfully...")



    
    def exportToMetaplace(self):
        fileInfo = readFileInfo()
        xmlFile = fileInfo['fileFullPath']
        xmlFile = xmlFile.replace(("." + fileInfo['fileExt']), ".xml").replace("maya/scenes", "renders")
        try:
            AlienbrainMaya.checkOutFile(xmlFile, comment='Adding Height Map data - using Render Tool')
            result = exportHeightXML.generateCode(xmlFile, int(str(self.horizontalSlider_qslider.value()))) 
            print(result)
            try:
                parse(xmlFile).getroot()
                print("-------------------------------------")
                print("Checking in Xml File : ")
                AlienbrainMaya.checkInFile(xmlFile, comment='Adding Height Map data - using Render Tool')
                print("-------------------------------------")
            except:
                reportError.reportError("Corrupted data on your XML, contact Technical Artist" , inspect.stack())
        except:
            reportError.reportError(str(sys.exc_info()).replace(",", "-") + "Could not generate Heightmap XML data" , inspect.stack())
        mapDrive()
        self.exportToMetaplace_status.setText("Ready ...")
        try:
            self.roomAssetCopy(xmlFile)
            print ("roomAssetCopy Done")
        except:
            reportError.reportError(str(sys.exc_info()).replace(",", "-") , inspect.stack())
            
            
    ''' 
    -----------------------------------------------------------------------------------------------------------
          RENDERFARM FUNCTIONS 
    -----------------------------------------------------------------------------------------------------------   
    '''
    
    def sendSelected(self):
        items = ""
        indexes = self.parallaxImages_listWidget.selectedIndexes()
        for index in indexes:
            item = str(self.parallaxImages_listWidget.item(index.row()).text())
            items += "," + item
        
        sender = os.getenv('COMPUTERNAME')
        try:
            sender = sender.split("-")[1]
        except:
            pass
        
        self.sendMessage = cmds.file(q=True, sn=True) + "|"
        self.sendMessage += items
        self.sendMessage += "*" + sender
        
    def sendAll(self):
        items = ""
        self.parallaxImages_listWidget.selectAll()
        self.sendSelected()    
    
    def sendScene(self):
        print(fileInfo['directoryPath'].replace("maya/scenes", "renders").rstrip("/"))
        ''' --------------- undo check out "renders" folder for the scene'''
        AlienbrainMaya.undoCheckOutFile(fileInfo['directoryPath'].replace("maya/scenes", "renders").rstrip("/"), updatePolicy=3)
        command = 'abRunCommand "' + fileInfo['directoryPath'].replace("maya/scenes", "renders").rstrip("/") + '" -o UndoCheckOut'
        command += ' -p "ShowDialog=0"'
        command += ' -p "UpdatePolicy=' + str(3) + '"'
        #result = mel.eval(command)
        ''' -----------------------------------------------------------'''
        self.sendSelected()
        if self.sendMessage == "":
            error("Please first select the layers.")
        else:
            print(self.sendMessage)
            mapDrive()
            fout = open(renderfarm_filePath, "a")
            self.sendMessage.replace("|,", "|")
            fout.write(self.sendMessage + '\r\n')
            fout.close()
            cmds.confirmDialog(m="Sent", button="Ok")
            print("Sent")
        


def main():
    global renderToolWin
    renderToolWin = RenderTool()
    renderToolWin.show()
 
    if cmds.dockControl('renderToolWin_dock', q=1, ex=1):
        cmds.deleteUI('renderToolWin_dock')
    allowedAreas = ['right', 'left']
    renderToolLayout = cmds.paneLayout(configuration='single', width=345)
    docControl = cmds.dockControl('renderToolWin_dock', allowedArea=allowedAreas, area='right', content=renderToolLayout, label='renderTool')
    cmds.control('renderTool', e=True, p=renderToolLayout)

    #print(":" + cmds.control('renderTool', q=True, p=1) + ":")
    while (cmds.control('renderTool', q=True, p=1) == ""):
        cmds.control('renderTool', e=True, p=floatingLayout)
    #print(cmds.control('renderTool', q=True, p=1))
 
      
if __name__ == "__main__":
    main()
