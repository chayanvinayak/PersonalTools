import sys, subprocess, os
import maya.cmds as cmds
import maya.mel as mel
#from time import gmtime, strftime
from time import gmtime, strftime, ctime, strptime
from smtplib import SMTP, SMTPException   
import AlienbrainMaya
reload(AlienbrainMaya)

path = sys.path
''' ----- import Alienbrain library ----------'''
new_path = "Z:/Art_Tools/maya/python/libraries"
if not (new_path in path):
    sys.path.append(new_path)
try:
    import AlienbrainMaya
except:
    print(sys.exc_info())
    print("\n\nALienbrain Library not loaded\n\n")
sys.path.remove(new_path)

''' ----- import win32 library ----------'''
new_path = "Z:/Art_Tools/python/Libs/2.6/pywin32x217_64bit"
new_path1 = new_path + "/win32"
new_path2 = new_path + "/win32/lib"

if not (new_path in path):
    sys.path.append(new_path)
if not (new_path1 in path):
    sys.path.append(new_path1)
if not (new_path2 in path):
    sys.path.append(new_path2)      
try:
    import win32com
    import win32com.client
except:
    print(sys.exc_info())
    print("\n\nwin32com Library not loaded\n\n")
sys.path.remove(new_path)
sys.path.remove(new_path1)
sys.path.remove(new_path2)

emailConfigFile = "Y:/renderfarm/emailList.txt"
adminEmail = "chayan.goswami@disney.com"



'''------------------------------------------'''
''' -----------------------------------------'''
def readFileInfo(fileFullPath=""):
    if fileFullPath == "":
        fileFullPath = cmds.file(q=True, sn=True)
        if (fileFullPath == ""):
            error("File must be saved before reading or writing any reference .")
            file = ""
            fileFullPath = ""
            fileName = ""
            fileExt = ""
            directoryPath = ""        
        else:       
            file = fileFullPath.split("/")[len(fileFullPath.split("/")) - 1]
            fileName = file.split(".")[0]
            fileExt = file.split(".")[1]
            directoryPath = (cmds.file(q=True, sn=True)).replace(cmds.file(q=True, sn=True, shn=True), "")
    else:
        file = fileFullPath.split("/")[len(fileFullPath.split("/")) - 1]
        fileName = file.split(".")[0]
        fileExt = file.split(".")[1]
        tempPath = fileFullPath.split("/")[0:len(fileFullPath.split("/")) - 1]
        directoryPath = ""
        for i in tempPath:
            directoryPath += i + "/"
        directoryPath = directoryPath.rstrip("/")          
    fileDictionary = {'fileName':fileName, 'fileExt':fileExt, 'directoryPath':directoryPath, 'fileFullPath': fileFullPath }
    return(fileDictionary)

''' ----------------------------------------- '''
def mapDrive():
    if not os.path.exists("Y:"):
        try:
            summary = subprocess.Popen("C:\\Windows\\System32\\net.exe use y: \\\\dnhdevsb01.wdig.com\\imagination /user:WDIG\\ftp ", shell=True, stdout=subprocess.PIPE)
            out, err = summary.communicate()
        except:
            print("Y drive not mapped")

def txtParser():
    from ConfigParser import ConfigParser #Maya 2011 uses python version 2.6.4
    config = ConfigParser()
    mapDrive()
    config.read(emailConfigFile)
    section = "EMAILS"
    dict1 = {}
    options = config.options(section)
    for option in options:
        try:
            dict1[option] = config.get(section, option)
            if dict1[option] == -1:
                print("skip: %s" % option)
        except:
            print("exception on %s!" % option)
            dict1[option] = None
    return dict1

def findEmail(machineName):
    machineName = (machineName.strip(" ").strip("\r\n")).lower()
    try:
        email = txtParser()[machineName]
    except:
        email = txtParser()["admin"] + ";" + (machineName + "@disney.com")
    return email
    
def sendSMTPEmail(receiver, subject, message):
        sender = 'Dimgrender@disney.com'                           
        finalMessage = "From: Render Machine <" + sender + "> \nTo: To" + receiver + " <" + receiver + "> \nSubject: " + subject + "\n" + message
        try:
           smtpObj = SMTP('pooh.wdig.com')
           smtpObj.sendmail(sender, receiver, finalMessage)      
           print "Successfully sent email"
        except SMTPException:
           print "Error: unable to send email"
    
def sendOutLookEmail(receiver, subject, message):
        '''This code sends email using outlook express '''
        try:
            application = win32com.client.Dispatch("Outlook.Application")
            Msg = application.CreateItem(0)
            Msg.To = receiver
            Msg.Subject = subject
            Msg.Body = message
            '''
            attachment1 = "Path to attachment no. 1"
            attachment2 = "Path to attachment no. 2"
            Msg.Attachments.Add(attachment1)
            Msg.Attachments.Add(attachment2)
            '''
            Msg.Send() 
        except:
            print("Couldn't send an email")   
    
def main():

    ''' -------------- READ FILE ------------------ '''
    filePath = "Y:/renderFarm/renderfarm.txt"
    logFilePath = "Y:/renderFarm/logFile.txt"
    errorLogFilePath = "Y:/renderFarm/errorLogFile.txt"
    mapDrive()
        
    ''' ---------------  Read command text file  '''
    fileHandle = open(filePath, "r")
    command = ""
    try:
        fileContent = fileHandle.readlines()
        try:
            command = fileContent[0]
        except:
            pass
    except:
        print "Empty RenderFarm File"    
    fileHandle.close()
    print "Command : "
    print command
    '''---------------------------------------- '''
    '''  new fileContent is everything in the command file except first line - that is getting processed later '''
    fileContent = fileContent[1:len(fileContent)]
    
    ''' finding email address of the sender '''
    email = ""
    try:
        email = findEmail(command.split("*")[1])
    except:
        email = adminEmail
    path = sys.path
    if len(command):
        try:
            sceneFile = command.split("|")[0]
            sceneFile = sceneFile.replace("\\", "/")
            sceneFile = sceneFile.strip("\r\n").strip("\n").strip("\r")
            layers = command.split("|")[1]
            layers = layers.split("*")[0]
            layers = layers.split(",")
            print("Scene : " + sceneFile)
            print("Layers :")
            print(layers)
            print("____________________________________")  
        except:
            sendSMTPEmail(email, ("\r\nCould not render " + layers + " of  " + sceneFile.strip("\n")) , "")
        if sceneFile:
            print sceneFile
            fileInf = readFileInfo(sceneFile)
            renderDirectory = fileInf['directoryPath'].replace("maya/scenes", "renders")
            conceptDirectory = fileInf['directoryPath'].replace("maya/scenes", "conceptFinal")
            AlienbrainMaya.undoCheckOutFile(renderDirectory, updatePolicy=3)
            #if not (cmds.file(q=True, sn=True) == sceneFile):
            try: 
                AlienbrainMaya.getLatest(sceneFile, force=True)
            except:
                pass
            try:
                cmds.file(sceneFile, open=True, force=True, ignoreVersion=True)
            except:
                sendSMTPEmail(email, ("Couldn't open File : " + sceneFile.strip("\n")) , "")
            new_path = "Z:/Art_Tools/maya/python/imagination"
            if not (new_path in path):
                sys.path.append(new_path)
            try:
                from renderTool import renderTool as rT
                print("Render Tool Imported")
            except:
                print(sys.exc_info())
                print("\n\nRenderTool not loaded\n\n")
            sys.path.remove(new_path)
            #reload(rT)
            #rT.main()
            object = rT.RenderTool()
            try:
                cmds.deleteUI('object_dock')
            except:
                pass
            try:
                cmds.deleteUI('MayaWindow|object_dock')
            except:
                pass
            object.show()
            for layer in layers:
                print "#################\n\n\n"
                print layer
                if not (layer == ""):
                    try:
                        try:
                            AlienbrainMaya.undoCheckOutFile(renderDirectory, updatePolicy=3)
                            mel.eval("abRunCommand \"" + renderDirectory + "\" -o \"GetLatest\" -p \"ShowDialog=0\" -p \"OverwritePolicy=1\" -p \"OverwritePolicyWriteable=1\"  ")
                        except:
                            print "Could not get Latest of Render Folder"
                        try:
                            AlienbrainMaya.undoCheckOutFile(conceptDirectory, updatePolicy=3)
                            mel.eval("abRunCommand \"" + conceptDirectory + "\" -o \"GetLatest\" -p \"ShowDialog=0\" -p \"OverwritePolicy=1\" -p \"OverwritePolicyWriteable=1\"  ")
                        except:
                            print "Could not get Latest of Concept Folder"
                        
                        #AlienbrainMaya.getLatest(renderDirectory) 
                        object.checkInRenderedImage_checkBox.setCheckState(1)
                        print("Starting to Render : " + layer.strip("\r").strip("\n").strip('\r\n'))
                        object.renderSelectedParallaxLayer(layer.strip("\r").strip("\n").strip('\r\n'))
                        f_write = open(logFilePath, "a")
                        now = ctime()
                        strftime("%a, %d %b %Y, %H:%M:%S +0000", strptime(now))
                        f_write.write("\r\n" + ("Sucessfully Rendered " + layer.strip("\n").strip("\r") + " of  " + sceneFile.strip("\n")).strip("\n"))
                        f_write.write("   at : " + strftime("%a, %d %b %Y, %H:%M:%S +0000", strptime(now)))
                        f_write.close()
                        
                        '''sendOutLookEmail(email, ("Sucessfully Rendered " + layer.strip("\n").strip("\r") + " of  " + sceneFile.strip("\n")).strip("\n"), "")'''
                        sendSMTPEmail(email, ("Sucessfully Rendered " + layer.strip("\n").strip("\r") + " of  " + sceneFile.strip("\n")).strip("\n") , "")

                    except:
                        #object.renderSelectedParallaxLayer(layer)
                        f_write = open(errorLogFilePath, "a")
                        f_write.write("\r\nCould not render " + layer + " of  " + sceneFile.strip("\n"))
                        now = ctime()
                        f_write.write("   at : " + strftime("%a, %d %b %Y, %H:%M:%S +0000", strptime(now)))
                        f_write.write("   " + str(sys.exc_info())) 
                        f_write.close()                
                        print("Could not render " + layer + " of  " + sceneFile.strip("\r\n").strip("\r").strip("\n")) 
                        
                        
                        ''''sendOutLookEmail(email, ("\r\nCould not render " + layer + " of  " + sceneFile.strip("\n")), "")'''
                        sendSMTPEmail(email, ("\r\nCould not render " + layer + " of  " + sceneFile.strip("\n")) , "")
                  
                                                    
            '''  '''
            f_write = open(filePath, "w")
            for line in fileContent:
                f_write.write(line)
            f_write.close()
            
            
            fileHandle = open(filePath, "r")
            fileContent = fileHandle.readlines()
            try:
                command = fileContent[0]
            except:
                command = ""
            fileHandle.close()
            fileContent = fileContent[1:len(fileContent)]
    #cmds.evalDeferred("cmds.quit(force=True)")
    
if __name__ == "__main__":
    main()
