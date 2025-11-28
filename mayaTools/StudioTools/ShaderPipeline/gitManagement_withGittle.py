import sys, os, getpass, shutil,subprocess
from _functools import partial
userid = getpass.getuser()
path = '/Users/USERID/src/starts-tools/AssetPipeline/Python/scripts'
path = path.replace("USERID", userid)
sys.path.append(path)

path = '/Users/USERID/src/starts-tools/AssetPipeline/Python/lib/site-packages'
path = path.replace("USERID", userid)
sys.path.append(path)

try:
    from gittle import Gittle
    import config
    print "Modules Imported"
except:
    print "Error : Module import failed"


repo_path = config.repo_path.replace("USERID",userid)
baseDirectory = config.baseDirectory.replace("USERID",userid)


def checkModified(files):
    modifiedFiles = []
    print "Shader Dev Path : " + config.shaderDev_path
    for i in files:
        if((config.shaderDev_path in i) and ".shader" in i and ".meta" not in i):
            modifiedFiles.append(i)
    return modifiedFiles

def copyToAllProjects(files):
    addedShaders = []
    for project in config.project_paths:
        for i in xrange(0,len(files)):
            path, fileName = files[i].rsplit("/",1)
            sourcePath = repo_path + "/" + path
            destinationPath = repo_path + "/" + project + config.shaderDir
            addedShaders.append(project + config.shaderDir + "/" + fileName)
            shutil.copyfile(sourcePath + "/" + fileName, destinationPath + "/" + fileName)
    return addedShaders

def absoluteRepoPath(files):
    for i in xrange(0,len(files)):
        #files[i] = files[i].strip(config.repo_path)
        files[i] = repo_path + "/" + files[i].strip("/")
    return files
        
def loadProject(projectPath):
    printLog("Project Loaded : " + baseDirectory+projectPath)
    os.system(config.unity + " -batchmode -projectPath " + baseDirectory+projectPath + " -nographics -quit")
    
def loadAllProjects():
    for project in config.project_paths:
        loadProject(project)           

def addMetaFiles(projectPath,files):
    for filePath in files:
        filePath = filePath + ".meta"
        if os.path.isfile(filePath): 
            #if (projectPath in filePath and ".meta" in filePath):
            filePath = filePath.replace(baseDirectory,"")
            g.stage(filePath)
            printLog("Meta Added : "+ filePath)
    

def addAllMetaFiles(files):
    for project in config.project_paths:
        addMetaFiles(project,files)      

def printLog(str):
    print str
    global logText
    logText = logText + (str + "\r\n")
    

logText = ""
g = ""
try:
    g = Gittle(repo_path)
except:
    print "Error : Git failed to read repository"

try:
    modifiedFiles = list(g.modified_files)
    addedFiles = list(g.added_files)
    files = modifiedFiles + addedFiles
except:
    print "Error : Modified files could not be read."


addFilesInGit = []
try:
    # Find modified shaders in ShaderDev project
    modifiedShaders = checkModified(files)

    for i in modifiedShaders:
        printLog("Modified Shaders : "  + i)

    addFilesInGit = modifiedShaders
except:
    print "Error : Could not find modified shaders" 

if (len(addFilesInGit)>=1):
    try: 
        # Copy all modified shaders to all other projects
        copiedFiles = copyToAllProjects(modifiedShaders)
        addFilesInGit += copiedFiles
        addFilesInGit = absoluteRepoPath(addFilesInGit)
    except:
        print "Error : Could not copy shaders files to other projects"
    
    for i in copiedFiles:
        printLog("Copied files : " + i)
        

    for filePath in addFilesInGit:
        filePath = filePath.replace(baseDirectory,"")
        g.stage(filePath)
    
    try:    
        # Load projects and generate .meta files     
        loadAllProjects()
    except:
        print "Error : Could not load Unity projects to generate meta files"
    
    try:
        # Add generated .meta files of all projects
        addAllMetaFiles(addFilesInGit)
        printLog("Meta files added")
        #print logText
    except: 
        print "Error : Could not add meta files to git"
else:
    print "No modified shader found - No check-in needed"
   