import os, subprocess, sys
from time import gmtime, strftime, ctime, strptime
errorReportFile = "Y:/renderfarm/errorReport_renderTool.txt"

def mapDrive():    
    if not os.path.exists("Y:"):
        try:
            summary = subprocess.Popen("C:\\Windows\\System32\\net.exe use y: \\\\dnhdevsb01.wdig.com\\imagination /user:WDIG\\ftp ", shell=True, stdout=subprocess.PIPE)
            out, err = summary.communicate()
        except:
            print("Y drive not mapped")
            
def reportError(msg, stack=""):
    mapDrive()
    now = ctime()
    machineName = os.getenv('COMPUTERNAME')
    fileHandle = open(errorReportFile, "a")
    fileHandle.write(msg)
    fileHandle.write(", " + machineName + " , " + "   at : " + strftime("%a, %d %b %Y, %H:%M:%S +0000", strptime(now)))
    
    print "\n\n_______________________________________\n" + msg 
    if not stack == None:
        fileHandle.write(",Script : " + str(stack[0][1]))   
        print(",Script : " + str(stack[0][1]))     
        fileHandle.write(",Line Number : " + str(stack[0][2]).replace("\n", ""))
        print(",Line Number : " + str(stack[0][2]).replace("\n", ""))
        fileHandle.write(",Line Failed : " + str(stack[0][4]).replace("\n", ""))
        print(",Line Failed : " + str(stack[0][4]).replace("\n", ""))
        print "_______________________________________\n\n"
    fileHandle.write("\r\n")
    fileHandle.close()
