import sys, os
path = sys.path
try:
    import sys 
    import subprocess, stat, shutil
    import math
    import datetime
    from time import gmtime, strftime, ctime, strptime
except:
    print "Library not loaded"

new_path = "C:/Program Files/Autodesk/Maya2012/Python/lib/site-packages"
if not (new_path in path):
    sys.path.append(new_path)
try:
    import maya.cmds as cmds
    import maya.mel as mel
    #import maya.OpenMaya as OpenMaya
    #import pymel.core as pm 
except:
    print "Library not loaded"


new_path = "Z:/Art_Tools/python/Libs/2.6/PyQt64bit/Lib/site-packages"
if not (new_path in path):
    sys.path.append(new_path)
try:
    #from PyQt4.QtGui import *
    #from PyQt4.QtCore import *
    #from PyQt4 import uic
    from PyQt4 import QtGui, QtCore, uic
except:
    print sys.exc_info()
    print "\nPyQt Library not loaded"

#from qt import *
#from form1 import *

ui_filename = os.path.dirname(__file__).replace("\\", "/") + "/cpinventory.ui"
print ui_filename
form_class, base_class = uic.loadUiType(ui_filename)


''' Finding out if application running in Maya or Standalone '''
maya = False
standalone = False
try:
    if cmds.about(version=True):
        maya = True
        standalone = False
except:
    maya = False
    standalone = True
#
#  Make sure that following name matches 
#
#    <class>SAME_NAME</class>                        -- line from .ui file
#    <widget class="QMainWindow" name="SAME_NAME">   -- line from .ui file
#   
#   self.setObjectName('SAME_NAME')
#   cmds.control('SAME_NAME', e=True, p=renderToolLayout)
#   
  
class CP_inventory(base_class, form_class):     
    def __init__(self):
        super(base_class, self).__init__()
        self.setObjectName('cp_Inventory')
        QtGui.QMainWindow.__init__(self)
        self.setDockNestingEnabled(True)
        self.setupUi(self)
        #self.ui = uic.loadUi(ui_filename)
        #self.ui.show()
        self.connect_interface()



    def connect_interface(self):
        print("Club Penguin Inventory")
        QtCore.QObject.connect(self.pushButton_load, QtCore.SIGNAL("clicked()"), self.loadFile)

    def loadFile(self):
        if str(self.lineEdit_filepath.text()) == "":
            fd = QtGui.QFileDialog()
            fileDirectory = fd.getExistingDirectory().replace("\\", "/")
            print fileDirectory
        '''
        try:
            fd.setDirectory(renderFolder)
        except:
            pass 
        directoryPath = fd.getExistingDirectory().replace("\\", "/")
        self.assetFolderPath_lineEdit.setText(directoryPath) 
        '''   
 
def main(): 
    if maya:
        global cp_InventoryWin
        cp_InventoryWin = CP_inventory()
        if cmds.dockControl('cp_InventoryWin_dock', q=1, ex=1):
            cmds.deleteUI('cp_InventoryWin_dock')
        allowedAreas = ['right', 'left']
        renderToolLayout = cmds.paneLayout(configuration='single', width=345)
        docControl = cmds.dockControl('cp_InventoryWin_dock', allowedArea=allowedAreas, area='right', content=renderToolLayout, label='cp_Inventory')
        try: 
            cmds.control('cp_Inventory', e=True, p=renderToolLayout)
        except:
            print sys.exc_info()
            pass

        '''  To fix maya bug where Maya does not dock the windows properly '''
        currentParent = cmds.control('cp_Inventory', q=True, p=1)
        while (currentParent.split("|")[len(currentParent.split("|")) - 1] in renderToolLayout):
            if cmds.dockControl('cp_InventoryWin_dock', q=1, ex=1):
                cmds.deleteUI('cp_InventoryWin_dock')
            allowedAreas = ['right', 'left']
            renderToolLayout = cmds.paneLayout(configuration='single', width=345)
            docControl = cmds.dockControl('cp_InventoryWin_dock', allowedArea=allowedAreas, area='right', content=renderToolLayout, label='cp_Inventory')
            cmds.control('cp_Inventory', e=True, p=renderToolLayout)
  
    elif standalone:
        print "Standalone Version"
        app = QtGui.QApplication(sys.argv)
        win = CP_inventory()
        win.show()
        sys.exit(app.exec_())
        
    
if __name__ == "__main__":
    main()
    
