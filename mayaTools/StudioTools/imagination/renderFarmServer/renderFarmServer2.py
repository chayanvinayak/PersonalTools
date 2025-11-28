import sys
path = sys.path
new_path = "C:/Program Files/Autodesk/Maya2012/Python/lib/site-packages"
if not (new_path in path):
    sys.path.append(new_path)
try:
    import maya.cmds as cmds
    import maya.mel as mel
    import maya.standalone
    import maya.OpenMaya as OpenMaya
except:
    print(sys.exc_info())
    print("\n\nLibraries not loaded\n\n")
sys.path.remove(new_path)

try:
    maya.standalone.initialize(name='python')
    OpenMaya.MGlobal().executeCommand("print \"Hello world! (command script output)\\n\"")
except:
    sys.stderr.write("Failed in initialize standalone application")
    raise

try:
    pass
    cmds.loadPlugin("C:/Program Files/Autodesk/Maya2012/bin/plug-ins/Mayatomr.mll")
except:
    print("MentalRay plugin not loaded")

try:
    pass
    cmds.loadPlugin("C:/Program Files/Autodesk/Maya2012/bin/plug-ins/Alienbrain for Maya2012_x64.mll")
except:
    print("Alienbrain plugin not loaded")





new_path = "Z:/Art_Tools/maya/python/imagination"

''' -------------- READ FILE ------------------ '''
filePath = "Y:/renderFarm/renderfarm.txt"
fileHandle = open(filePath, "r")
fileContent = fileHandle.readlines()
command = fileContent[0]
fileHandle.close()
print "Command : "
print command

fileContent = fileContent[1:len(fileContent)]

f_write = open(filePath, "w")
for line in fileContent:
    f_write.write(line)
f_write.close()

''' 
----------------------------------------------------------------------------------------------
RENDER TOOL FUNCTIONS
-------------------------------------------------------------------------------------------------- 
'''

allLayers = ['parallax_background3', 'parallax_background2', 'parallax_background1', 'parallax_foreground1', 'parallax_foreground2', 'parallax_foreground3', 'parallax_foreground4', 'parallax_foreground5']

def error(msg):
    print(msg)
    cmds.confirmDialog(t="Error", m=msg, button="Ok")
    cmds.error(msg)  

def readFileInfo(fileFullPath=""):
    if fileFullPath == "":
        import maya.cmds as cmds
        fileFullPath = cmds.file(q=True, sn=True)
        if (fileFullPath == ""):
            error("File must be saved before reading or writing any reference .")
            file = ""
            fileFullPath = ""
            fileName = ""
            fileExt = ""
            directoryPath = ""        
        else:       
            file = fileFullPath.split("/")[len(fileFullPath.split("/")) - 1]
            fileName = file.split(".")[0]
            fileExt = file.split(".")[1]
            directoryPath = (cmds.file(q=True, sn=True)).replace(cmds.file(q=True, sn=True, shn=True), "")
        
    fileDictionary = {'fileName':fileName, 'fileExt':fileExt, 'directoryPath':directoryPath, 'fileFullPath': fileFullPath }
    return(fileDictionary)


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
            
            #try:
            cmds.setAttr("defaultResolution.width", gRoomSize[0])
            cmds.setAttr("defaultResolution.height", gRoomSize[1])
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
               
class RenderToolFarm(CameraOperations):
    
    def __init__(self, sceneFile=""):
        if sceneFile:
            import maya.cmds as cmds
            cmds.file(sceneFile, open=True, force=True, ignoreVersion=True)

    def  renderSelectedParallaxLayer(self, layers):
        ''' This function renders and saves the rendered image of selected Parallax layer objects.'''
        for item in layers:
            self.checkOutXML("checkOut", "Rendering single parallax layer: " + item)   
            self.renderParallaxLayer(item)
            self.checkOutXML("checkIn", "Rendering single parallax layer: " + item)
            
    def renderParallaxLayer(self, layer):
        
        global gRoomSize
        fileInfo = readFileInfo()
        if (fileInfo['fileFullPath'] == ""):
            error("Scene must be saved before rendering.");
        layerVisibility = []
        '''
        indexes = self.parallaxImages_listWidget.selectedIndexes()
        
        for index in indexes:
            item = str(self.parallaxImages_listWidget.item(index.row()).text())
            layerVisibility.append(cmds.getAttr(item + "_preview.visibility"))
            cmds.setAttr(item + "_preview.visibility", 0)
        '''

        if (cmds.objExists(layer)):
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
                print("render layer might not be deleted.")
            fileInfo = readFileInfo()
            saveFile = str(self.assetFolderPath_lineEdit.text()).rstrip("/") + "/" + fileInfo['fileName'] + "_" + layer[9] + layer[len(layer) - 1] + ".png"
            cmds.setAttr("defaultRenderGlobals.imageFormat", 32)
            if not os.path.exists(saveFile):
                createFile = open(saveFile, 'w')
                createFile.close()
 
            ''' Check if file already exists in the server 
                If it exists check it out
            '''            
            #if AlienbrainMaya.itemExists(saveFile):
            if AlienbrainMaya.getVersionInfo(saveFile):
                AlienbrainMaya.checkOutFile(saveFile, "Automatic check-out from Render Tools: Rendering Parallax Image")
            else:
                pass
            cmds.renderWindowEditor("renderView", writeImage=saveFile, e=True) 
    
            ''' Not used any more  
            if self.createParallaxFolderCheckBox.isChecked():
                self.makeScrollerImage(saveFile)
            '''
            self.updateRoomXML()
            self.processParallaxImage(saveFile)
            
            if self.checkInRenderedImage_checkBox.isChecked:
                AlienbrainMaya.checkInFile(saveFile, "Automatic check-out from Render Tools: Rendering Parallax Image")

            self.lockRenderGlobals(0)
            try:
                cmds.setAttr("defaultResolution.width", gRoomSize[0])
                cmds.setAttr("defaultResolution.height", gRoomSize[1])
                cmds.setAttr("defaultResolution.deviceAspectRatio", (gRoomSize[0] / float(gRoomSize[1])))
            except:
                print("Could not set defaultResolution properties")
            try:
                cmds.setAttr(renderCamera + "Shape.horizontalFilmOffset", filmOffset[0])
                cmds.setAttr(renderCamera + "Shape.verticalFilmOffset", filmOffset[1])
                cmds.setAttr(renderCamera + "Shape.preScale", 1)
            except:
                print("Could not set Render Camera properties")
        counter = 0
        '''
        for index in indexes:
            item = str(self.parallaxImages_listWidget.item(index.row()).text())
            layerVisibility.append(cmds.getAttr(item + "_preview.visibility"))
            cmds.setAttr(item + "_preview.visibility", layerVisibility[counter])
            counter += 1   
        '''     
    
    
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
                    
        cmds.editRenderLayerGlobals(currentRenderLayer=renderLayer)
        
        
        if (int(mode) == 1) and (cmds.objExists("|parallax_background1")):
            matte = self.creatMatteMaterial()
            middleGround = cmds.listRelatives("|parallax_background1", allDescendents=True, fullPath=True)
            cmds.sets("|parallax_background1", edit=True, noWarnings=True, forceElement=matte)
 
            for i in middleGround:
                try:
                    temp_objects.remove(i)
                except:
                    print("Not Removed :" + i)
     
            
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
    
             












































if len(command):
    sceneFile = command.split("|")[0]
    sceneFile = sceneFile.replace("\\", "/")
    layers = command.split("|")[1]
    print("Scene : " + sceneFile)
    print("Layers :" + layers)
    print("____________________________________")   
    if sceneFile:
        
        '''
        if new_path not in path:
            sys.path.append(new_path)
        from renderTool import renderTool as RenderTool
        sys.path.remove(new_path)
        reload(RenderTool)
        '''
        rt = RenderToolFarm(sceneFile)
        cmds.file(sceneFile, open=True, force=True, ignoreVersion=True)
        for layer in layers.split(","):
            print("Layer : " + layer)
            #RenderTool.renderParallaxLayer(layer)
    


'''
filePath = "Z:/renderfarm.txt"
f_read = open(filePath,"r")
lines = f_read.readlines()
command = lines[0] 
lines = lines[1:len(lines)]
f_read.close()

f_write = open(filePath,"w")
for line in lines:
    f_write.write(line)
f_write.close()

'''
'''
fout = open(filePath, "a")
fout.write(self.sendMessage)
fout.close()
'''

