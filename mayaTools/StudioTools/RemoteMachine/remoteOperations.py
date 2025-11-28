import subprocess, sys, os

userId = "start-ts"
password = "Disney0305"
machineIP = "10.217.128.212"

filePath = r"/Users/goswc001/src/PreviewApp/Python/buildAsset.py"


def remoteRunFile(machineIP, userId, pasword, filePath):
    command = ""
    
    if ("posix" in os.name):
        command = ""
    if ("nt" in os.name):
        command = "\"C:\Program Files (x86)\WinSCP\winscp.com\" " + userId + ":" + password +"@" + machineIP+ " /command \"call "+  " python " + destinationFile +"\""
    
    
    "C:\Program Files (x86)\WinSCP\winscp.com" goswc001:February262013@10.217.128.224 /command "call python /Users/goswc001/src/PreviewApp/Python/buildAsset.py"
    result = subprocess.Popen(commands, shell=True, stdout=subprocess.PIPE).stdout.read()

    #commands = "sshpass -p " + password + " ssh -o StrictHostKeyChecking=no " + userId + "@" + machineIP
    #result = subprocess.Popen(commands, shell=True, stdout=subprocess.PIPE).stdout.read()    
    
    
def remoteCopy(machineIP, userId, sourceFile, destinationFile):
    if not os.path.exists(sourceFile):
        print sourceFile +"\n Does not exist"
        return
    
    command = ""
    
    if ("posix" in os.name):
        command = ""
    if ("nt" in os.name):
        command = "\"C:\Program Files (x86)\WinSCP\winscp.com\" " + userId + ":" + password +"@" + machineIP+ " /command \"put "+ sourceFile.replace("/","\\") + " " + destinationFile +"\""
    
    result = subprocess.Popen(commands, shell=True, stdout=subprocess.PIPE).stdout.read()