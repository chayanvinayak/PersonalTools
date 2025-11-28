#####################################
# Club Pengiun Error Handling Wrapper
# matt.antoski@disney.com
#####################################
import maya.cmds as cmds
from time import gmtime, strftime

class cpErrorHandler():
    "object to handle errors"
    
    def dialog(self,errorMessage):
        cmds.confirmDialog( title='Error', message=errorMessage, button=['OK'])
    def runtimeError(self,errorMessage):
        cmds.error("**Error:" + errorMessage)
    def warningMessage(self,warningMessage):
        "warning message"
        cmds.warning(warningMessage)
    def printError(self,errorMessage):
        "print the error"
    def logFile(self, message, suffixString, filePath):
        "log the error"
        dateTime = strftime("%Y-%m-%d %H:%M:%S", gmtime())
        filePath.write("----Logged----  %s"%dateTime)
        filePath.write(message)
    
def cpError(errorMessage=None, cfmdialog=True, logDirectory=None, runtimeError=False):
    "error call"
    if errorMessage:
        f = cpErrorHandler()
        if cfmdialog:
            f.dialog(errorMessage)
        if logDirectory:
            f.logFile(errorMessage, "**Error:", logDirectory)
        if runtimeError:
            f.runtimeError(errorMessage)
        else:
            print ("**Error:" + errorMessage)
        return True
    else:
        return False
        
def cpWarning(message=None, cfmdialog=True, logDirectory=None):
    "warning call"
    if message:        
        f = cpErrorHandler()
        f.warningMessage(message)
        if cfmdialog:
            f.dialog(message)
        if logDirectory:            
            f.logFile(message, "**Warning:",logDirectory)
        return True
    else:
        return False
        
def cpLog(message, logDirectory=None):
    "log call"
    if message:
        f = cpErrorHandler()
        f.logFile(message, "**General:", logDirectory)
        return True
    else:
        return False
        

