import sys
sys.path.append("/Users/goswc001/Dropbox/ZbrushFile/TransferMap/paloAlto/ShaderPipeline/")


import sys, os, getpass, shutil,subprocess
import config

from _functools import partial
userid = getpass.getuser()

def sanityCheck():
    repoPath = config.repo_path.replace("USERID",userid)
    baseDirectory = config.baseDirectory.replace("USERID",userid)
    
    shaderDevDir = baseDirectory +  config.shaderDev_path
    
    commands = "cd " + shaderDevDir + "\n"  + "ls *.shader"
    shaderDevShaders = subprocess.Popen(commands, shell=True, stdout=subprocess.PIPE).stdout.read()   
    
    for path in config.project_paths:  
        commands = "cd " + baseDirectory + path + "/Assets/_shaders"+ "\n"  + "ls *.shader"
        shaders = subprocess.Popen(commands, shell=True, stdout=subprocess.PIPE).stdout.read()
        for i in shaderDevShaders.split("\n"):
            if (i not in shaders):
                destinationPath = baseDirectory + path + "/" + i
                sourcePath = shaderDevDir + "/" + i
                print ("Copy : "+ sourcePath + " - to : " + destinationPath)
                shutil.copyfile(sourcePath , destinationPath )
                
    loadAllProjects()
                
def loadAllProjects():
    for project in config.project_paths:
        loadProject(project)   
        
def loadProject(projectPath):
    printLog("Project Loaded : " + baseDirectory+projectPath)
    os.system(config.unity + " -batchmode -projectPath " + baseDirectory + projectPath + " -nographics -quit")
    
    