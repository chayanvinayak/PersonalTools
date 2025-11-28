import os,sys,shutil,re,subprocess


##sys.path.append('/Applications/Autodesk/maya2018/Maya.app/Contents/Frameworks/Python.framework/Versions/2.7/lib/python2.7/site-packages')
##dylibPath = "/Applications/Autodesk/maya2018/Maya.app/Contents/MacOS/libpyside2.2.0.0.dylib"

#python3 = "/usr/local/Cellar/python3/3.6.3/Frameworks/Python.framework/Versions/3.6/bin/python3.6"

SCRIPT_DIRECTORY = os.path.dirname(os.path.abspath(__file__))
sys.path.append(SCRIPT_DIRECTORY)


from PySide2 import *
from PySide2 import QtGui, QtCore
from PySide2.QtUiTools import QUiLoader

import pysideuic
import xml.etree.ElementTree as xml
from cStringIO import StringIO
from shiboken import wrapInstance
import xml.etree.ElementTree as xml
from cStringIO import StringIO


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




listExample_form, listExample_base = loadUiType(os.path.join(SCRIPT_DIRECTORY, 'mainwindow.ui'))
class MainWindow(listExample_form, listExample_base):
    def __init__(self, parent=None):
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
    window = MainWindow()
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