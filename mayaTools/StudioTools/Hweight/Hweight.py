import os, re,sys
import maya.OpenMayaUI as mui
path = sys.path

new_path = "C:/Program Files/Autodesk/Maya2012/Python/lib/site-packages"

if not (new_path in path):
    sys.path.append(new_path)
try:
    import maya.cmds as cmds
    import maya.mel as mel
    import maya.OpenMaya as OpenMaya
except:
    reportError("\n\nMaya Libraries not loaded\n\n") 

try:
    import pymel.core as pm 
except:
    reportError("\n\nPyMel Libraries not loaded\n\n")     

sys.path.remove(new_path) 

new_path = "Z:/Art_Tools/python/Libs/2.6/PyQt64bit/Lib/site-packages"
if not (new_path in path):
    sys.path.append(new_path)
try:
    from PyQt4 import QtGui, QtCore, uic

except:
    reportError("\n\npyQT Libraries not loaded\n\n")
sys.path.remove(new_path)

#from PyQt4 import QtGui, QtCore, uic
from pymel.core import *

uiFile = os.path.dirname(__file__) + '/heavyweight.ui'
#influenceLegend = os.path.join(os.environ['MECHOOPDA_INSTALL_PATH'] , 'icons/influenceLegend.bmp')
influenceLegend = os.path.abspath(__file__ + '/../../icons/influenceLegend.bmp')

# Global symbols for CopyCatModes
CC_SelToSel = 0
CC_SelToFile = 1
CC_FileToSel = 2
CC_MultiToMulti = 3
CC_BatchImport = 4
CC_BatchExport = 5

#====================================================================================================================================
# transfer a percentage of weight from one joint to another
#====================================================================================================================================    
def doTransferWeights(skinCluster, vertexList, sourceJoint, targetJoint, percentToTransfer, progressFunc):
   # loop through each vert in the mesh and set the weight values
   numVerts = len(vertexList)
   D = numVerts / 100
   
   # needed to allow for a one click undo.
   undoInfo(openChunk=1)
   for i, vertex in enumerate(vertexList):
       sourceWeight = skinPercent(skinCluster, vertex, t=str(sourceJoint), query=True, v=True)
       targetWeight = skinPercent(skinCluster, vertex, t=str(targetJoint), query=True, v=True)
       weightToTransfer = sourceWeight * (float(percentToTransfer) / 100)

       sourceWeight = sourceWeight - weightToTransfer
       targetWeight = targetWeight + weightToTransfer
       
       skinPercent(skinCluster, vertex, transformValue=[(str(sourceJoint), sourceWeight), (str(targetJoint), targetWeight)])
       
       # only show the progress bar increment if there are more than 100 verts as updating the progress bar is really slow
       if numVerts > 100:
           if i % D == 0: progressFunc( int(i*1.0/numVerts * 100))

   undoInfo(closeChunk=1)
   
   # set the progress bar to 100%    
   progressFunc(100)

#====================================================================================================================================
# swap the weights between two joints
#====================================================================================================================================            
def doSwapWeights(skinCluster, vertexList, sourceJoint, targetJoint, progressFunc):
   # loop through each vert in the mesh and set the weight values
   numVerts = len(vertexList)
   D = numVerts / 100
   
   # needed to allow for a one click undo.
   undoInfo(openChunk=1)
   for i, vertex in enumerate(vertexList):
       sourceWeight = skinPercent(skinCluster, vertex, t=str(sourceJoint), query=True, v=True)
       targetWeight = skinPercent(skinCluster, vertex, t=str(targetJoint), query=True, v=True)
       
       skinPercent(skinCluster, vertex, transformValue=[(str(sourceJoint), targetWeight), (str(targetJoint), sourceWeight)])
       
       # only show the progress bar increment if there are more than 100 verts as updating the progress bar is really slow
       if numVerts > 100:  
           # set the progress only when the int value increments for optimization
           if i % D == 0: progressFunc( int(i*1.0/numVerts * 100))
           
   undoInfo(closeChunk=1)
   
   # set the progress bar to 100%    
   progressFunc(100)
   
#====================================================================================================================================
# for the list of incoming objects, the function will return only the objects that are in a skin cluster
#====================================================================================================================================
def findSkinnedMeshes(inObjs):
   skinnedObj = []
   for obj in inObjs:
       skin = mel.findRelatedSkinCluster(obj)
       if skin: skinnedObj.append(obj)

   return skinnedObj
       
#====================================================================================================================================
#   find and RETURN Overweighted verts based on max number of influences
#====================================================================================================================================        
def findOverMaxInfluences(maxInfs):
   vertsOverMaxInfs = []
   selectedObj = ls(selection=True)
   skinnedMeshes = findSkinnedMeshes(selectedObj)
   for mesh in skinnedMeshes:
       skinCluster = mel.findRelatedSkinCluster(mesh)
       for i, vertex in enumerate(mesh.verts):
           weights = skinPercent(skinCluster, vertex, query=True, v=True, ignoreBelow=0.0001)
           numInfs = len(weights)
           
           if numInfs > maxInfs:
               vertsOverMaxInfs.append(vertex)
   
   return vertsOverMaxInfs
   
#====================================================================================================================================
#  find and RETURN Overweighted verts based on max quantization
#====================================================================================================================================        
def findOverMaxQuantization(maxQuant):
   vertsOverMaxQuant = []
   selectedObj = ls(selection=True)
   skinnedMeshes = findSkinnedMeshes(selectedObj)
   for mesh in skinnedMeshes:
       skinCluster = mel.findRelatedSkinCluster(mesh)
       for i, vertex in enumerate(mesh.verts):
           weights = skinPercent(skinCluster, vertex, query=True, v=True, ignoreBelow=0.0001)
           
           for weight in weights:
               if weight < maxQuant:
                   vertsOverMaxQuant.append(vertex)
   
   return vertsOverMaxQuant
           
#Load the ui file, and create my class
form_class, base_class = uic.loadUiType(uiFile)

class heavyWeight(base_class, form_class):
   def __init__(self):
       # init our ui using the MayaWindow as parent
       super(base_class, self).__init__()
       # uic adds a function to our class called setupUi, calling this creates all the widgets from the .ui file
       self.setupUi(self)
       self.setObjectName('heavyWeightWin')
       self.setWindowTitle('HeavyWeight')
       
       # store the selected meshes for the multi mesh transfer
       self.sourceMesh = []
       self.destinationMesh = []
       self.initialization()
       
   #====================================================================================================================================
   # when the selectionChanged event goes off in the script job this function is called to update the source and target mesh
   #====================================================================================================================================    
   def initialization(self):
       # check for loaded required plugin, load if necessary
       if not pluginInfo('heavyWeight.mll', q=1, l=1):
           loadPlugin('heavyWeight.mll')

       # set the image for the legend
       my_image = QtGui.QPixmap(influenceLegend)
       self.influenceLegend_label.setPixmap( my_image )
       
       # check if skinned objects are selected and if so then populate the source, target fields
       self.updateSelectionItems()

   #====================================================================================================================================
   # Multi mesh set selections. The set functions will create a list of the selected objects while the select functions select the objects contained in the list.
   #====================================================================================================================================
   def multiMeshSetSource(self):
       self.sourceMesh = ls(selection=True, objectsOnly=True)
       numMeshes = len(self.sourceMesh)
       self.multiMeshSource_lineEdit.setText("Currently contains " + str(numMeshes) + " mesh(s).")
   
   def multiMeshSetDestination(self):
       self.destinationMesh = ls(selection=True, objectsOnly=True)
       numMeshes = len(self.destinationMesh)
       self.multiMeshDestination_lineEdit.setText("Currently contains " + str(numMeshes)  + " mesh(s).")
       
   def multiMeshSelectSource(self):
       select(self.sourceMesh)
       
   def multiMeshSelectDestination(self):
       select(self.destinationMesh)
   
   #====================================================================================================================================
   # when the selectionChanged event goes off in the script job this function is called to update the source and target mesh
   #====================================================================================================================================
   def updateSelectionItems (self):
       # only run this code if we are doing a first selection to second selection
       if self.copyMethod_comboBox.currentIndex() is 0:
           selectedObjs = ls(selection=True, objectsOnly=True)
           skinnedMeshes = findSkinnedMeshes(selectedObjs)
       
           # can do error checking to see if the selected list is the same size as the skinned Meshes list or not.
           if len(selectedObjs) != len(skinnedMeshes):
               pass
       
           sourceObj = 'N/A'
           targetObj = 'N/A'
           
           if len(skinnedMeshes) is 1:
               sourceObj = skinnedMeshes[0]
           elif len(skinnedMeshes) is 2:
               sourceObj = skinnedMeshes[0]
               targetObj = skinnedMeshes[1]            

           self.sourceMesh_lineEdit.setText(str(sourceObj))
           self.targetMesh_lineEdit.setText(str(targetObj))
   
   #====================================================================================================================================
   # browse to a directory and return the path.  Only used for copyCatMode 1,2,4,5
   #     fileModes ( check maya docs for more info )
   #    0 Any file, whether it exists or not.
   #    1 A single existing file.
   #    2 The name of a directory. Both directories and files are displayed in the dialog.
   #    3 The name of a directory. Only directories are displayed in the dialog.
   #    4 Then names of one or more existing files.
   #====================================================================================================================================  
   def browseDirectory(self):
       # query the copy method.  This will determine what kind of options we need for the file dialog.
       copyCatMode = self.copyMethod_comboBox.currentIndex()
       fileMode = [3, 0, 1, 3, 3, 3]   # one file mode for each copyCatMode. Check symbols at the top.
       okCaption = ["", "Save", "Open", "Open", "Open", "Open"]
       
       path = fileDialog2(ff="*.xml", ds=2, fm=fileMode[copyCatMode], okc=okCaption[copyCatMode], cap="Export to weight file")
       
       if path:   # only updateDirectory if cancel has not been pressed.
           if copyCatMode is CC_FileToSel: # when a weight file is selected we need to return only the directory and the file name separatly
               path = path[0].rsplit('/', 1)
               file = path[1]
               dirpath = path[0] + '/'
               self.updateDirectory(path, file)
           
           else: self.updateDirectory(path)
   #====================================================================================================================================
   # fix up the directory path and make sure its valid
   #====================================================================================================================================  
   def isValidDirectory(self, path):
       # convert from a QString to a python string if needed.
       path = str(path)
       
       # fix up all the slashes and make sure the directory path ends with a \
       path = os.path.normpath(path)
       if path.endswith("\\") is False:
           path = path + "\\"
       
       # if the directory doesnt exist then print out an error
       if os.path.isdir(path) is False:
           self.createWarning("The system cannot find the path specified: " + path)
       else:
           self.clearWarning()
       
       return path
   
   #====================================================================================================================================
   # spit out a warning message, TODO: add red if its an error.
   #====================================================================================================================================
   def createWarning(self, message=""):
       # set the color to red on warning
       if message is "":
           self.clearWarning()
       else:
           self.statusbar.showMessage(message)
   
   #====================================================================================================================================
   # spit out a warning message, TODO: add red if its an error.
   #====================================================================================================================================
   def clearWarning(self):
       self.statusbar.clearMessage()
       
   #====================================================================================================================================
   # make sure the file ends with the proper extension
   #====================================================================================================================================
   def ensureExtension(self, filePath, desiredExtension):
       if filePath.endswith(desiredExtension) is False:
           filePath = filePath.split(".")
           filePath = filePath[0] + desiredExtension
           
       return filePath
       
   #====================================================================================================================================
   # update the directory lister when enter is pressed
   #====================================================================================================================================
   def updateDirectory(self, path = "", file=""):
       # query the copy method.  This will determine what kind of options we need for the file dialog.
       copyCatMode = self.copyMethod_comboBox.currentIndex()

       # unpack if its a list so the path is a string not a list
       if type(path) is list:
           path = path[0]

       # selection to file
       if copyCatMode is CC_SelToFile:
           if path is "":
               path = self.destinationWeightFile_lineEdit.text()
           path = self.ensureExtension(str(path), ".xml")
           self.destinationWeightFile_lineEdit.setText(path)
           
       # file to selection
       if copyCatMode is CC_FileToSel:
           if path is "":
               path = self.sourceDestination_lineEdit.text()
           
           path = self.isValidDirectory(path)
           self.sourceDestination_lineEdit.setText(path)
           # clear the lister then update the file lister
           self.sourceFiles_listWidget.clear()
           dirList=os.listdir(path)
           for fileName in dirList:
               if fileName.endswith('.xml'):
                   self.sourceFiles_listWidget.addItem(fileName)
                   
           # when you click on a file in the dialog box, the list widget will automatically select it        
           itemToSelect = self.sourceFiles_listWidget.findItems(file, QtCore.Qt.MatchExactly)
           self.sourceFiles_listWidget.setCurrentItem(itemToSelect[0])
                       
                   
       # batch importer
       if copyCatMode is CC_BatchImport:  
           if path is "":
               path = self.batchImporter_lineEdit.text()
           path = self.isValidDirectory(path)
           self.batchImporter_lineEdit.setText(path)
           
       # batch exporter
       if copyCatMode is CC_BatchExport:
           if path is "":
               path = self.batchExporter_lineEdit.text()
           path = self.isValidDirectory(path)    
           self.batchExporter_lineEdit.setText(path)
   
   #====================================================================================================================================
   # filter items based on the filters text
   #====================================================================================================================================
   def filterItems(self):
       path = self.sourceDestination_lineEdit.text()
       self.sourceFiles_listWidget.clear()
       dirList=os.listdir(path)
       
       filter = str(self.filter_lineEdit.text())
   
       for fileName in dirList:
           if fileName.endswith('.xml'):
               if filter is not "":
                   search = fileName.find(filter)
                   if fileName.find(filter) != -1:
                       self.sourceFiles_listWidget.addItem(fileName)

               else:    
                   self.sourceFiles_listWidget.addItem(fileName)
                   
                   
   #====================================================================================================================================
   # Help Menu
   #====================================================================================================================================                 
   def helpMenu(self, QAction):
       action = str(QAction.text())
       if action == "Documentation":
           docFile = os.path.join(os.environ['MECHOOPDA_INSTALL_PATH'], r'documents\heavyWeightDoc.html')
           launch(webPage = docFile )
           
       elif action == "Video Tutorial":
           print "load up video document"
           
   #====================================================================================================================================
   # the DoIt function will send the arguments to the heavyweight plugin.
   #====================================================================================================================================
   def copyCatDoIt(self):
       # get the copyCatMethod.  
       copyCatMode = self.copyMethod_comboBox.currentIndex()
       
       numSourceObjects = 0
       numDestinationObjects = 0
       sourceFileName = ''
       destinationFileName = ''
       selectedObjects = []
       removeUnusedInfluences = 0
       
       # get the parameters from the UI
       #   the combo boxes need to be offset by 1 to send the expected value to heavyweight
       dms = self.dms_comboBox.currentIndex() + 1                     # deformer match strategy
       vms = self.vms_comboBox.currentIndex()  + 1                    # vertex match strategy
       mms = self.mms_comboBox.currentIndex() + 1                   # mesh match strategy
       it = self.it_spinBox.value()                                # interpolate threshold
       sam = self.sam_spinBox.value()                              # interpolate max samples
       ds = self.ds_comboBox.currentIndex() + 1                     # destination skeleton
       sns = int(self.sns_checkBox.isChecked())                    # skip namespace
       
       
       undoInfo(openChunk=1)
       # first selection to second selection
       if copyCatMode is CC_SelToSel:
           numSourceObjects = 0
           numDestinationObjects = 0
           mel.copyCat( selectedObjects, it=it, sam=sam, ia=100.0, dms=dms, vms=vms, mms=mms, \
                               nso=numSourceObjects, ndo=numDestinationObjects, ds=ds)
       
       # selection to file
       elif copyCatMode is CC_SelToFile:
           removeUnusedInfluences = int(self.removeUnusedInfluences_checkBox.isChecked())    # cast to a 0 or 1
           selectedObjects = ls(selection=True)
           numSourceObjects = len(selectedObjects)
           destinationFileName = str(self.destinationWeightFile_lineEdit.text())
           
           mel.copyCat( selectedObjects, rui=removeUnusedInfluences, it=it, sam=sam, ia=100.0, dms=dms, vms=vms, mms=mms, nso=numSourceObjects, \
                                ndo=numDestinationObjects,  df=destinationFileName, ds=ds, sns=sns)

       # file to selection    
       elif copyCatMode is CC_FileToSel:
           selectedObjects = ls(selection=True)
           numDestinationObjects = len(selectedObjects)
           sourceFile = self.sourceFiles_listWidget.currentItem()
           sourceDir = str(self.sourceDestination_lineEdit.text())
           sourceFileName = sourceDir + str(sourceFile.text())
           
           mel.copyCat( selectedObjects, it=it, sam=sam, ia=100.0, dms=dms, vms=vms, mms=mms, nso=numSourceObjects, \
                              ndo=numDestinationObjects, sf=sourceFileName, df=destinationFileName, ds=ds)
           
       # multi selection to multi selection
       elif copyCatMode is CC_MultiToMulti:            
           selectedObjects = self.sourceMesh + self.destinationMesh
           numSourceObjects = len(self.sourceMesh)                                            
           numDestinationObjects = len(self.destinationMesh)                                        
           
           mel.copyCat( selectedObjects, it=it, sam=sam, ia=100.0, dms=dms, vms=vms, mms=mms, nso=numSourceObjects, \
                               ndo=numDestinationObjects, sf=sourceFileName, df=destinationFileName, ds=ds)
       
       # batch import weights based on geometry shape name                       
       elif copyCatMode is CC_BatchImport:
           directory = self.batchImporter_lineEdit.text()
           selectedObjects = ls(selection=True)
           for object in selectedObjects:
               sourceFileName = str(directory) + object + ".xml"
               destinationObjects = [object, object]    # hack because heavyweight needs two meshes to be selected
               mel.copyCat(destinationObjects, sf = sourceFileName, dms=1, vms=1,mms=1,sam=6)
       
       # batch export weight files based on geometry shape name
       else:
           removeUnusedInfluences = int(self.removeUnusedInfluencesBatch_checkBox.isChecked()) # convert to a 0 or 1
           directory = self.batchExporter_lineEdit.text()
           selectedObjects = ls(selection=True)
           for object in selectedObjects:
               objectName = object.rsplit('|')
               destinationFileName = str(directory) + objectName[-1] + ".xml"
               sourceObjects = [object, object]    # hack because heavyweight needs two meshes to be selected
               mel.copyCat(sourceObjects, df = destinationFileName, rui=removeUnusedInfluences)
       undoInfo(closeChunk=1)
       
   #====================================================================================================================================
   # the DoIt function will send the arguments to the heavyweight plugin.
   #====================================================================================================================================
   def reduceCmd(self):
       maxClusters = self.maxClusters_spinBox.value()
       minWeight = self.minWeight_doubleSpinBox.value()
       tolerance = self.tolerance_doubleSpinBox.value()

       self.status_listWidget.clear()
       self.status_listWidget.addItem("Started Optimizing...")
       
       mel.strokeMySkinCmd(min=minWeight, stp=maxClusters, tol=tolerance)
       
       self.status_listWidget.addItem("Finished Optimizing")        

   #====================================================================================================================================
   # the DoIt function will send the arguments to the heavyweight plugin.
   #====================================================================================================================================
   def clampCmd(self):
       clamp = self.clampToNearest_doubleSpinBox.value()
       minWeight = self.minWeightAllowed_doubleSpinBox.value()
       maxBones = self.maxNumBonesAllowed_spinBox.value()
       leftOverWeight = self.putLeftOverWeightOn_comboBox.currentIndex() + 1 # index offset
       
       self.status_listWidget.clear()
       self.status_listWidget.addItem("Started Optimizing...")
       
       mel.strokeMySkinCmd(clm=clamp, mwc=minWeight, mxb=maxBones, low=leftOverWeight)
   
       self.status_listWidget.addItem("Finished Optimizing")    

   #====================================================================================================================================
   # if the transferWeights radio button is selected the function will transfer all or partial weights from one joint to another depending on the
   # percentage.  If the swap radio button is on the function will swap the weight between the joints.
   #====================================================================================================================================
   def transferWeights(self):
       # grab the source and target joint from the GUI
       sourceJoint = PyNode(self.sourceJoint_lineEdit.text())
       targetJoint = PyNode(self.targetJoint_lineEdit.text())
       percentToTransfer = self.percent_spinBox.value()
       transferWeights = self.transferWeights_radioButton.isChecked()
       
       # if object is selected will convert to verts or if verts are selected will leave it alone
       mel.PolySelectConvert(3)
       vertexList = ls(selection=True, fl=True)
           
       # do error checking in here.  If everything is ok then send to the do function.
       if not sourceJoint or not targetJoint:
           self.createWarning("Please fill in all of the fields.")
       elif len(vertexList) is 0:
           self.createWarning("Please select a mesh or it's vertices.")
       elif sourceJoint == targetJoint:        
           self.createWarning("Source Joint and Target Joint cannot be the same.")

       # get the skincluster from the vertices
       oHistory = listHistory(vertexList[0])
       skinCluster = ls(oHistory, type='skinCluster')
       skinCluster = skinCluster[0]

       if skinCluster:
           # start doing the transfer or the swap depending on the radio button
           if transferWeights:    doTransferWeights(skinCluster, vertexList, sourceJoint, targetJoint, percentToTransfer, self.updateProgressBar)
           else:                 doSwapWeights(skinCluster, vertexList, sourceJoint, targetJoint, self.updateProgressBar)
       else:
           self.createWarning("No skincluster found")
           
   #====================================================================================================================================
   # function to update the progress bar.  Pass in the progress as a percent.
   #====================================================================================================================================        
   def updateProgressBar(self, progress):
       self.transferWeights_progressBar.setValue(int(progress))
       if progress == 100:self.createWarning("Weight Transfer Completed.")
   #====================================================================================================================================
   # load the source only if its type is joint
   #====================================================================================================================================        
   def sourceJointLoad(self):
       sourceJoint = ls(selection=True, type='joint')
       if sourceJoint:
           self.sourceJoint_lineEdit.setText(str(sourceJoint[0]))
   
   #====================================================================================================================================
   #  load the target only if its type is joint
   #====================================================================================================================================
   def targetJointLoad(self):
       targetJoint = ls(selection=True, type='joint')
       if targetJoint:
           self.targetJoint_lineEdit.setText(str(targetJoint[0]))
   
   #====================================================================================================================================
   #  load the geo only if its type is joint
   #====================================================================================================================================
   def geometryLoad(self):
       geo = ls(selection=True)
       skinnedMesh = findSkinnedMeshes(geo)
       if skinnedMesh:
           self.geometry_lineEdit.setText(str(skinnedMesh[0]))
       else: self.geometry_lineEdit.setText('')
       
   #====================================================================================================================================
   #  remove unused influences.  Temporarily turn off undos to stop maya from crashing.
   #====================================================================================================================================
   def removeUnusedInfluences(self):
       undoInfo( state=False )
       mel.removeUnusedInfluences()
       undoInfo( state=True, infinity=True )
       
   #====================================================================================================================================
   #  color vertices based on the number of influences
   #====================================================================================================================================
   def colorInfluences(self):
       numInfDict = dict()
       
       Unweighted = (1.0,1.0,1.0)
       Red = (1.0, 0.0, 0.0)
       Blue = (0.0,0.0,1.0)
       Orange = (1.0, 0.5,0.0)
       Green = (0.0,1.0,0.0)
       Yellow = (1.0,1.0,0.0)
       Black = (0.0, 0.0, 0.0)
       White = (1.0,1.0,1.0)
       
       colorLegend = [Unweighted, Red, Blue, Orange, Green, Yellow, Black, White]

       selectedObj = ls(selection=True)
       skinnedMeshes = findSkinnedMeshes(selectedObj)
       for mesh in skinnedMeshes:
           skinCluster = mel.findRelatedSkinCluster(mesh)
           for i, vertex in enumerate(mesh.verts):
               weights = skinPercent(skinCluster, vertex, query=True, v=True, ignoreBelow=0.001)
               numInfs = len(weights)
       
               if numInfDict.has_key(numInfs): numInfDict[numInfs].append(vertex)
               else: numInfDict[numInfs] = [vertex]
       
       # check if this colorset already exists.
       colorSet = polyColorSet( query=True, currentColorSet=True )
       if colorSet is None or colorSet[0] != 'colorInfluences':
           polyColorSet(create=True,colorSet='colorInfluences')
       
       for key in numInfDict.keys():
           polyColorPerVertex( numInfDict[key], cdo=True, rgb=colorLegend[key], notUndoable=True)

   #====================================================================================================================================
   #  deletes the color set that is created by the colorInfluences function
   #====================================================================================================================================        
   def deleteInfColorSet(self):
       polyColorSet(delete=True,colorSet='colorInfluences')
       
   #====================================================================================================================================
   #  searches the mesh for any verts that are over a certain number of influences or higher than a certain quantization threshold
   #====================================================================================================================================
   def findOverweightVertices(self):
       # get the find method from the GUI
       findMethod_byQuantization = self.FM_Quantization_radioButton.isChecked()
       
       vertsOverMax = []
       
       if findMethod_byQuantization is True:
           maxQuant = self.maxQuantization_doubleSpinBox.value()
           vertsOverMax = findOverMaxQuantization(maxQuant)
           
       else: # find method is by Max Influences
           maxInfs = self.maxInfluences_spinBox.value()
           vertsOverMax = findOverMaxInfluences(maxInfs)
       
       self.overweightVerts_listWidget.clear()
       for vert in vertsOverMax:
           self.overweightVerts_listWidget.addItem(str(vert))
           
   #====================================================================================================================================
   #  when items are selected in the itemLister the corresponding vertices will be selected on the mesh.
   #====================================================================================================================================
   def overWeightVertsSelected(self):
       vertListWidgets = self.overweightVerts_listWidget.selectedItems ()
       vertList = []
       for item in vertListWidgets:
           vertList.append(str(item.text()))
           
       select(vertList)
       
def main():
   global heavyWeightWin
   
   heavyWeightWin = heavyWeight()
   heavyWeightWin.show()

   # code for making the window dockable in maya
   if dockControl('hwDock', q=1, ex=1):
       deleteUI('hwDock')

   allowedAreas = ['right', 'left']
   weightToolLayout = paneLayout(configuration='single', width=430, height=560)
   docControl = dockControl('hwDock', allowedArea=allowedAreas, area='right', floating=1, content=weightToolLayout, label='Heavy Weight')
   control('heavyWeightWin', e=True, p=weightToolLayout )
   
   # set up the scriptjob
   scriptJob( e=["SelectionChanged", heavyWeightWin.updateSelectionItems], parent='hwDock')

if __name__=='__main__':
   main()

