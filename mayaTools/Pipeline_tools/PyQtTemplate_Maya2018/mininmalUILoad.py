"""
[Shell Export script]

Before running this script make sure you follow following steps:

Step 1: Install Miniconda: https://conda.io/miniconda.html
Step 2: Go to Anaconda Prompt (start-> Anaconda3 -> Anaconda prompt)
Step 3: conda config --add channels conda-forge
Step 4: conda install pyside2

"""

import os
import sys

kPySide2Path =  r'C:\Program Files\Autodesk\Maya2018\Python\Lib\site-packages'
kUiFilePath = os.path.join(os.path.dirname(__file__), 'uiFile.ui')
isMaya = False
sys.path.append(kPySide2Path)

from PySide2 import QtUiTools
from PySide2 import QtGui
from PySide import QtCore
from PySide2 import QtWidgets
from Qt import QtWidgets

try:
    from shiboken2 import wrapInstance
    import maya.cmds as cmds
    import maya.OpenMayaUI as MayaUI
    import maya.cmds as cmds
    isMaya = IsMaya()
except:
    pass



def IsMaya():
    try:
        cmds.about(v=True)
        print "Maya"
        return True
    except:
        print "No maya"
        return False


class LoadTool(QtWidgets.QMainWindow):    
    def __init__(self, uiFilePath):
        self.window = None
        self.app = None
        self.parent = None
        if isMaya:
            self.parent = wrapInstance(long(MayaUI.MQtUtil.mainWindow()), QtWidgets.QMainWindow)
            super(LoadTool, self).__init__(self.parent)

        self.loadUI(uiFilePath, self.parent)
        self.connectInterface(self.window)  
        self.window.show()
        
        if not isMaya:
            sys.exit(self.app.exec_())
    
    '''
    Load's the UI from .ui files
    Paramater: 
        uiFilePath = path of .ui file
        parent (optional) = pass Maya window if working inside Maya.
    '''
    def loadUI(self, uiFilePath, parent=None):
        if parent == None:
            self. app = QtWidgets.QApplication(sys.argv)
        self.window = QtUiTools.QUiLoader().load(uiFilePath, parent)


    def connectInterface(self, window):
        self.window.destroyed.connect(self.onWindowClose)
        self.window.pushButton.clicked.connect(self.onButtonClicked)
            
    def onButtonClicked(self):
        print "Click" 
        self.window.label_connectedDevice.setText("adb")
  
    def onWindowClose(self):
        print "Window Closed"


LoadTool(kUiFilePath)


