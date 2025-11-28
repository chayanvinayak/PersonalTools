'''
Script : ShaderPipeline Management
Author : Chayan Vinayak Goswami
Copyright : Disney Interactive 
'''

import sys, os, getpass, shutil,subprocess
from _functools import partial
userid = getpass.getuser()


path = '/Users/USERID/src/starts-tools/AssetPipeline/Python/scripts'
path = path.replace("USERID", userid)
sys.path.append(path)
path = '/Users/USERID/src/starts-tools/AssetPipeline/Python/lib/site-packages'
path = path.replace("USERID", userid)
sys.path.append(path)

import config
repoPath = config.repo_path.replace("USERID",userid)
baseDirectory = config.baseDirectory.replace("USERID",userid)

def gitAdd(repoPath, filePath):
    commands = "cd " + repoPath + "\ngit add \""+ filePath + "\""
    result = subprocess.Popen(commands, shell=True, stdout=subprocess.PIPE).stdout.read()    
    return result
    

def checkModified(files):
    modifiedFiles = []
    printLog("Shader Dev Path : " + config.shaderDev_path)
    for i in files:
        if( (config.shaderDev_path in i) and ".shader" in i and ".meta" not in i):
            modifiedFiles.append(i)
    return modifiedFiles

def copyToAllProjects(files):
    addedShaders = []
    for project in config.project_paths:
        for i in xrange(0,len(files)):
            path, fileName = files[i].rsplit("/",1)
            sourcePath = repoPath + "/" + path
            destinationPath = repoPath + "/" + project + config.shaderDir
            addedShaders.append(project + config.shaderDir + "/" + fileName)
            shutil.copyfile(sourcePath + "/" + fileName, destinationPath + "/" + fileName)
    return addedShaders

def absoluteRepoPath(files):
    for i in xrange(0,len(files)):
        files[i] = repoPath + "/" + files[i].strip("/")
    return files
        
def loadProject(projectPath):
    printLog("Project Loaded : " + baseDirectory+projectPath)
    os.system(config.unity + " -batchmode -projectPath " + baseDirectory + projectPath + " -nographics -quit")
    
def loadAllProjects():
    for project in config.project_paths:
        loadProject(project)           

def addProjectFiles(projectPath,repoPath, files):
    for filePath in files:
        #filePath = filePath + ".meta"
        if os.path.isfile(filePath): 
            #if (projectPath in filePath and ".meta" in filePath):
            filePath = filePath.replace(baseDirectory,"")
            gitAdd (repoPath, filePath)
            gitAdd (repoPath, filePath + ".meta")
            printLog("Shader Added : " + filePath)
            printLog("Meta Added   : " + filePath + ".meta")
    

def addAllFiles(files):
    global repo
    for project in config.project_paths:
        addProjectFiles(project,repoPath,files)      

def printLog(str):
    print str
    global logText
    logText = logText + (str + "\r\n")
    

logText = ""
modifiedShaders = []
addFilesInGit = []
commands = "cd "+repoPath+ " \n git status" 
result = subprocess.Popen(commands, shell=True, stdout=subprocess.PIPE).stdout.read()
# Find modified shaders in ShaderDev project
try:
    for i in result.split("\n"):
        if((config.shaderDev_path in i) and ".shader" in i and ".meta" not in i):
            if(":" in i):
                i = i.split(":")[1]
            i = i.strip()
            modifiedShaders.append(i)
            printLog("Modified Shaders : "  + i)
except:
    print "Error : Could not find modified shaders" 


if (len(modifiedShaders) >= 1):
    try: 
        # Copy all modified shaders to all other projects
        copiedFiles = copyToAllProjects(modifiedShaders)
        addFilesInGit += modifiedShaders
        addFilesInGit += copiedFiles
        addFilesInGit = absoluteRepoPath(addFilesInGit)
    except:
        print "Error : Could not copy shader files to other projects"
    
    for i in copiedFiles:
        printLog("Copied files : " + i)
        
    if os.path.isfile(config.unity):
        try:    
            # Load projects and generate .meta files     
            loadAllProjects()
        except:
            print "Error : Could not load Unity projects to generate meta files"
        
        try:
            # Add generated .meta files of all projects
            addAllFiles(addFilesInGit)
            printLog("New/Modified files added")
            #print logText
        except: 
            print "Error : Could not add files to git" 
            print sys.exc_info()
    else:
        print "Error : Could not find Unity (Check Unity Path)"
else:
    print "No modified shader found - No check-in needed"
   