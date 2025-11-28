#-----------------------------------------------------------------------------------------------
# Standalone MMF Exporter Script
# Author : Chayan Vinayak Goswami
#-----------------------------------------------------------------------------------------------

"""
This script is to generate MMF files from Obj files using Maya Standalone.
As this script uses Maya standalone version, it can only be run with mayapy.exe ( instead of python.exe ) 

How to use this script : 

C:\Program Files\Autodesk\Maya2012\bin\mayapy.exe mmfMakerStandalone.py objPath deviceScale assetType save

eg:
C:\Program Files\Autodesk\Maya2012\bin\mayapy.exe mmfMakerStandalone.py C:\objPath\objFile.obj  1.0 "manyMesh" 1

 
eg : Many Mesh
C:\Users\cgoswami>"C:\Program Files\Autodesk\Maya2012\bin\mayapy.exe" "Z:\Art_Tools\maya\python\clubPenguin\IglooAutomationTool\mmfMakerStandalone.py" "C:\Users\cgoswami\AppData\Roaming\BACON\Local Store\working\ig_furniture_360_clam_room\en_US\all_platforms\meshcontent\igloofurnitureios\flacontent\ig_furniture_360_clam_room" "manyMesh" 1.0 1

eg : Simple
C:\Users\cgoswami>"C:\Program Files\Autodesk\Maya2012\bin\mayapy.exe" "Z:\Art_Tools\maya\python\clubPenguin\IglooAutomationTool\mmfMakerStandalone.py" "C:\Users\cgoswami\AppData\Roaming\BACON\Local Store\working\ig_furniture_132_fireplace_wall\en_US\all_platforms\meshcontent\igloofurniturewl\flacontent\ig_furniture_132_fireplace_wall\ig_furniture_132_fireplace_wall_r1_v1_0000.obj" "simple" 1.0 1



Arguments :

1.    ObjPath: Path to .obj file


2.    assetType: is a string argument. It can have following three values.
        a.    'simple'
        b.    'megaMesh'
        c.    'manyMesh'

3.    deviceScale: Is a numeric argument.
        a.    1.0    = ZOOM_HD
        b.    0.6666 = ZOOM_WEBLARGE
        c.    0.463  = ZOOM_WEBSMALL
        d.    0.592  = ZOOM_IPAD2
        e.    1.185  = ZOOM_IPAD3
    
4.    save: is a numeric argument.
        a.    1 : If user wants to save maya file
        b.    0 : If user doesn't want to save maya file





Things needed : 
 1. Z:\Art_Tools\maya\python\clubPenguin\IglooAutomationTool\cpMayafy.py
 2. Z:\Art_Tools\maya\python\clubPenguin\IglooAutomationTool\cpIglooXMLHandler.py
 3. Z:\Art_Tools\maya\python\clubPenguin\cpErrorHandler.py
 4. Z:\Art_Tools\bin
 5. ...
 6. ...

"""


import os,sys,inspect
sys.path.append(r'C:\Program Files\Autodesk\Maya2012\Python\lib\site-packages')
os.environ['MAYA_PLUG_IN_PATH'] = os.path.dirname(__file__)
import maya.cmds as cmds
import cpMayafy
reload(cpMayafy)
import maya.standalone

objPath=""
mmfFilePath = ""
save = 0
deviceScale = ""
assetType = ""
def exportFile(objPath="",mmfPath="",deviceScale="",assetType="",save=1):
    global mmfFilePath
    print "Asset Type : "+ assetType
    if assetType=="manyMesh":
        # I am adding dirPath just for user readability bcz the path passed to exportManyMeshAsset() is the directory path not file path.
        dirPath = objPath
        try:
            cpMayafy.exportManyMeshAsset(dir = dirPath,deviceScale=deviceScale,assetType=assetType,save=save)
        except:
            print inspect.stack()
            print "\n\n\n"
            print sys.exc_info()
            
    elif assetType=="megaMesh":
        try:
            cpMayafy.exportMegaMeshAsset(objPath = objPath,deviceScale=deviceScale,assetType=assetType,save=save)
        except:
            print inspect.stack()
            print "\n\n\n"
            print sys.exc_info()        
        
    else:
        try:
            cpMayafy.exportSimpleMeshAsset(objPath = objPath,deviceScale=deviceScale,assetType=assetType,save=save)
        except:
            print inspect.stack()
            print "\n\n\n"
            print sys.exc_info()

# 1. Receive commandline arguments
try:
    script,objPath,assetType,deviceScale,save =  sys.argv
    objPath = objPath.replace("\\","/")
    print "Object File : " + objPath
except:
    print "Improper Arguments provided to standalone"
    print sys.exc_info()
    
    print "\n\n"

print "Initializing Maya Standalone"
# 2. Start Maya Standalone
maya.standalone.initialize()
try:
    cmds.loadPlugin("AlpineExporter.mll")
except:
    print sys.exc_info() 

# 3. Export MMF
try:
    exportFile(objPath = objPath,mmfPath = mmfFilePath,deviceScale=deviceScale,assetType=assetType,save = save)
except:
    print "Process Failed"

    
# 4. Exit Maya Standalone
os._exit(0)

