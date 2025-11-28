###################################################################
#
#  Author : Chayan Vinayak Goswami
#  
#
#  Based on http://code.google.com/p/dedafx-dev/source/browse/trunk/python/alienbrain.py
#  This script works with Python32bit as Alienbrain COM Objects can only accessed by 32bit Python.
#
################################################################



import sys, os, subprocess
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
 

import datetime
            
class Alienbrain(object):

    class InvalidConverterVersionError(Exception):
        """Invalid Converter version"""
    class ProjectLoadError(Exception):
        """Project failed to load"""
    class AlienbrainInterfaceError(Exception):
        """Alienbrain Interface not found!"""
    class UnsuccessfulCommand(Exception):
        """Ailienbrain command was unsuccessful!"""
       
    class Revision(object):            
           
            # ab returns individual components, so serialization is minimal! EASY!
            def __init__(self):
                self.revNumber = 0
                self.view = ""      #not used in AB, but here to keep it consistent between ab and starteam
                self.branchRev = "" #not used in AB, but here to keep it consistent between ab and starteam
                self.user = ""
                self._revTime = None
                self.comment = None
               
            def __set_revTime__(self, iTime):
                starttime = datetime.datetime(1601, 1,1, 0,0,0)
                #iTime on ab is in nanoseconds, convert to microseconds
                mTime = float(iTime)/10.0
                dd = datetime.timedelta(microseconds=mTime)
                self._revTime = starttime + dd
               
            def __get_revTime__(self):
                return self._revTime
               
            revTime = property( fget=__get_revTime__, fset=__set_revTime__, doc="The Revision timestamp in datetime format." )

           
    def __init__(self, projectName="", serverName=""):
        
        self.com_nxn = None
        self.com_param = None
        #self.com_resp = None
        self.projectName = projectName
        self.serverName = serverName
        
        try:
            self.com_nxn = win32com.client.Dispatch("NxNNamespace.NxNNamespaceHelper")
            self.com_param = win32com.client.Dispatch("NxNXMLHelper.NxNXMLParameter" )
            #self.com_resp = win32com.client.Dispatch("NxNXMLHelper.NxNXMLParameter" )
        except:
            print sys.exc_info()
            raise self.AlienbrainInterfaceError

        
        # login to the project using a read-only user account
        self.com_param.Reset()
        self.com_param.Command = "ProjectLoadEx"
        self.com_param.SetParamIn("Name", self.projectName)
        self.com_param.SetParamIn("Hostname", self.serverName)
        
        self.com_param.SetParamIn("LogonType", "1")

                
        self.com_nxn.RunCommand ( self.getWorkspacePath(), self.com_param.Command, self.com_param.xml )
        if ( self.com_param.WasSuccessful ):
            print "SUCCESS: Project loaded"
        else:
            print "ERROR: Project failed to load"
            raise self.projectNameLoadError
        
    def __del__(self):
        try:
            if self.com_param and self.com_nxn:
                self.com_param.Reset()
                self.com_param.Command = "ProjectUnloadEx"
                self.com_param.SetParamIn("Name", self.projectName)
                self.com_nxn.RunCommand ( self.getWorkspacePath(), self.com_param.Command, self.com_param.xml )
                if self.com_param.WasSuccessful:
                    print "Alienbrain project unloaded."
                else:
                    print "ERROR: ProjectUnloadEx failed!"
        except AttributeError:
            print "ERROR: ProjectUnloadEx failed!"
            pass
        
    def getWorkspacePath(self, serverPath="", bDir=False):
        serverPath = serverPath.replace("/","\\")
        if ( serverPath.startswith("\\\\Workspace\\" + self.projectName + "\\") ):
            return serverPath        
        while ( serverPath.startswith("\\") ):
            serverPath = serverPath[1:]
        while ( serverPath.endswith("\\") ):
            serverPath = serverPath[:-1]
        ret = "\\\\Workspace\\" + self.projectName + "\\" + serverPath
        if bDir:
            ret += "\\"
        return ret
        
          
    def getFilesOfType(self, sExt, sParentPath, recursive=True ):
        files = []
        sParentPath = self.getWorkspacePath(sParentPath)
        sObjectPath = self.com_nxn.GetFirstChild(sParentPath)
        while sObjectPath != "":
            serverPath = sParentPath + "\\" + sObjectPath
            sName = self.com_nxn.GetProperty( serverPath, "Name" )
            if ( self.isItemFile(serverPath) and sName.find(sExt) == (len(sName) - len(sExt)) ):
                #print serverPath
                files.append( serverPath )
            else:
                if ( self.isItemFolder( serverPath ) and recursive ):
                    #print serverPath
                    fl = self.getFilesOfType( sExt, serverPath, recursive )
                    files.extend( fl )
            sObjectPath = self.com_nxn.GetNextChild(sParentPath, sObjectPath);
        return files
        
    def getFiles(self, sParentPath, recursive=True ):
        files = []
        sObjectPath = self.com_nxn.GetFirstChild(sParentPath)
        while sObjectPath != "":
            serverPath = sParentPath + "\\" + sObjectPath
            if ( self.isItemFile(serverPath) ):
                files.append( serverPath )
            else:
                if ( self.isItemFolder( serverPath ) and recursive ):
                    fl = self.getFiles( serverPath, recursive )
                    files.extend( fl )
            sObjectPath = self.com_nxn.GetNextChild(sParentPath, sObjectPath);
        return files
        
    def getLocalPath(self, serverPath):
        """Return the local path of the item"""
        sLocalPath = self.com_nxn.GetProperty( serverPath, "LocalPath" );
        return sLocalPath;
        
    def isItemShare(self,serverPath):
        """Return True or False if this item is a share"""
        sObjectType = self.com_nxn.GetProperty( serverPath, "NamespaceType")
        return (sObjectType.find ("\\Workspace\\DbItem\\FileFolder\\File\\Virtual\\Share") == 0 )
        
    def isItemFolder(self,serverPath):
        """Return True or False if this item is a directory folder"""
        sObjectType = self.com_nxn.GetProperty( serverPath, "NamespaceType")
        return (sObjectType.find ("\\Workspace\\DbItem\\FileFolder\\Folder") == 0 )
        
    def isItemOriginalFile(self,serverPath):
        """Return True or False if this item is an original file"""
        return ( self.isItemFile(serverPath) and not self.isItemShare(serverPath) )
        
    def isItemFile(self,serverPath):
        """Return True or False if this item is an original file"""
        sObjectType = self.com_nxn.GetProperty( serverPath, "NamespaceType")
        return (sObjectType.find ("\\Workspace\\DbItem\\FileFolder\\File") == 0 )
        
    def itemExists(self,serverPath):
        """test to see if the server item exists"""
        return (self.com_nxn.GetProperty( serverPath, "Name") != "")
        
    def getShareSource(self,sSharePath):
        if ( self.isItemShare(sSharePath) ):
            return self.com_nxn.GetProperty( sSharePath, "NxNShareTargetPath")
        return sSharePath # it is an original file

    def createShare(self,sShareSource,sDestPath,sNewShareName=""):
        sShare = sShareSource
        if self.isItemShare(sShareSource):
            sShare = self.getShareSource(sShareSource)
            
        #sDestNamspace = self.com_nxn.GetProperty( sDestPath,"NamespaceType")
        if ( sShare != None ):
                    
            self.com_param.Reset()
            sCommand = "NxNShare_Create"
            self.com_param.Command = sCommand
            if ( self.isItemFolder(sDestPath) ):# assumes that the destination path exists
                self.com_param.SetParamIn("ShareFolder",sDestPath)
            self.com_param.SetParamIn("GetLatestVersion", 1)
            
                    
            self.com_nxn.RunCommand( sSharePath, sCommand, self.com_param.XML, false  )
            if self.com_param.WasSuccessful:
                print "share created"
                shareName = self.com_param.ParamOut("SharePath")
                if ( sNewShareName != "" ): # this assumes the new name is of the correct format, "name.ext"
                    #(sNewShareName.rfind(".") == len(sNewShareName)-4)
                    self.com_param.reset()
                    self.com_param.Command = "Rename"
                    self.com_param.SetParamIn( "Name", sNewShareName )
                    
            else:
                #print "FAILED to create share!"
                #raise self.UnsuccessfulCommand
                return False
                
    def getFolderList(self, sParentFolder):
        """get a list of folders contained in the parent directory"""
        folderList = []
        sParentPath = self.getWorkspacePath(sParentFolder)
        sObjectPath = self.com_nxn.GetFirstChild(sParentPath)
        sObjectType = ""
        while (sObjectPath != ""):
            sName = self.com_nxn.GetProperty(sParentPath+sObjectPath, "Name")
            #sObjectType = self.com_nxn.GetProperty( sParentPath+sObjectPath, "NamespaceType")
            #print (sName)                        
            #if ( sObjectType.find("\\Workspace\\DbItem\\FileFolder\\Folder") == 0 ):
            if self.isItemFolder(sParentPath+sObjectPath):                    
                folderList.append(sName)
                                
            sObjectPath = self.com_nxn.GetNextChild(sParentPath, sObjectPath);
        return folderList
        
       
    def hasOriginalFiles(self, sParentPath, recursive=True):
        """check to see if any of the contained files are not shares, and return true or false"""
        sParentPath = self.getWorkspacePath(sParentPath)
        sObjectPath = self.com_nxn.GetFirstChild(sParentPath)
        ret = False
        while (sObjectPath != ""):
            serverPath = sParentPath+sObjectPath
            if self.isOriginalFile(serverPath):
                return True
            else:                                        
                if ( recursive and self.isFolder(serverPath) ):                
                    ret = self.hasOriginalFiles( sParentPath+sObjectPath, recursive )
                if ( ret ):
                    return ret
                
            sObjectPath = self.com_nxn.GetNextChild(sParentPath, sObjectPath);
        return False
        
    def diffDirectories(self, sSourceDir, sDestDir, recursive=True, mirror=True):
        """check to make sure that sSourceDir has the same contents of sDestDir, both in naming of the files, subfolders, and linkage if necessary"""

        # recursively walk the source directory
        sObjectPath = self.com_nxn.GetFirstChild(sSourceDir)
        while (sObjectPath != ""):
            serverPath = sParentPath + sObjectPath
            
            if ( self.isFolder(serverPath) and recursive ):
                # check to see if the directory exists in the destination dir
                self.diffDirectories(sSourceDir, sDestDir, recursive, mirror)
            
            sObjectPath = self.com_nxn.GetNextChild(sSourceDir, sObjectPath);
        
    def checkOut(self, serverPath, showDialog=0):
        self.com_param.Reset()
        self.com_param.Command = "CheckOut"
        self.com_param.SetParamIn("ShowDialog", str(showDialog))    
        if isinstance(serverPath, (tuple, list, dict, set)):
            for i in xrange(len(serverPath)):
                serverPath1 = self.getWorkspacePath(serverPath[i])    
                self.com_nxn.RunCommand ( serverPath1, self.com_param.Command, self.com_param.xml )  
        elif ',' in serverPath:
            serverPath = serverPath.split(",")
            for i in xrange(len(serverPath)):
                serverPath1 = self.getWorkspacePath(serverPath[i])    
                self.com_nxn.RunCommand ( serverPath1, self.com_param.Command, self.com_param.xml )              
        else:         
            serverPath = self.getWorkspacePath(serverPath)    
            self.com_nxn.RunCommand ( serverPath, self.com_param.Command, self.com_param.xml )
        return self.com_param.WasSuccessful

    def undoCheckOut(self, serverPath, showDialog=0):
        print serverPath
        self.com_param.Reset()
        self.com_param.Command = "UndoCheckOut"
        self.com_param.SetParamIn("ShowDialog", str(showDialog))    
        if isinstance(serverPath, (tuple, list, dict, set)):
            for i in xrange(len(serverPath)):
                serverPath1 = self.getWorkspacePath(serverPath[i])    
                self.com_nxn.RunCommand ( serverPath1, self.com_param.Command, self.com_param.xml )  
        elif ',' in serverPath:
            serverPath = serverPath.split(",")
            for i in xrange(len(serverPath)):
                serverPath1 = self.getWorkspacePath(serverPath[i])    
                self.com_nxn.RunCommand ( serverPath1, self.com_param.Command, self.com_param.xml )              
        else:         
            serverPath = self.getWorkspacePath(serverPath)    
            self.com_nxn.RunCommand ( serverPath, self.com_param.Command, self.com_param.xml )
        return self.com_param.WasSuccessful

    def checkIn(self, serverPath, showDialog=0):
        serverPath = self.getWorkspacePath(serverPath)
        self.com_param.Reset()
        self.com_param.Command = "CheckIn"
        self.com_param.SetParamIn("ShowDialog", str(showDialog))  
        if isinstance(serverPath, (tuple, list, dict, set)):
            for i in xrange(len(serverPath)):
                self.com_nxn.RunCommand ( serverPath[i], self.com_param.Command, self.com_param.xml )
        elif ',' in serverPath:
            serverPath = serverPath.split(",")
            for i in xrange(len(serverPath)):
                serverPath1 = self.getWorkspacePath(serverPath[i])    
                self.com_nxn.RunCommand ( serverPath1, self.com_param.Command, self.com_param.xml )      
        else:              
            self.com_nxn.RunCommand ( serverPath, self.com_param.Command, self.com_param.xml )
        return self.com_param.WasSuccessful
        
    def getLatest(self, serverPath, sTargetPath):
        serverPath = self.getWorkspacePath(serverPath)
        self.com_param.Reset()
        self.com_param.Command = "GetLatest"
        self.com_param.SetParamIn("ShowDialog", "0")
        self.com_param.SetParamIn("SmartGet", "1")
        if ( sTargetPath != None ):
            self.com_param.SetParamIn("DestinationPath", sTargetPath)
        self.com_param.SetParamIn("OverwriteWritable", "1")
        self.com_param.SetParamIn("OverwriteCheckedOut", "1")
        self.com_param.SetParamIn("OverwriteChangedReadonly", "1")
                
        self.com_nxn.RunCommand ( serverPath, self.com_param.Command, self.com_param.xml )
        return self.com_param.WasSuccessful

    def renameFile(self, serverPath, newPath):
        serverPath = self.getWorkspacePath(serverPath)
        self.com_param.Reset()
        self.com_param.Command = "Rename"
        self.com_param.SetParamIn("ShowDialog", "0")
        self.com_param.SetParamIn("Name", newPath)
        self.com_nxn.RunCommand ( serverPath, self.com_param.Command, self.com_param.xml )
        return self.com_param.WasSuccessful        

    def moveFile(self, serverPath, targetPath):
        serverPath = self.getWorkspacePath(serverPath)
        self.com_param.Reset()
        self.com_param.Command = "Move"
        self.com_param.SetParamIn("ShowDialog", "0")
        self.com_param.SetParamIn("TargetPath", self.getWorkspacePath(targetPath))
        self.com_nxn.RunCommand ( serverPath, self.com_param.Command, self.com_param.xml )
        return self.com_param.WasSuccessful    
        
    def addLabel(self, serverPath, sLabel):
        if( sLabel == None or serverPath == None ):
            return False
            
        serverPath = self.getWorkspacePath(serverPath)
        serverPath = self.getShareSource(serverPath)
        self.com_param.Reset()
        self.com_param.Command = "VC_AddLabel"
        self.com_param.SetParamIn("Name", sLabel)
        self.com_param.SetParamIn("Comment", sLabel)
        self.com_param.SetParamIn("ShowDialog", "0")
                        
        self.com_nxn.RunCommand ( serverPath, self.com_param.Command, self.com_param.xml )
        return self.com_param.WasSuccessful
        
    def hasLabel(self, serverPath, sLabel):
        serverPath = self.getWorkspacePath(serverPath)
        serverPath = self.getShareSource(serverPath)
        sHistory = serverPath+"\\History"
        sChild = self.com_nxn.GetFirstChild(sHistory)
        #print sHistory, sChild
        while (sChild != "" ):
            if ( sChild == sLabel ):
                #print "label found!"
                return True
            sChild = self.com_nxn.GetNextChild(sHistory, sChild);
        self.com_param.Reset()
        self.com_param.Command = "VC_ShowHistory"
        self.com_nxn.RunCommand ( serverPath, self.com_param.Command, self.com_param.xml )
        return False
        
    def getHistory(self, serverPath):
        serverPath = self.getWorkspacePath(serverPath)
        serverPath = self.getShareSource(serverPath)
        sHistory = serverPath + "\\History"
        sChild = self.com_nxn.GetFirstChild(sHistory)
        hist = []
        while (sChild != "" ):
            rev = Alienbrain.Revision()
            rev.revNumber = self.com_nxn.GetProperty( sHistory+"\\"+sChild, "VersionControl_Number")
            rev.user = self.com_nxn.GetProperty( sHistory+"\\"+sChild, "VersionControl_User")
            rev.revTime = self.com_nxn.GetProperty( sHistory+"\\"+sChild, "VersionControl_Time")
            rev.comment = self.com_nxn.GetProperty( sHistory+"\\"+sChild, "VersionControl_Comment")
            hist.append(rev)
            sChild = self.com_nxn.GetNextChild(sHistory, sChild);
            
        return hist
        
    def getVersionNumber(self, serverPath):
        return self.com_nxn.GetProperty( self.getWorkspacePath(serverPath), "NxN_VersionNumber")
        
    def getComment(self, serverPath):
        return self.com_nxn.GetProperty( self.getWorkspacePath(serverPath), "VersionControl_Comment")
        
    def getVersion(self, serverPath, sLabel, sTargetPath):
        """label and targetpath are required, and targetpath must be a dir and end with a backslash"""
        # if serverPath is a directory, recursively get a file list to operate on individually
        serverPath = self.getWorkspacePath(serverPath)
        files = []
        if ( self.isItemFolder(serverPath) ):
            files.extend( self.getFiles(serverPath) )
        else :
            files.append(serverPath)
            
        for p in files:
            fs = p[len(serverPath):p.rfind("\\")]
            if ( self.hasLabel(p, sLabel) ):                  
                self.com_param.Reset()
                self.com_param.Command = "VC_GetVersion"
                self.com_param.SetParamIn("Label", sLabel)
                self.com_param.SetParamIn("DestinationPath", sTargetPath+fs+"\\")
                self.com_param.SetParamIn("ShowDialog", "0")
                self.com_param.SetParamIn("OverwritePolicy", "1")
                self.com_param.SetParamIn("OverwritePolicyWritable", "1")
                self.com_param.SetParamIn("OverwritePolicyReadonlyChanged", "1")

                self.com_nxn.RunCommand ( p, self.com_param.Command, self.com_param.xml )
        return self.com_param.WasSuccessful
        
    def getProperty(self, serverPath, sProperty):
        """get a named property for the path item
        
        return '' if the property is empty or not defined on this object"""
        return self.com_nxn.GetProperty( self.getWorkspacePath(serverPath), sProperty)
    
    def getCustomAttributes(self, serverPath):
        """get the custom attributes on the object"""
        attribs = []
        serverPath = self.getWorkspacePath(serverPath)
        p = self.getProperty(serverPath, "_NXN_Attributes_Custom")
        pa = p.split('|')
        for i in pa:
            ia = i.split(',')
            val = self.getProperty(serverPath, ia[0])
            attribs.append((ia,val))
        return attribs
    
    def importFolder(self,folderPath,resursive=False,comment="",showDialog=False):
        folderPath = self.getWorkspacePath(folderPath)
        self.com_param.Reset()
        self.com_param.Command = "Import"
        self.com_param.SetParamIn("LocalPath",self.com_nxn.GetProperty( folderPath, "LocalPath" ));
        self.com_param.SetParamIn("ShowDialog", showDialog)
        self.com_param.SetParamIn("Recursive", resursive)
        self.com_param.SetParamIn("Comment", comment)
        self.com_nxn.RunCommand ( folderPath, self.com_param.Command, self.com_param.xml )
        return self.com_param.WasSuccessful    

    def compare(self,serverPath):
        serverPath = self.getWorkspacePath(serverPath)
        clientFileInfo = self.com_nxn.GetProperty( serverPath, "CCRC" )
        serverFileInfo = self.com_nxn.GetProperty( serverPath, "SCRC" )
        if clientFileInfo == serverFileInfo:
            return "same"
        else:
            return "different"


           

def getCatalogImages(alienbrain, rootdir):        
    files = ab.getFilesOfType('.jpg', rootdir)
    catfiles = []
    for f in files:
        s = '_cat.jpg'
        if f.find(s) == (len(f) - len(s)):
            catfiles.append(f)
    return catfiles


    
    
    
'''
try:
    print "not Main "
    script,operation,filePath =  sys.argv
    filePath = filePath.replace("\\","/")
except:
    print "Improper Arguments provided to standalone"
    print sys.exc_info()
'''
'''  
if __name__ == "__main__":
    print "__main__"
    a = Alienbrain(serverName="vidia",projectName="pim")
    script=""
    operation=""
    filePath=""
    try:
        script,operation,filePath =  sys.argv
        filePath = filePath.replace("\\","/")
    except:
        print "Improper Arguments provided to standalone"
        print sys.exc_info()
        
    if operation == "checkOut":
        print "checkOut"
'''
    
    

    
    
        

            

    