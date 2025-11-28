#################################################
#
#          Club Penguin Data Updation Tool
#          _______________________________
#
#          Author : Chayan Goswami
#          email  : chayan.goswami@disney.com
#          Date of Creation : 12/05/2012
#
###################################################

# Always import xml.etree.ElementTree if you are using PyQt4 and creating .exe using py2exe
import xml.etree.ElementTree 
import sys
'''
import PyQt4
print "\n\n\n\n"
print reload(PyQt4)
print "\n\n\n\n"
'''
try:
    import sys, os, json, re
    import subprocess, stat, shutil, inspect
    import math
    import datetime
    from time import gmtime, strftime, ctime, strptime
except:
    print "Library not loaded"

new_path = "C:/Program Files (x86)/Autodesk/Maya2012/Python/lib/site-packages"
if not (new_path in sys.path):
    sys.path.append(new_path)
try:
    import maya.cmds as cmds
    import maya.mel as mel
    import maya.OpenMaya as OpenMaya
except:
    print "Maya Library not loaded"

try:    
    sys.path.remove("C:/Program Files/Autodesk/Maya2012/Python/lib/site-packages")
except:
    pass

new_path = "Z:/Art_Tools/Maya/python/libraries"
if not (new_path in sys.path):
    sys.path.append(new_path)
try:
    import AlienbrainMaya
except:
    print "AlienbrainMaya Library not loaded"


''' Finding Platform information '''
    
platform = ''
try:
    print cmds.about(version=True)
    platform = 'maya'
except:
    platform = 'standalone'

frozen = getattr(sys, 'frozen', '')
directory = ""
if not frozen:
    #print os.path.dirname(__file__)
    directory = os.path.dirname(__file__).replace("\\", "/") 
    if directory == "":
        directory = r'Z:\Art_Tools\maya\python\imagination\RenderTool'
elif frozen in ('dll', 'console_exe', 'windows_exe'):
    directory = os.path.dirname(sys.executable).replace("\\", "/") 

elif frozen in ('macosx_app',):
    directory = os.environ['RESOURCEPATH'].replace("\\", "/") 
    
ui_filename = directory + "/cpinventory.ui"
sys.path.remove(new_path)


'''
Checking if script is running in Maya. 
If yes:
        then add a system path of Pytho64bit library 
otherwise:
        use the Pyqt4 32bit library installed in "libs" folder of Python32bit

if any library is installed in "lib" folder of Python, there is no need to add path of that library in the sys.path

'''
if platform == 'maya':
    new_path = "Z:/Art_Tools/python/Libs/2.6/PyQt64bit/Lib/site-packages"
    if not (new_path in sys.path):
        sys.path.append(new_path)
try:
    from PyQt4 import QtCore
    print "PyQt4 QtCore Loaded"
except:
    print sys.exc_info()
    print "\nPyQt QtCore Library not loaded\n\n"
try:
    from PyQt4 import QtGui
    print "PyQt QtGui Library loaded"
except:
    print sys.exc_info()
    print "\nPyQt  QtGui Library not loaded\n\n"  
try:
    from PyQt4 import uic
except:
    print sys.exc_info()
    print "\nPyQt Uic Library not loaded\n\n"
        
    
form_class, base_class = uic.loadUiType(ui_filename)
try:
    sys.path.remove(new_path)
except:
    pass

''' Finding out if application running in Maya or Standalone '''

#
#  Make sure that following name matches 
#
#    <class>SAME_NAME</class>                        -- line from .ui file
#    <widget class="QMainWindow" name="SAME_NAME">   -- line from .ui file
#   
#   self.setObjectName('SAME_NAME')
#   cmds.control('SAME_NAME', e=True, p=renderToolLayout)
#   


# Importing IconRender tool
try:
    AlienbrainMaya.getLatest(r'Z:\Art_Tools\maya\python\clubPenguin\cpIconRender.py')
except:
    print "Could not sync Icon Render script"
sys.path.append(r'Z:\Art_Tools\maya\python\clubPenguin')
import cpIconRender as iconRender
reload(iconRender)

  
global jsonData 
global meshFilePathList
meshFilePathList=[]
global textureFilePathList
textureFilePathList=[]
global texFileList
texFileList=[]


class CP_inventory_autodesk(base_class, form_class):     
    def __init__(self):
        super(base_class, self).__init__()
        self.setObjectName('CP_inventory_autodesk')
        QtGui.QMainWindow.__init__(self)
        self.setDockNestingEnabled(True)
        self.setupUi(self)
        self.connect_interface()



    def connect_interface(self):
        print("Club Penguin Inventory")
        #self.tableWidget_id.resizeColumnsToContents()


def main(): 
    if platform == 'maya':
        print "Maya Version"
        #global CP_inventory_autodeskWin        
        CP_inventory_autodeskWin = CP_inventory_autodesk()
        if cmds.dockControl('CP_inventory_autodeskWin_dock', q=1, ex=1):
            cmds.deleteUI('CP_inventory_autodeskWin_dock')
        allowedAreas = ['right', 'left']        
        renderToolLayout = cmds.paneLayout(configuration='single', width=345)        
        docControl = cmds.dockControl('CP_inventory_autodeskWin_dock', allowedArea=allowedAreas, area='right', content=renderToolLayout, label='CP_inventory_autodesk')
        cmds.control('CP_inventory_autodesk', e=True, p=renderToolLayout)

    elif platform == 'standalone':
        print "Standalone Version"
        app = QtGui.QApplication(sys.argv)
        win = CP_inventory_autodesk()
        win.show()
        sys.exit(app.exec_())


#if __name__ == "__main__":
#    main()
    
