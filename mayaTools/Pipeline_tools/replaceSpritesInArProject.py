import json
import os,sys, subprocess
import glob
import extractARProject


#Step 1 : Extract AR-project file

def ExtractARProject():
    






def readTexturePackerJson(jsonFilePath):
    fileHandle = open(jsonFilePath,'r')
    jsonContent = fileHandle.read()
    fileHandle.close()

    jsonDict = json.loads(json_data)
    print jsonDict

def RemoveUnusedFiles(origProjFol, optimizedProjFol, fileType):
    fileList = []
    files = os.listdir(dirPath)
    for filePath in files:
        if fileType in filePath:
            fileList.append(filePath)

    
    fileList2 = []
    files = os.listdir(optimizedProjFol)
    for filePath in files:
        if fileType in filePath:
            fileList2.append(filePath)

    notNeeded = []
    for filePath in fileList:
        if not filePath in fileList2:
            notNeeded.append(filePath)

    for filePath in notNeeded:    
        os.remove(os.path.join(origProjFol, filePath))
        print "File Removed : " + filePath

origProjFol = "/Users/chayan/Dropbox (Facebook)/Instagram Designs/0000 - Creative Lab/Design/FaceFilters/MotorBike/Iter_02/MK_BFFmotorBike_R20_v20"
optimizedProjFol = "/Users/chayan/Dropbox (Facebook)/Instagram Designs/0000 - Creative Lab/Design/FaceFilters/MotorBike/copyPaste"
fileType = ".glb"
#RemoveUnusedFiles(origProjFol, optimizedProjFol, fileType)


# Zip project file
parentDir, folderName = origProjFol.rsplit("/",1)
print parentDir + ": Folder : " + folderName
print ("zip -r "+ os.path.join(parentDir, folderName+".fbfxproj") + " " + origProjFol)
print subprocess.Popen("zip -r "+ folderName+".fbfxproj " + origProjFol).stdout.read()