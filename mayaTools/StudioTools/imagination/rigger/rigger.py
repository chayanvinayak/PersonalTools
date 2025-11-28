from pymel.core import *
import pymel.core as pm


path = sys.path  
new_path = "Z:/Art_Tools/python/Libs/2.6/PyQt64bit/Lib/site-packages"
if not (new_path in path):
    sys.path.append(new_path)
try:
    from PyQt4 import QtGui, QtCore, uic

except:
    reportError("\n\npyQT Libraries not loaded\n\n")
sys.path.remove(new_path)


# Path to the Qt Designer UI file
ui_filename = ui_filename = os.path.dirname(__file__).replace("\\", "/") + "/rigger.ui"
form_class, base_class = uic.loadUiType(ui_filename)


# Interface Class
class Rigger(base_class, form_class):
    def __init__(self):
        super(base_class, self).__init__()
        self.setupUi(self)
        self.setObjectName('rigger')
        self.setDockNestingEnabled(True)

# Main
def main ():
    global riggerWin
    riggerWin = Rigger()
    riggerWin.show()
    
    if cmds.dockControl('riggerWin_dock', q=1, ex=1):
        cmds.deleteUI('riggerWin_dock')
    allowedAreas = ['right', 'left']
    renderToolLayout = cmds.paneLayout(configuration='single', width=345)
    docControl = cmds.dockControl('riggerWin_dock', allowedArea=allowedAreas, area='right', content=renderToolLayout, label='rigger')
    cmds.control('rigger', e=True, p=renderToolLayout)

    #print(":" + cmds.control('renderTool', q=True, p=1) + ":")
    while (cmds.control('rigger', q=True, p=1) == ""):
        cmds.control('rigger', e=True, p=floatingLayout)
    
    
    
    
    
    
if __name__ == "__main__":
    main()
