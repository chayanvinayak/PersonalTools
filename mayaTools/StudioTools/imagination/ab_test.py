###################################################################
#
#  Author : Chayan Vinayak Goswami
#  
#
#  Based on http://code.google.com/p/dedafx-dev/source/browse/trunk/python/alienbrain.py : Copyright (C) 2006-2009  Ben Deda
#  This script works with Python32bit as Alienbrain COM Objects can only accessed by 32bit Python.
#
################################################################
import sys, os, subprocess
import cPickle
path = sys.path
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
    import win32pdh
    import win32api
    import win32com
    import win32com.client
except:
    print(sys.exc_info())
    print("\n\nwin32com Library not loaded\n\n")
        

com_nxn = win32com.client.Dispatch("NxNNamespace.NxNNamespaceHelper")
com_param = win32com.client.Dispatch("NxNXMLHelper.NxNXMLParameter" )



        
# login to the project using a read-only user account
projectName = "pim"
serverName = "vidia"
com_param.Reset()
com_param.Command = "ProjectLoadEx"
com_param.SetParamIn("Name", projectName)
com_param.SetParamIn("Hostname", serverName)
        
com_param.SetParamIn("LogonType", "1")

        
#com_nxn.RunCommand ( getLocalPath(), com_param.Command, com_param.xml )
'''
if ( com_param.WasSuccessful ):
    print "SUCCESS: Project loaded"
else:
    print "ERROR: Project failed to load"
    raise projectNameLoadError
'''
        

        
def getLocalPath( sPath):
    """Return the local path of the item"""
    sLocalPath = com_nxn.GetProperty( sPath, "LocalPath" );
    return sLocalPath;
        

        
def getProperty( sPath, sProperty):
    """get a named property for the path item
    
    return '' if the property is empty or not defined on this object"""
    return com_nxn.GetProperty( __getWorkspacePath(sPath), sProperty)
    


script=""
operation=""
filePath=""
try:
    script,operation,filePath =  sys.argv
    filePath = filePath.replace("\\","/")
except:
    print "Improper Arguments provided to standalone"
    print sys.exc_info()
    
    
    
"""
from multiprocessing import Pipe, reduction
i, o = Pipe()
reduced = reduction.reduce_connection(i)
newi = reduced[0](*reduced[1])
newi.send(com_nxn)
o.recv() 
"""
content = cPickle.dumps(com_nxn)

cPickle.dump( com_nxncom_nxn, open( "test.p", "wb" ) )

    
    
        

            

    