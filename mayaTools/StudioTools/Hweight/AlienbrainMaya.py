#   Python Module for simple Alienbrain commands from inside Maya
#
#   Copyright (C) 2011 Disney Online Studios
#   written by Andy Kelts
#   Andrew.Kelts@disney.com


import maya.cmds as cmds
import maya.mel as mel
import os, sys, shutil
import string
from time import gmtime, strftime, ctime, strptime
checkInLogFile = "Y:/renderFarm/checkInlog.csv"

def getPluginName():
    version = cmds.about(version=True)
    if version[0:4] == '2008' and version[-3:] == 'x64':
        return 'Alienbrain for Maya2008_x64'
    elif version[0:4] == '2008':
        return 'Alienbrain for Maya2008'
    elif version[0:4] == '2012' and version[-3:] == 'x64':
        return 'Alienbrain for Maya2012_x64'
    elif version[0:4] == '2012':
        return 'Alienbrain for Maya2012'
    return None

def loadPlugin(plugin=None):
    if plugin:
        cmds.loadPlugin(plugin, quiet=True)
        return cmds.pluginInfo(plugin, query=True, loaded=True)
    return None

# #####################################################
# return the version of the file on the server
# #####################################################
def getServerVersionNumber(filePath):
    version = mel.eval('abGetProperty "' + filePath + '" -n "NxN_VersionNumber"')
    if version[0] == '1':
        return int(version[1])
    return None

# #####################################################
# return the version of the file on the client
# #####################################################
def getLocalVersionNumber(filePath):
    version = mel.eval('abGetProperty "' + filePath + '" -n "NxNWorkspace_LocalVersionNumber"')
    if version[0] == '1':
        return int(version[1])
    return None

# #####################################################
# return the Alienbrain path of a file
# returns False is the plugin could not be loaded
# #####################################################
def getABPath(filePath):
    if not loadPlugin(getPluginName()):
        return False
    abPath = mel.eval('abMapPath "' + filePath + '"')
    if abPath[0] == '1':
        return str(abPath[1])
    return False

# #####################################################
# flush the cached information about a file
# #####################################################
def flush(filePath):
    return int(mel.eval('abFlush "' + filePath + '" -r 0 -f 3')[0])

# #####################################################
# return the user that currently has a file checked out
# #####################################################
def getCurrentUserLock(filePath):
    if getABPath(filePath):
        locked = mel.eval('abGetProperty "' + filePath + '" -n "Locked By"')
        if locked[0] == '1' and not locked[1] == '':
            return locked[1]
    return None
    
# #####################################################
# get information about a specific version of a file
# #####################################################
def getVersionInfo(filePath, version=0):
    print('** Alienbrain Get Version Info ' + str(version) + ': ' + filePath)
    if getABPath(filePath):
        if version == 0:
            version = getServerVersionNumber(filePath)
            print version
        if version == None:
            version = 0
        versionPath = filePath + '/History/' + str(version - 1)
        user = mel.eval('abGetProperty "' + versionPath + '" -n "VersionControl_User"')
        if user[0] == '0':
            user[1] = None
        comment = mel.eval('abGetProperty "' + versionPath + '" -n "VersionControl_Comment"')
        if comment[0] == '0':
            comment[1] = None
        ci_time = mel.eval('abGetProperty "' + versionPath + '" -n "VersionControl_Time"')
        if ci_time[0] == '0':
            ci_time[1] = None
        return (user[1], comment[1], ci_time[1])
    return None

# #####################################################
# rename a file
# #####################################################
def renameFile(filePath, newName=None, showDialog=0, co_failed=1, co_mult=2):
    print('** Alienbrain Rename: ' + filePath)
    print('                  to: ' + newName)
    if getABPath(filePath) and newName:
        flush(filePath)
        lockedBy = getCurrentUserLock(filePath)
        if not lockedBy == None:
            abUser = mel.eval('abGetProperty "' + filePath + '" -name "UserName"')
            if abUser[1] != lockedBy:
                print('**\tUnable to rename: ' + filePath + '. Currently checked out by ' + lockedBy)
                return False
        command = 'abRunCommand "' + filePath + '" -o Rename -p "Name=' + newName + '"'
        command += ' -p "ShowDialog=' + str(showDialog) + '"'
        command += ' -r "CheckOut_Failed=' + str(co_failed) + '"'
        command += ' -r "MultipleCheckOut=' + str(co_mult) + '"'
        result = mel.eval(command)
        if result[0] == '0':
            print('**\tFailed: Unknown Error')
            return False
        print('**\tSuccess!')
        return True
    return False
        
# #####################################################
# get the latest version of a file
# #####################################################
def getLatest(filePath, showDialog=0, force="false"):
    print('** Alienbrain Get Latest: ' + filePath)
    if getABPath(filePath):
        command = 'abRunCommand "' + getABPath(filePath) + '" -o GetLatest'
        command += ' -p "ShowDialog=' + str(showDialog) + '"'
        command += ' -p "ForceLatestVersion=' + str(force) + '"'
        result = mel.eval(command)
        if result[0] == '1':
            print('**\tSuccess!')
            return True
    return False

# #####################################################
# get a specific version of a file
# #####################################################
def getVersion(filePath, version=0, dest=None, showDialog=0):
    print('** Alienbrain Get Version ' + str(version) + ': ' + filePath)
    if getABPath(filePath):
        if version > getServerVersionNumber(filePath) or version < 1:
            # If the file doesn't have enough versions for what is being asked
            print '**\tSupplied version does not exist. Getting latest version instead.'
            return getLatest(filePath)
        else:
            # Getting a specific version is as simple as adding /History/VersionNum where VersionNum is 0-based
            command = 'abRunCommand "' + getABPath(filePath) + '/History/' + str(version - 1) + '" -o VC_GetVersion'
            command += ' -p "ShowDialog=' + str(showDialog) + '"'
            if dest:
                command += ' -p "DestinationPath=' + dest + '"'
            else:
                command += ' -p "UseOrigPath=1"'
            # print command
            result = mel.eval(command)
            if result[0] == '0':
                print('**\tFailed: ' + result[1])
                return False
            print('**\tSuccess!')
            return True
    return False
    
# #####################################################
# if file is checked in to Alienbrain, check it out
# #####################################################
def checkOutFile(filePath, comment='Automated check-out', forceOverwrite=0, co_failed=1, co_mult=2, multipleCheckOut=1, overwrite=0):
    # if file exists on drive
    ''' If file exists on Drive 
            If file exists on Server
                If file is already checked-out
    '''
    flush(filePath)
    result = ""
    if os.path.exists(filePath):
        result = mel.eval("abGetProperty \"" + filePath + "\" -name \"Username\" ")
        if result[1] == "Object not found in database!" or result[1] == "Incorrect function":
            print("File does not exist on Server/Alienbrain, doesn't need to be checked-out.") 
            result = "File does not exist on Server/Alienbrain, doesn't need to be checked-out."   
        else:
            print filePath + " : Exists on Drive and Server"
            '''
            if forceOverwrite:
                result = mel.eval("abRunCommand \"" + filePath + "\" -o \"CheckOut\" -p \"Comment=Checked out by MEL Script\" -p \"ShowDialog=0\" -p \"GetLocal=0\" -p \"AllowMultipleCheckout=" + str(multipleCheckOut) + "\" -p \"OverwritePolicy=1\" -p \"OverwritePolicyWriteable=1\" -r \"CheckOut_Failed=1\" ")
            else:
                 result = mel.eval("abRunCommand \"" + filePath + "\" -o \"CheckOut\" -p \"Comment=Checked out by MEL Script\" -p \"ShowDialog=0\" -p \"GetLocal=0\" -p \"AllowMultipleCheckout=" + str(multipleCheckOut) + "\" -r \"CheckOut_Failed=1\" ")
            '''
            result = mel.eval("abRunCommand \"" + filePath + "\" -o \"CheckOut\" -p \"Comment=Checked out by MEL Script\" -p \"ShowDialog=0\" -p \"GetLocal=0\" -p \"AllowMultipleCheckout=" + str(multipleCheckOut) + "\" -p \"OverwritePolicy=1\" -p \"OverwritePolicyWriteable=1\" -r \"CheckOut_Failed=1\" -r \"MultipleCheckOut=" + str(multipleCheckOut) + "\" ")   
            #print str(result) + " " + str(filePath) + " checked out" 
            #result = mel.eval("abRunCommand \"" + filePath + "\" -o \"CheckOut\" -p \"Comment=Checked out by MEL Script\" -p \"ShowDialog=0\" -r \"CheckOut_Failed=1\" ")
    else:
        print(filePath + " : does not exist on drive")
        result = filePath + " : does not exist on drive"
    return result

# #####################################################
# if file is checked out by Alienbrain, undo check-out
# #####################################################
def undoCheckOutFile(filePath, updatePolicy=4, showDialog=0, leaveLocal=2):
    print("** Alienbrain Undo Check-Out: " + filePath)
    if getABPath(filePath):
        lockedBy = getCurrentUserLock(filePath)
        if not lockedBy == None:
            abUser = mel.eval('abGetProperty "' + filePath + '" -name "UserName"')
            if abUser[1] != lockedBy:
                print('**\tFail: Currently checked out by ' + lockedBy)
                return False
            elif abUser[1] == lockedBy:
                command = 'abRunCommand "' + filePath + '" -o UndoCheckOut'
                command += ' -p "ShowDialog=0"'
                command += ' -p "UpdatePolicy=' + str(updatePolicy) + '"'
                command += ' -r "UndoCheckout_LocalChanged_LeaveRevertSkip=' + str(leaveLocal) + '"'
                result = mel.eval(command)
                if result[0] == '1':
                    print('**\tSuccess.')
                    return True
                else:
                    print('**\tFail: Unknown error.')
            else:
                print('**\tFail: File is not checked out.')
                return True
    else:
        print('**\tFail: File is not checked in to Alienbrain')
    return False
    
# #####################################################
# import the folder structure of a file
# #####################################################
def importFolderStructure(filePath, comment, showDialog=0):
    folder = os.path.dirname(filePath)
    print('** Alienbrain Folder Import: ' + folder)
    pieces = string.split(folder, '/')
    path = pieces[0]
    for i in range(1, len(pieces)):
        nsType = mel.eval('abGetProperty "' + path + '/' + pieces[i] + '" -n "NamespaceType"')
        if nsType[1][:17] == '\\Workspace\\DbItem':
            path = path + '/' + pieces[i]
        else:
            command = 'abRunCommand "' + path + '/" -o "Import" -p "LocalPath=' + path + '/' + pieces[i] + '" -p "Recursive=0"'
            command += ' -p "ShowDialog=' + str(showDialog) + '"'
            command += ' -p "Comment=' + comment + '"'
            print "COMMAND : " + command
            result = mel.eval(command)
            
            if result[0] != '1':
                print('**\tFail: ' + result[1])
                return False
            path = path + '/' + pieces[i]
    return True
    
# #####################################################
# iimport new file into Alienbrain
# #####################################################
def importNew(filePath, comment='Automated import', showDialog=0):
    if importFolderStructure(filePath, comment, showDialog):
        folder = os.path.dirname(filePath)
        command = 'abRunCommand "' + folder + '" -o "Import" -p "LocalPath=' + filePath + '"'
        command += ' -p "ShowDialog=' + str(showDialog) + '"'
        command += ' -p "Comment=' + comment + '"'
        result = mel.eval(command)
        if result[0] == '1':
            print('**\tSuccess: ' + comment)
            return True
        else:
            print('**\tFail: ' + result[1])
            return False
    print('**\tFail: Containing folder could not be imported or is not controlled by Alienbrain.')
    return False

# #####################################################
# if file is checked out by Alienbrain, check it in
# #####################################################
def checkInFile(filePath, comment='Automated check-in', updatePolicy=4, showDialog=0, force=False):
    print("** Alienbrain Check-In: " + filePath)
    if getABPath(filePath):
        nsType = mel.eval('abGetProperty "' + filePath + '" -n "NamespaceType"')
        
        if not nsType[1][:17] == '\\Workspace\\DbItem':
            print('**\tFile is not in repository, importing.')
            return importNew(filePath, comment, showDialog)
        else:
            
            if fileCompare(filePath) and force == False:

                print("Making a copy : " + filePath.replace(".", "_temp."))
                try:
                    shutil.copy(filePath, filePath.replace(".", "_temp."))
                except:
                    print sys.exc_info()
                
                print('**\tFile has not been modified, undoing check-out.')
                undoCheckOutFile(filePath, updatePolicy)
                return True
            
            else:
            
                command = 'abRunCommand "' + filePath + '" -o CheckIn'
                command += ' -p "ShowDialog=' + str(showDialog) + '"'
                command += ' -p "Comment=' + comment + '"'
                result = mel.eval(command)
                print str(result) + " " + filePath + " checked-in"
                if result[0] == '1':
                    ''' --------------------- Creating a log ----------------------  '''
                    try:
                        if not os.path.exists("Y:"):
                            try:
                                summary = subprocess.Popen("C:\\Windows\\System32\\net.exe use y: \\\\dnhdevsb01.wdig.com\\imagination /user:WDIG\\ftp ", shell=True, stdout=subprocess.PIPE)
                                out, err = summary.communicate()
                            except:
                                print("Y drive not mapped")
                        fout = open(checkInLogFile, "a")
                        now = ctime()
                        fout.write("\r\nfile : " + filePath + " , Time : " + strftime("%a, %d %b %Y, %H:%M:%S +0000", strptime(now)))
                        try:
                            user = mel.eval("abGetProperty \"" + filePath + "\" -name \"Username\" ")
                            fout.write(", User : " + user[1])
                        except:
                            print "User name could not be identified"
                        fout.close()
                    except:
                        print str(sys.exc_info())
                        print "Couldn't create log"
                    ''' ---------------------------------------------------------- '''
                    print('**\tSuccess: ' + comment)    
                    return True
                else:
                    return importNew(filePath, command, showDialog)
    else:
        print('**\tFail: File is not controlled by Alienbrain.')
    return False

# #####################################################
# return if the client and server files are identical
# #####################################################
def fileCompare(filePath):
    if os.path.exists(filePath):
        if getABPath(filePath):
            resultClient = mel.eval('abGetProperty "' + filePath + '" -n "CCRC"')
            resultServer = mel.eval('abGetProperty "' + filePath + '" -n "SCRC"')
            if resultClient[0] and resultServer[0]:
                return (resultClient[1] == resultServer[1])
    return False
