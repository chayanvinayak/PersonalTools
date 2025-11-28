##############################################################
##
##
##
##
##
##
##
##
###############################################################

try:
    from PyQt4 import QtGui, QtCore, uic, QObject
    import sys, string, os
    sys.path.append(string.capwords(os.path.dirname(__file__).replace("\\", "/"), "/"))
    sys.path.append(string.capwords(os.path.dirname(__file__).replace("\\", "/"), "/") + "/p4python/lib.win32-2.6")
    #from PyQt4 import QtGui, QtCore, uic, QtWebKit
    from pymel.core import *
    import pymel.core as pm
    import maya.cmds as cmds
    import maya.mel as mel     
    import subprocess
    from P4 import P4, P4Exception
    
except:
    print "Libraries not found"

ui_filename = os.path.dirname(__file__).replace("\\", "/") + "/renderFarm.ui"
print(os.path.dirname(__file__).replace("\\", "/") + "/renderFarm.ui")
form_class, base_class = uic.loadUiType(ui_filename)
filePath = "Z:/renderfarm.txt"

def readFileInfo(fileFullPath=""):
    file = ""
    fileFullPath = ""
    fileName = ""
    fileExt = ""
    directoryPath = ""   
    if fileFullPath == "":
        fileFullPath = cmds.file(q=True, sn=True)
        if not (fileFullPath == ""):      
            file = fileFullPath.split("/")[len(fileFullPath.split("/")) - 1]
            fileName = file.split(".")[0]
            fileExt = file.split(".")[1]
            directoryPath = (cmds.file(q=True, sn=True)).replace(cmds.file(q=True, sn=True, shn=True), "")
        
    fileDictionary = {'fileName':fileName, 'fileExt':fileExt, 'fileDirectory':directoryPath, 'filePath': fileFullPath }
    return(fileDictionary)
fileInfo = readFileInfo()

class RenderFarm(base_class, form_class):
    def __init__(self):
        super(base_class, self).__init__()
        self.setupUi(self)
        self.setObjectName('renderFarm')
        self.setDockNestingEnabled(True)
        self.connect_interface()
        self.refreshParallaxList()
        self.sendMessage = ""
        self.parallaxImages_listWidget.setCurrentRow(0)
    
    def connect_interface(self):
        print("Render Farm")
        
        QtCore.QObject.connect(self.refreshParallaxImages_btn, QtCore.SIGNAL("clicked()"), self.refreshParallaxList)
        QtCore.QObject.connect(self.sendAllLayers_btn, QtCore.SIGNAL("clicked()"), self.sendAll)
        QtCore.QObject.connect(self.sendScene_btn, QtCore.SIGNAL("clicked()"), self.sendScene)
        
        
    def sendSelected(self):
        items = ""
        indexes = self.parallaxImages_listWidget.selectedIndexes()
        for index in indexes:
            item = str(self.parallaxImages_listWidget.item(index.row()).text())
            items += "," + item
            
        self.sendMessage = fileInfo['filePath'] + "|"
        self.sendMessage += items
        print self.sendMessage
        
    def sendAll(self):
        items = ""
        self.parallaxImages_listWidget.selectAll()
        self.sendSelected()    
        


    
    def sendScene(self):
        self.sendSelected()
        if self.sendMessage == "":
            error("Please first select the layers.")
        print self.sendMessage
        
        fout = open(filePath, "a")
        self.sendMessage.replace("|,", "|")
        fout.write(self.sendMessage)
        fout.close()
        
    
    def refreshParallaxList(self):
        #self.parallaxImages_listWidget.addItem("One")
        self.parallaxImages_listWidget.clear()
        groupNodes = self.getParallaxLayers()
        groupNodes.sort()       
        for group in groupNodes:
            self.parallaxImages_listWidget.addItem(group)    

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





def main():
    global ui
    ui = RenderFarm()
    ui.show()
    if dockControl('ui_dock', q=1, ex=1):
        deleteUI('ui_dock')
    floatingLayout = paneLayout(configuration='single', width=345)
    docControl = dockControl('ui_dock', area='right', content=floatingLayout, label='renderFarm')
    control('renderFarm', e=True, p=floatingLayout)
    
if __name__ == "__main__":
    main()       
