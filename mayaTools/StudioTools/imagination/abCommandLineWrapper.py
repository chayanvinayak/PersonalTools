#import maya.standalone
import time,sys,os
import subprocess
sys.path.append(r'Z:\Art_Tools\maya\python\imagination')
import alienbrainCommandLine
ab = alienbrainCommandLine.Alienbrain(serverName="vidia",projectName="pim")
#for i in xrange(0,len(sys.argv)):
#    print sys.argv[i]
command = sys.argv[1]
filePath = sys.argv[2]
property = sys.argv[3]
argument = sys.argv[4]
'''
try:
    property = sys.argv[3]
except:
    pass

try:
    argument = sys.argv[4]
except:
    pass
'''
try:
    if command == "getVersionNumber":
        print ab.getVersionNumber(filePath)
        
    if command == "getVersion":
        print ab.getVersion(filePath,property,None)
        
    if command == "getWorkspacePath":    
        print ab.getWorkspacePath(filePath)
    
    if command == "checkIn":
        ab.checkIn(filePath)
    
    if command == "checkOut":
        ab.checkOut(filePath)

    if command == "compareFile":
        ab.compare(filePath)
        
            
    if command == "undoCheckOut":
        ab.undoCheckOut(filePath)
        
    if command == "getLatest":
        print ab.getLatest(filePath, '')    
            
    if command == "getProperty":
        print ab.getProperty(filePath, property)    
        
    if command == "getServerVersionNumber":
        print ab.getProperty(filePath, property)

    if command == "getCurrentUserLock":
        print ab.getProperty(filePath,'Locked By')
    
    if command == "getVersionInfo":
        print ab.getProperty(filePath,'VersionControl_User')+","+ ab.getProperty(filePath,'VersionControl_Comment')+","+ ab.getProperty(filePath,'VersionControl_Time')
    
    if command == "importFolderStructure":
        print ab.importFolder(filePath,comment=property)

    if command == "importNew":
        print ab.importFolder(filePath,comment=property)


    if command == "renameFile":
        lockedBy = ab.getProperty(filePath,'Locked By')
        if not lockedBy == None:
            abUser = ab.getProperty(filePath,'UserName')
            if abUser != lockedBy:
                print 'AB_ERROR_LOCKED'
            else:
                print ab.renameFile(filePath,argument)
    
    if command == "moveFile":
        lockedBy = ab.getProperty(filePath,'Locked By')
        if not lockedBy == None:
            abUser = ab.getProperty(filePath,'UserName')
            if abUser != lockedBy:
                print 'AB_ERROR_LOCKED'
            else:
                print ab.moveFile(filePath,argument)            
           
    

except:
    print sys.exc_info()

#filePath = 'stressTesting/testScene.ma'
#localPath = "Z:/pim/" + filePath

