import maya.OpenMaya as OpenMaya
import maya.OpenMayaUI as OpenMayaUI
import maya.cmds as cmds
from maya.mel import eval as melEval
import os,sys,shutil,re,subprocess
from PySide import QtGui, QtCore
from PySide.QtUiTools import QUiLoader

import pysideuic
import xml.etree.ElementTree as xml
from cStringIO import StringIO
from shiboken import wrapInstance


import ConfigParser
import math
import pdb
toolName = "starTS" #this should be same as you class name
userprofile = os.environ['USERPROFILE']
#materialPath = userprofile + "\\sdr20\\mdisney\\living_mobile\\iphone\\sdr\\tests\\sdrtestapp\\ressrc\\materials\\"



workSpaceDir = cmds.workspace(q=True,rd=True).replace("/","\\")
pipelineDirectory = userprofile + "\\src\\starts-disney-private\\Pipeline\\3D"
if(os.path.exists(workSpaceDir+"Pipeline\\3D" )):
    pipelineDirectory = workSpaceDir+"Pipeline\\3D"

toolDirectory = os.path.dirname(__file__).replace("\\", "/")   

#--------------- Config -------------------------------

config = ConfigParser.ConfigParser()
config.readfp(open(toolDirectory + "/" + "config.txt"))
serverIp = config.get('Config', 'serverIp')
user = "start-ts"
proc = "Disney.start-ts"
if serverIp=="":
    serverIp = "10.217.135.101"

commandFile = toolDirectory + "/serverCommand/" + "serverCommand.txt"
templateFile = toolDirectory + "/serverCommand/" + "serverTemplate.txt"
puttyPath = toolDirectory + "/" + "putty.exe"




#------------------------------------------------------


def getMayaWindow():
  # Get the maya main window as a QtGui.QMainWindow instance
  ptr_window = OpenMayaUI.MQtUtil.mainWindow()
  return wrapInstance(long(ptr_window), QtGui.QMainWindow)

print getMayaWindow()
SCRIPT_DIRECTORY = os.path.dirname(os.path.abspath(__file__))

#Reference : https://github.com/lunaryorn/snippets/blob/master/qt4/designer/pyside_dynamic.py
class UiLoader(QUiLoader):
    def __init__(self, baseinstance):
        QUiLoader.__init__(self, baseinstance)
        self.baseinstance = baseinstance
        

    def createWidget(self, class_name, parent=None, name=''):
        if parent is None and self.baseinstance:
            # supposed to create the top-level widget, return the base instance instead
            return self.baseinstance
        else:
            # create a new widget for child widgets
            widget = QUiLoader.createWidget(self, class_name, parent, name)
            if self.baseinstance:
                # set an attribute for the new child widget on the base
                # instance, just like PyQt4.uic.loadUi does.
                cmds.setAttr(self.baseinstance, name, widget)
            return widget

def loadUi(uifile, baseinstance=None):
    loader = UiLoader(baseinstance)
    widget = loader.load(uifile)
    QtCore.QMetaObject.connectSlotsByName(widget)
    return widget

def loadUiType(uiFile):
        """
        Pyside lacks the "loadUiType" command, so we have to convert the ui file to py code in-memory first
        and then execute it in a special frame to retrieve the form_class.
        """
        parsed = xml.parse(uiFile)
        widget_class = parsed.find('widget').get('class')
        form_class = parsed.find('class').text
    
        with open(uiFile, 'r') as f:
            o = StringIO()
            frame = {}
            
            pysideuic.compileUi(f, o, indent=0)
            pyc = compile(o.getvalue(), '<string>', 'exec')
            exec pyc in frame
            
            #Fetch the base_class and form class based on their type in the xml from designer
            form_class = frame['Ui_%s'%form_class]
            base_class = eval('QtGui.%s'%widget_class)
        return form_class, base_class 


class starTS():
    def __init__(self):
        print "starTS initialized" 



listExample_form, listExample_base = loadUiType(os.path.join(SCRIPT_DIRECTORY, 'mainwindow.ui'))
class MainWindow(listExample_form, listExample_base):
    def __init__(self, parent=getMayaWindow()):
        super(MainWindow, self).__init__(parent)
        self.setupUi(self)
        self.fileNameList = []
        self.filePathList = []
        #self.starTS = starTS()
        #self.pushButton_copyTexture.clicked.connect(self.copyTextures)
        #QObject.connect(self.pushButton_copyTexture, SIGNAL("clicked()"), self.copyTextures)
        self.connect_interface()
        if(os.path.isdir(pipelineDirectory)):
            self.loadFileList(pipelineDirectory,"fbx")
            self.lineEdit_filepath.setText(pipelineDirectory)
        
        
    def connect_interface(self):
        QtCore.QObject.connect(self.tableWidget_id, QtCore.SIGNAL("itemSelectionChanged()"), self.loadInfoFromSelectedId)
        self.tableWidget_id.doubleClicked.connect(self.previewSelectedId)
        QtCore.QObject.connect(self.pushButton_sendToBuild, QtCore.SIGNAL("clicked()"), self.sendToBuild) 
        
        
        QtCore.QObject.connect(self.pushButton_browse, QtCore.SIGNAL("clicked()"), self.browseDatabase) 
        QtCore.QObject.connect(self.pushButton_load, QtCore.SIGNAL("clicked()"), self.loadFileList) 
        
        #QtCore.QObject.connect(self.pushButton_browse, QtCore.SIGNAL("clicked()"), lambda:self.browseDatabase("pushButton_browse")) 


    def loadFileList(self,directory="",fileType="fbx"):
        self.fileNameList = []
        self.filePathList = []
        #self.tableWidget_id.clear()
        #pdb.set_trace()
        self.tableWidget_id.clearSelection()
        self.tableWidget_id.clearContents()
        self.tableWidget_id.setSortingEnabled(False)
        while self.tableWidget_id.rowCount() > 0:
            #self.tableWidget_id.clearSelection()
            self.tableWidget_id.removeRow(self.tableWidget_id.rowCount() - 1)
        
        if directory=="":
            directory= str(self.lineEdit_filepath.text()).replace("\\","/")
        if os.path.exists(directory):
            for basedir, pathnames, files in os.walk(directory,topdown=True):
                for i in xrange(len(files)):
                    fullPath = os.path.join(basedir,files[i])
                    if("."+fileType in fullPath):
                        #print fullPath
                        self.fileNameList.append(files[i])
                        self.filePathList.append(fullPath)
        for i in xrange(0,len(self.fileNameList)):
                self.tableWidget_id.insertRow(i)    
                name = self.fileNameList[i].split(".")[0]
                #name = self.fileNameList[i].split("_")[0]
                self.tableWidget_id.setItem(i , 0, QtGui.QTableWidgetItem(name))             
                self.tableWidget_id.setItem(i , 1, QtGui.QTableWidgetItem(self.filePathList[i]))
        self.tableWidget_id.resizeColumnsToContents()
        self.tableWidget_id.setSortingEnabled(True)



    def loadInfoFromSelectedId(self):
        list = self.tableWidget_id.selectedIndexes()
        if len(list) > 0:  
                     
            selectedFile = self.tableWidget_id.item(list[0].row(), 1).text()
            print selectedFile + " : " + "selected"
            cmds.file(selectedFile,o=True,f=True,options="fbx",typ="FBX")
            melEval("fitPanel -selected")
            cmds.setAttr("perspShape.nearClipPlane",1)
            cmds.setAttr("perspShape.farClipPlane",10000)

    def previewSelectedId(self):
        print "Double Clicked"
        
    def sendToBuild(self):
        currentMayaFile,fileType = cmds.file(sn=True,q=True).split("/")[-1].split(".")
        
        fileHandle = open(templateFile,"r")            
        fileContent = fileHandle.read()
        fileContent = fileContent.replace("DIR",os.environ['COMPUTERNAME'])
        selectedItem  = self.tableWidget_id.item(self.tableWidget_id.selectedIndexes()[0].row(), 0).text().split("-")[0]
        if fileType == "ma":
            import exportFBX
            reload(exportFBX)
            exportFBX.exportFBX(True)
            fileContent = fileContent.replace("ITEM",currentMayaFile)
        else:
            fileContent = fileContent.replace("ITEM",selectedItem)
            
        fileHandle.close()
        fileHandle = open(commandFile,"w")   
        fileHandle.write(fileContent)
        fileHandle.close()
        
        #content = fileContent.split("\r\n")
        
        if os.path.exists(puttyPath):
            os.system("\""+puttyPath+"\" -ssh -t "+user+"@"+serverIp+" -pw "+proc.split(".")[0]+"03"+"05"+" -m "+commandFile+" -v")
            #os.system("\""+puttyPath+"\" -ssh "+user+"@"+serverIp+" -pw "+proc.split(".")[0]+"03"+"05"+" -m "+commandFile+" -v")
            #summary = subprocess.Popen("\""+puttyPath+"\" -ssh "+user+"@"+serverIp+" -pw "+proc.split(".")[0]+"03"+"05"+" -m "+commandFile+" -v", shell=False, stdout=subprocess.PIPE)
            #out, err = summary.communicate()
            #print err
        else:
            subprocess.Popen('explorer /select,"'+toolDirectory.replace("/","\\")+"\\putty.exe"+'"')
            
    def browseDatabase(self):
        fd = QtGui.QFileDialog()
        directory =  str(self.lineEdit_filepath.text()).replace("\\","/")
        if os.path.exists(directory):
            fd.setDirectory(directory)
            directoryPath = fd.getExistingDirectory().replace("\\", "/")
            #fileName = fd.getOpenFileName(None, "Select pipeline directory ", directory, "Fbx (*.fbx )")
            self.lineEdit_filepath.setText(str(directoryPath))
        else:
            fileName = fd.getOpenFileName(None, "Select pipeline directory ", "", "Fbx (*.fbx )")
            print "Directory does not exist"
    

    def filterIds(self):
        searchKey = str(self.lineEdit_searchId.text())
        print "running"



    @QtCore.Slot(bool)
    def on_clickMe_clicked(self, is_checked):
        if is_checked:
            message = self.trUtf8(b'I am checked now.')
        else:
            message = self.trUtf8(b'I am unchecked now.')
        QtGui.QMessageBox.information(self, self.trUtf8(b'You clicked me'), message)

    @QtCore.Slot()
    def on_actionHello_triggered(self):
        QtGui.QMessageBox.information(self, self.trUtf8(b'Hello world'),
                                self.trUtf8(b'Greetings to the world.'))


def main():
    #app = QtGui.QApplication(sys.argv)
    window = MainWindow(getMayaWindow())
    try:
        if cmds.dockControl(toolName+'Win_dock', q=1, ex=1):
            cmds.deleteUI(toolName+'Win_dock')
    except:
        pass
    allowedAreas = ['right', 'left']
    renderToolLayout = cmds.paneLayout(configuration='single', width=450)
    docControl = cmds.dockControl(toolName+'Win_dock', allowedArea=allowedAreas, area='right', content=renderToolLayout, label=toolName)
    try: 
    	cmds.control(toolName, e=True, p=renderToolLayout)
    except:
    	print sys.exc_info()
    	pass
 
	#window.show()
	#app.exec_()


#if __name__ == '__main__':
main()