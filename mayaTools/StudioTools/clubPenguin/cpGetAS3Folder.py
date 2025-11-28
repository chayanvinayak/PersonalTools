#####################################################
# Get AS3 Build Folder
# matt.antoski@disney.com
# Get the most recent folder for mesh and animation
#####################################################
import os
import subprocess

class cpGetAS3Folder():
    "gets the most current sprint folder on ware-as3"
    def mapDrive(self):
        if not os.path.exists("W:"):
            try:
                #summary = subprocess.Popen("C:\\Windows\\System32\\net.exe use w: \\\\ware-as3-build\\Documents /user:\\donald Disney15809", shell=True, stdout=subprocess.PIPE)
                summary = subprocess.Popen("C:\\Windows\\System32\\net.exe use w: \\\\10.190.6.223\\assets", shell=True, stdout=subprocess.PIPE)
                out, err = summary.communicate()
            except:
                print("W drive not mapped, please close all open explorer windows and try again.")
                
    def get_immediate_subdirectories(self,dir):
        return [name for name in os.listdir(dir)
                if os.path.isdir(os.path.join(dir, name))]
    
    def getBuildRoot(self):
        self.mapDrive()
        dir = 'W:/'
        subDir = self.get_immediate_subdirectories(dir)               
        sprintFolder = []
        for sd in subDir:
            if sd.split("_")[0] == "Sprint" and sd.split("_")[2] == "SWF" and len(sd.split("_")) == 3:
                sprintFolder.append(sd)
    
        sprintFolder.sort()
        currentSprintFolder = sprintFolder[len(sprintFolder)-1]

        return ('W:/' + currentSprintFolder)

def getMeshFolder(slotName):    
    "returns the mesh subfolder in current Sprint ware-as3-build server"
    f = cpGetAS3Folder()
    root = f.getBuildRoot()
    meshFolder = (root+'/3d/avatars/penguin/mesh/'+slotName+"/")
    return meshFolder

def getAnimationFolder():
    "returns the animation subfolder in current Sprint ware-as3-build server"
    f = cpGetAS3Folder()
    root = f.getBuildRoot()
    animationFolder = (root+'/3d/avatars/penguin/animation/')
    return animationFolder

def getTextureFolder(slotName):
    "returns the texture subfolder in current Sprint ware-as3-build server"
    f = cpGetAS3Folder()
    root = f.getBuildRoot()
    textureFolder = (root+'/3d/avatars/penguin/texture/'+slotName+"/")
    return textureFolder

def getDataFolder():
    "returns the data subfolder in current Sprint ware-as3-build server"
    f = cpGetAS3Folder()
    root = f.getBuildRoot()    
    dataFolder = (root+'/3d/data/')
    return dataFolder

def getRootFolder():
    "returns the current sprint folder"
    f = cpGetAS3Folder()
    root = f.getBuildRoot()
    return root
# LB 10.18.2012
# getMeshFolder(),..etc commands are pegnuin specific
# so I added some puffle specific commands
# we may wish to alter the form to 'getMeshFolder(charType, slotName)'
# in the future

def getPuffleMeshFolder(slotName):    
    f = cpGetAS3Folder()
    root = f.getBuildRoot()
    meshFolder = (root+'/3d/avatars/puffle/mesh/'+slotName+"/")
    return meshFolder

def getPuffleAnimationFolder():
    f = cpGetAS3Folder()
    root = f.getBuildRoot()
    animationFolder = (root+'/3d/avatars/puffle/animation/')
    return animationFolder

def getPuffleTextureFolder(slotName):
    f = cpGetAS3Folder()
    root = f.getBuildRoot()
    textureFolder = (root+'/3d/avatars/puffle/texture/'+slotName+"/")
    return textureFolder