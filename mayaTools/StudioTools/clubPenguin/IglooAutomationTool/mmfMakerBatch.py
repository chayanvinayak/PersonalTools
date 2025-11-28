#-----------------------------------------------------------------------------------------------
# Standalone MMF Exporter Script
# Author : Chayan Vinayak Goswami
#-----------------------------------------------------------------------------------------------

'''
This script is to batch export MMF files from Obj files using Maya Standalone.
As this script uses Maya standalone version, it can only be run with mayapy.exe ( instead of python.exe ) 
This script finds all the .obj files inside the given directory and generates the mmf files.

How to use this script : 

C:\Program Files\Autodesk\Maya2012\bin\mayapy.exe mmfMakerStandalone.py directoryPath

Things needed : 
 1. Z:\Art_Tools\maya\python\clubPenguin\IglooAutomationTool\cpMayafy.py
 2. Z:\Art_Tools\maya\python\clubPenguin\IglooAutomationTool\cpIglooXMLHandler.py
 3. Z:\Art_Tools\maya\python\clubPenguin\cpErrorHandler.py
 4. Z:\Art_Tools\bin
 5. ...
 6. ...

'''


import os,sys,inspect
sys.path.append(r'C:\Program Files\Autodesk\Maya2012\Python\lib\site-packages')
import maya.cmds as cmds
import cpMayafy
import maya.standalone

directory=""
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
    else:
        try:
            cpMayafy.exportSimpleMeshAsset(objPath = objPath,deviceScale=deviceScale,assetType=assetType,save=save)
        except:
            print inspect.stack()
            print "\n\n\n"
            print sys.exc_info()


# 1. Receive commandline arguments
try:
    script,directory,assetType,deviceScale,save =  sys.argv
    objPath = objPath.replace("\\","/")
    print "Object File : " + objPath
except:
    print "Improper Arguments provided to standalone"
    print sys.exc_info()
    
    print "\n\n"

print "Initializing Maya Standalone"
maya.standalone.initialize()
#directory = r'C:\Users\cgoswami\AppData\Roaming\BACON\Local Store\working\ig_building_2_candyigloo\en_US\all_platforms\meshcontent\iosfull'
if directory!="" and os.path.exists(directory):
    for basedir, pathnames, files in os.walk(directory,topdown=True):
        if len(files)>=1:
            for i in xrange(len(files)):
                if ".obj" in files[i]:
                    objPath= basedir +"\\"+ files[i]
                    print "\n\nOBJ File : "+ objPath + "\n\ns"
                    # 2. Start Maya Standalone
                    
                    try:
                        cmds.loadPlugin("Z:/Art_tools/maya/plug-ins/2012x64/AlpineExporter.mll")
                    except:
                        print sys.exc_info() 
                    # 3. Export MMF
                    exportFile(objPath=objPath,deviceScale=deviceScale,assetType=assetType,save=save)
                    exportFile(objPath = objPath)                
                    # 4. Exit Maya Standalone
os._exit(0)
                
                
                