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




import math
import pdb
toolName = "starTS"
userprofile = os.environ['USERPROFILE']
materialPath = userprofile + "\\sdr20\\mdisney\\living_mobile\\iphone\\sdr\\tests\\sdrtestapp\\ressrc\\materials\\"

     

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



class starTS():
    def __init__(self):
        print "starTS initialized" 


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
    

class TestSortFilterProxyModel(QtGui.QSortFilterProxyModel):
    def __init__(self, parent=None):
        super(TestSortFilterProxyModel, self).__init__(parent)
        self.filter = ['folder0/file0', 'folder1/file1'];

    def filterAcceptsRow(self, source_row, source_parent):
        index0 = self.sourceModel().index(source_row, 0, source_parent)
        filePath = self.sourceModel().filePath(index0) 

        for folder in self.filter:
            if filePath.startswith(folder) or folder.startswith(filePath):
                return True;        
        return False  

class CheckableDirModel(QtGui.QDirModel):
    def __init__(self, parent=None):
        QtGui.QDirModel.__init__(self, None)
        self.checks = {}
    
    def data(self, index, role=QtCore.Qt.DisplayRole):
        if role != QtCore.Qt.CheckStateRole:
            return QtGui.QDirModel.data(self, index, role)
        else:
            if index.column() == 0:
                return self.checkState(index)
    
    def flags(self, index):
        return QtGui.QDirModel.flags(self, index) | QtCore.Qt.ItemIsUserCheckable
    
    def checkState(self, index):
        if index in self.checks:
            return self.checks[index]
        else:
            return QtCore.Qt.Unchecked
    
    def setData(self, index, value, role):
        if (role == QtCore.Qt.CheckStateRole and index.column() == 0):
            self.checks[index] = value
            self.emit(QtCore.SIGNAL("dataChanged(QModelIndex,QModelIndex)"), index, index)
            return True 
        return QtGui.QDirModel.setData(self, index, value, role)







listExample_form, listExample_base = loadUiType(os.path.join(SCRIPT_DIRECTORY, 'mainwindow.ui'))
class MainWindow(listExample_form, listExample_base):
    def __init__(self, parent=getMayaWindow()):
        super(MainWindow, self).__init__(parent)
        self.setupUi(self)
        self.starTS = starTS()
        #self.pushButton_copyTexture.clicked.connect(self.copyTextures)
        
        #QObject.connect(self.pushButton_copyTexture, SIGNAL("clicked()"), self.copyTextures)
        self.connect_interface()
        
        
    def connect_interface(self):
        pass
        '''        
        #model = QtGui.QDirModel()
        model = QtGui.QFileSystemModel()
        model.setRootPath(os.getenv("HOME"))
        #tree = QtGui.QTreeView()
        #self.treeView_files.setModel(model)
        self.treeView_files.setAnimated(False)
        self.treeView_files.setIndentation(20)
        self.treeView_files.setSortingEnabled(True)
        self.treeView_files.setWindowTitle("Dir View")
        #self.treeView_files.resize(640, 480)
        #tree.show()
        '''


    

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
	if cmds.dockControl(toolName+'Win_dock', q=1, ex=1):
		cmds.deleteUI(toolName+'Win_dock')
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