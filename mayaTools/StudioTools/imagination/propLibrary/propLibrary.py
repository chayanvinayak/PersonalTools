import sys, os

'''-------------- Config Section -------------------- '''

propDirectory = 'Z:/ThemePark/maya/scenes/environment/library'
















new_path = "C:/Program Files/Autodesk/Maya2012/Python/lib/site-packages"
path = sys.path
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

new_path = "Z:/Art_Tools/python/Libs/2.6/PyQt64bit/Lib/site-packages"
if not (new_path in path):
    sys.path.append(new_path)
try:
    from PyQt4 import QtGui, QtCore, uic

except:
    reportError.reportError("\n\npyQT Libraries not loaded\n\n" , inspect.stack())
sys.path.remove(new_path)

ui_filename = os.path.dirname(__file__).replace("\\", "/") + "/propLibrary.ui"
form_class, base_class = uic.loadUiType(ui_filename)

class PropLibrary(base_class, form_class):
    def __init__(self):
        super(base_class, self).__init__()
        self.setupUi(self)
        self.setObjectName('propLibrary')
        self.setDockNestingEnabled(True)
        self.connect_interface()
        self.loadUI()
    
    def loadUI(self):
        print "Load"
        list = os.listdir(propDirectory)
        list.sort()
        for item in list:
            self.propItems_listWidget.addItem(item.title())
        
    def create_buttons(self):
        
        lTree = et.parse(btnXml)
        lBtns = lTree.findall("button")
    
        for btn in lBtns:
            btnName = btn.get('name')
            btn = QtGui.QPushButton(btnName)
            btn.setObjectName(btnName)
            QtCore.QObject.connect(btn, QtCore.SIGNAL("clicked()"), self.btnClick_callback)
            self.dynamicButtonsLayout.addWidget(btn)
    def connect_interface(self):
        QtCore.QObject.connect(self.propItems_listWidget, QtCore.SIGNAL("itemSelectionChanged()"), self.selectPropItemType)
        
    def selectPropItemType(self):
        self.items_listWidget.clear()
        indexes = self.propItems_listWidget.selectedIndexes()
        selectedItem = str(self.propItems_listWidget.currentItem().text())
        
        files = os.listdir(propDirectory + "/" + selectedItem)
        for file in files:
            if not "archive" in file.lower():
                fileName = str(file.split(".")[0])
                ''' for removing directoryName and "_" from front of the file
                    eg:
                        Terrains_Large_D.ma => Large_D 
                '''                
                self.items_listWidget.addItem(fileName.lower().replace((selectedItem[0:-1].lower() + "_"), "").title())
                
        
        
        '''
        for dirname, dirnames, filenames in os.walk('Z:/ThemePark/maya/scenes/environment/library'):
            for subdirname in dirnames:
                print subdirname
                print os.path.join(dirname, subdirname)
            for filename in filenames:
                print os.path.join(dirname, filename)
        '''
   


def main():
    global propLibraryWin
    propLibraryWin = PropLibrary()
    propLibraryWin.show()
 
    if cmds.dockControl('propLibraryWin_dock', q=1, ex=1):
        cmds.deleteUI('propLibraryWin_dock')
    allowedAreas = ['right', 'left']
    propLibraryLayout = cmds.paneLayout(configuration='single', width=345)
    docControl = cmds.dockControl('propLibraryWin_dock', allowedArea=allowedAreas, area='right', content=propLibraryLayout, label='propLibrary')
    cmds.control('propLibrary', e=True, p=propLibraryLayout)

    #print(":" + cmds.control('renderTool', q=True, p=1) + ":")
    while (cmds.control('propLibrary', q=True, p=1) == ""):
        cmds.control('propLibrary', e=True, p=floatingLayout)
    #print(cmds.control('renderTool', q=True, p=1))
 
      
if __name__ == "__main__":
    main()
