#################################################
#
#          Club Penguin Data Updation Tool
#          _______________________________
#
#          Author : Chayan Goswami
#          email  : chayan.goswami@disney.com
#          Date of Creation : 12/05/2012
#
#
#
###################################################

# Always import xml.etree.ElementTree if you are using PyQt4 and creating .exe using py2exe
import xml.etree.ElementTree 
import sys
'''
import PyQt4
print "\n\n\n\n"
print reload(PyQt4)
print "\n\n\n\n"
'''
try:
    import sys, os, json, re
    import subprocess, stat, shutil, inspect
    import math
    import datetime
    from time import gmtime, strftime, ctime, strptime
except:
    print "Library not loaded"

new_path = "C:/Program Files (x86)/Autodesk/Maya2012/Python/lib/site-packages"
if not (new_path in sys.path):
    sys.path.append(new_path)
try:
    import maya.cmds as cmds
    import maya.mel as mel
    import maya.OpenMaya as OpenMaya
except:
    print "Maya Library not loaded"

try:    
    sys.path.remove("C:/Program Files/Autodesk/Maya2012/Python/lib/site-packages")
except:
    pass

new_path = "Z:/Art_Tools/Maya/python/libraries"
if not (new_path in sys.path):
    sys.path.append(new_path)
try:
    import AlienbrainMaya
except:
    print "AlienbrainMaya Library not loaded"


''' Finding Platform information '''
    
platform = ''
try:
    print cmds.about(version=True)
    platform = 'maya'
except:
    platform = 'standalone'

frozen = getattr(sys, 'frozen', '')
directory = ""
if not frozen:
    #print os.path.dirname(__file__)
    directory = os.path.dirname(__file__).replace("\\", "/") 
    if directory == "":
        directory = r'Z:\Art_Tools\maya\python\imagination\RenderTool'
elif frozen in ('dll', 'console_exe', 'windows_exe'):
    directory = os.path.dirname(sys.executable).replace("\\", "/") 

elif frozen in ('macosx_app',):
    directory = os.environ['RESOURCEPATH'].replace("\\", "/") 
    
ui_filename = directory + "/cpinventory.ui"
sys.path.remove(new_path)


'''
Checking if script is running in Maya. 
If yes:
        then add a system path of Pytho64bit library 
otherwise:
        use the Pyqt4 32bit library installed in "libs" folder of Python32bit

if any library is installed in "lib" folder of Python, there is no need to add path of that library in the sys.path

'''

if platform == 'maya':
    new_path = "Z:/Art_Tools/python/Libs/2.6/PyQt64bit/Lib/site-packages"
    if not (new_path in sys.path):
        sys.path.append(new_path)
try:
    from PyQt4 import QtCore
    print "PyQt4 QtCore Loaded"
except:
    print sys.exc_info()
    print "\nPyQt QtCore Library not loaded\n\n"
try:
    from PyQt4 import QtGui
    print "PyQt QtGui Library loaded"
except:
    print sys.exc_info()
    print "\nPyQt  QtGui Library not loaded\n\n"  
try:
    from PyQt4 import uic
except:
    print sys.exc_info()
    print "\nPyQt Uic Library not loaded\n\n"
        
    
form_class, base_class = uic.loadUiType(ui_filename)
try:
    sys.path.remove(new_path)
except:
    pass

''' Finding out if application running in Maya or Standalone '''

#
#  Make sure that following name matches 
#
#    <class>SAME_NAME</class>                        -- line from .ui file
#    <widget class="QMainWindow" name="SAME_NAME">   -- line from .ui file
#   
#   self.setObjectName('SAME_NAME')
#   cmds.control('SAME_NAME', e=True, p=renderToolLayout)
#   


# Importing IconRender tool
try:
    AlienbrainMaya.getLatest(r'Z:\Art_Tools\maya\python\clubPenguin\cpIconRender.py')
except:
    print "Could not sync Icon Render script"
sys.path.append(r'Z:\Art_Tools\maya\python\clubPenguin')
import cpIconRender as iconRender
reload(iconRender)

  
global jsonData 
global meshFilePathList
meshFilePathList=[]
global textureFilePathList
textureFilePathList=[]
global texFileList
texFileList=[]

meshDirectoryPath = "Z:/pim/Maya/avatars/penguin/mesh"
textureDirectoryPath = "Z:/pim/Maya/avatars/penguin/texture"
jsonDirectory = "Z:/pim/Maya/jsonData/"
iconFolderPath = "Z:/pim/Maya/avatars/penguin/icon"


class CP_inventory(base_class, form_class):     
    def __init__(self):
        super(base_class, self).__init__()
        self.setObjectName('cp_Inventory')
        QtGui.QMainWindow.__init__(self)
        self.setDockNestingEnabled(True)
        self.setupUi(self)
        #self.ui = uic.loadUi(ui_filename)
        #self.ui.show()
        self.connect_interface()


    def connect_interface(self):
        print("Club Penguin Inventory")
        try:
            QtCore.QObject.connect(self.pushButton_load, QtCore.SIGNAL("clicked()"), self.loadFile)
            self.tableWidget_id.resizeColumnsToContents()
            QtCore.QObject.connect(self.tableWidget_id, QtCore.SIGNAL("itemSelectionChanged()"), self.loadInfoFromSelectedId)
            QtCore.QObject.connect(self.tableWidget_id_iconGen, QtCore.SIGNAL("itemSelectionChanged()"), self.setSameSelectionInListWidget)
            QtCore.QObject.connect(self.pushButton_addDuplicate, QtCore.SIGNAL("clicked()"), self.addDuplicate)
            QtCore.QObject.connect(self.pushButton_removeDuplicate, QtCore.SIGNAL("clicked()"), self.removeDuplicate)
    
            QtCore.QObject.connect(self.pushButton_addID, QtCore.SIGNAL("clicked()"), self.addID)
            QtCore.QObject.connect(self.pushButton_removeID, QtCore.SIGNAL("clicked()"), self.removeID)
    
            
            ''' check boxes '''         
            QtCore.QObject.connect(self.checkBox_member, QtCore.SIGNAL("clicked()"), lambda:self.stateChange("checkBox_member", "State changed : Member"))
            QtCore.QObject.connect(self.checkBox_rebemption, QtCore.SIGNAL("clicked()"), lambda:self.stateChange("checkBox_rebemption", "State changed : Redemption"))
            QtCore.QObject.connect(self.checkBox_hackerBait, QtCore.SIGNAL("clicked()"), lambda:self.stateChange("checkBox_hackerBait", "State changed : Hacker Bait"))
            QtCore.QObject.connect(self.checkBox_size, QtCore.SIGNAL("clicked()"), lambda:self.stateChange("checkBox_size", "State changed : Item Size"))


            ''' check boxes - Slots ''' 
                      
            QtCore.QObject.connect(self.checkBox_skin, QtCore.SIGNAL("clicked()"), lambda:self.stateChange("checkBox_skin", "State changed : Skin")) 
            QtCore.QObject.connect(self.checkBox_in_Progress, QtCore.SIGNAL("clicked()"), lambda:self.stateChange("checkBox_in_Progress", "State changed : in_Progress")) 
            QtCore.QObject.connect(self.checkBox_feet_tight, QtCore.SIGNAL("clicked()"), lambda:self.stateChange("checkBox_feet_tight", "State changed : Feet Tight")) 
            QtCore.QObject.connect(self.checkBox_feet_loose, QtCore.SIGNAL("clicked()"), lambda:self.stateChange("checkBox_feet_loose", "State changed : Feet Loose")) 
            QtCore.QObject.connect(self.checkBox_hips_tight, QtCore.SIGNAL("clicked()"), lambda:self.stateChange("checkBox_hips_tight", "State changed : Hips Tight")) 
            QtCore.QObject.connect(self.checkBox_hips_loose, QtCore.SIGNAL("clicked()"), lambda:self.stateChange("checkBox_hips_loose", "State changed : Hips Loose")) 
            QtCore.QObject.connect(self.checkBox_neck_tight, QtCore.SIGNAL("clicked()"), lambda:self.stateChange("checkBox_neck_tight", "State changed : Neck Tight")) 
            QtCore.QObject.connect(self.checkBox_neck_loose, QtCore.SIGNAL("clicked()"), lambda:self.stateChange("checkBox_neck_loose", "State changed : Neck Loose")) 
            QtCore.QObject.connect(self.checkBox_hands_tight, QtCore.SIGNAL("clicked()"), lambda:self.stateChange("checkBox_hands_tight", "State changed : Hands Tight")) 
            QtCore.QObject.connect(self.checkBox_hands_loose, QtCore.SIGNAL("clicked()"), lambda:self.stateChange("checkBox_hands_loose", "State changed : Other")) 
            QtCore.QObject.connect(self.checkBox_belt_tight, QtCore.SIGNAL("clicked()"), lambda:self.stateChange("checkBox_belt_tight", "State changed : Other")) 
            QtCore.QObject.connect(self.checkBox_belt_loose, QtCore.SIGNAL("clicked()"), lambda:self.stateChange("checkBox_belt_loose", "State changed : Other")) 
            QtCore.QObject.connect(self.checkBox_torso_tight, QtCore.SIGNAL("clicked()"), lambda:self.stateChange("checkBox_torso_tight", "State changed : Other")) 
            QtCore.QObject.connect(self.checkBox_torso_loose, QtCore.SIGNAL("clicked()"), lambda:self.stateChange("checkBox_torso_loose", "State changed : Other")) 
            QtCore.QObject.connect(self.checkBox_head_tight, QtCore.SIGNAL("clicked()"), lambda:self.stateChange("checkBox_head_tight", "State changed : Other")) 
            QtCore.QObject.connect(self.checkBox_hat, QtCore.SIGNAL("clicked()"), lambda:self.stateChange("checkBox_hat", "State changed : Other")) 
            QtCore.QObject.connect(self.checkBox_handheld, QtCore.SIGNAL("clicked()"), lambda:self.stateChange("checkBox_handheld", "State changed : Other")) 
            QtCore.QObject.connect(self.checkBox_beak, QtCore.SIGNAL("clicked()"), lambda:self.stateChange("checkBox_beak", "State changed : Other")) 
            QtCore.QObject.connect(self.checkBox_back, QtCore.SIGNAL("clicked()"), lambda:self.stateChange("checkBox_back", "State changed : Other")) 
            QtCore.QObject.connect(self.checkBox_facemask, QtCore.SIGNAL("clicked()"), lambda:self.stateChange("checkBox_facemask", "State changed : Other")) 
            QtCore.QObject.connect(self.checkBox_face_paint, QtCore.SIGNAL("clicked()"), lambda:self.stateChange("checkBox_face_paint", "State changed : Other")) 
            QtCore.QObject.connect(self.checkBox_costume, QtCore.SIGNAL("clicked()"), lambda:self.stateChange("checkBox_costume", "State changed : Other")) 
            QtCore.QObject.connect(self.checkBox_other, QtCore.SIGNAL("clicked()"), lambda:self.stateChange("checkBox_other", "State changed : Other")) 


            
            ''' line Edits '''        
            QtCore.QObject.connect(self.lineEdit_searchId, QtCore.SIGNAL("textChanged (QString)"), self.filterIds)    
            QtCore.QObject.connect(self.lineEdit_activeName, QtCore.SIGNAL("textChanged (QString)"), lambda:self.lineEditChange("lineEdit_activeName", ""))    
            QtCore.QObject.connect(self.lineEdit_source, QtCore.SIGNAL("textChanged (QString)"), lambda:self.lineEditChange("lineEdit_source", ""))            
            QtCore.QObject.connect(self.lineEdit_texture, QtCore.SIGNAL("textChanged (QString)"), lambda:self.lineEditChange("lineEdit_texture", ""))    
                      
        
            ''' browse buttons '''
            QtCore.QObject.connect(self.pushButton_browse, QtCore.SIGNAL("clicked()"), lambda:self.browseDatabase("pushButton_browse"))  
            QtCore.QObject.connect(self.pushButton_saveBrowse, QtCore.SIGNAL("clicked()"), lambda:self.browseDatabase("pushButton_saveBrowse"))  
            QtCore.QObject.connect(self.pushButton_browse_source, QtCore.SIGNAL("clicked()"), lambda:self.browseItem("pushButton_browse_source", "Item updates : Source"))
            QtCore.QObject.connect(self.pushButton_browse_texture, QtCore.SIGNAL("clicked()"), lambda:self.browseItem("pushButton_browse_texture", "Item updates : Texture"))                 
     
            
            
            QtCore.QObject.connect(self.pushButton_browse_rootAssetDirectory, QtCore.SIGNAL("clicked()"), lambda:self.browseDirectory("pushButton_browse_rootAssetDirectory"))  
            QtCore.QObject.connect(self.pushButton_browse_generatedDirectory, QtCore.SIGNAL("clicked()"), lambda:self.browseDirectory("pushButton_browse_generatedDirectory"))  
                           
            ''' Icon Viewer and Generator '''
            QtCore.QObject.connect(self.checkBox_blackBackground, QtCore.SIGNAL("clicked()"), self.changeBackgroundColor)
            QtCore.QObject.connect(self.pushButton_genIcon, QtCore.SIGNAL("clicked()"), self.generateIcon)
    
            '''
            self.group_view = QtGui.QButtonGroup()
            self.group_view.addButton(self.radioButton_8view)
            self.group_view.addButton(self.radioButton_frontView)
            '''   
           
            ''' Save and Update Json File '''
            QtCore.QObject.connect(self.pushButton_saveAndUpdate, QtCore.SIGNAL("clicked()"), self.saveAndUpdateJsonFile)
    
    
            ''' Generate Duplicate Mesh information '''
            QtCore.QObject.connect(self.pushButton_generateDuplicates, QtCore.SIGNAL("clicked()"), self.generateDuplicates)
            
            ''' Database Verification ''' 
            QtCore.QObject.connect(self.pushButton_fixDatabase, QtCore.SIGNAL("clicked()"), self.fixDatabase)  
            
            print "All Interface Connected "
            
        except:
            print "Error loading the interface"
        

        
    def loadImageFile(self,fileName=""):
        cardFileName = self.iconDirectory.replace("\\","/")+"/" + fileName
        eightViewFileName = self.eightViewDirectory.replace("\\","/")+"/" + fileName.replace("_card.","_comp.")   
        '''    
        print "____________________________"
        print cardFileName
        print eightViewFileName
        print "____________________________"        
        '''
        
        if fileName !="" and os.path.exists(eightViewFileName):   
            #print eightViewFileName 
            self.imagepixmap1=QtGui.QPixmap.fromImage(QtGui.QImage(eightViewFileName))
            self.label_8Preview.setPixmap(self.imagepixmap1)
                      
        if fileName !="" and os.path.exists(cardFileName):          
            self.imagepixmap=QtGui.QPixmap.fromImage(QtGui.QImage(cardFileName))       
               
            #size = self.label_smallPreview.size()
            #self.imagepixmap2=QtGui.QPixmap.scaledToHeight(self.imagepixmap,size.height())
            #self.imagepixmap2=QtGui.QPixmap.scaledToWidth(self.imagepixmap2,size.width())
            self.imagepixmap2=QtGui.QPixmap.scaledToHeight(self.imagepixmap,150)
            self.imagepixmap2=QtGui.QPixmap.scaledToWidth(self.imagepixmap2,150)            
            self.label_smallPreview.setPixmap(self.imagepixmap2)
            self.label_fullPreview.setPixmap(self.imagepixmap)

    def changeBackgroundColor(self):
        if self.checkBox_blackBackground.isChecked():
            #QtGui.QLabel
            self.label_8Preview.setStyleSheet("QLabel { background-color: black }")
            self.label_fullPreview.setStyleSheet("QLabel { background-color: black }")

        else:
            self.label_8Preview.setStyleSheet("QLabel { background-color: white }")
            self.label_fullPreview.setStyleSheet("QLabel { background-color: white }")
            
 
    def loadFile(self,fileName=""):
        '''
        loadFile() :
        This function open the browse dialog to select the .json file if none of the path is entered in the path field.
        After reading the provided .json file it populates the "items" in the list field of the UI.

        '''
        global jsonData
        try:
            AlienbrainMaya.getLatest("Z:/pim/Maya/jsonData/penguin_items.json")
            AlienbrainMaya.getLatest("Z:/pim/Maya/jsonData/penguin_items_artists.json")
        except:
            print "Get latest of Json file."    
        
        fileHandle = ""
        if fileName=="":
            if str(self.lineEdit_filepath.text()) == "":
                fd = QtGui.QFileDialog()
                global jsonDirectory
                defaultDirectory = jsonDirectory
                try:
                    filename = fd.getOpenFileNames(None, "Select json file to open", defaultDirectory, "JSon (*.json )");
                except:
                    filename = fd.getOpenFileNames(None, "Select json file to open", "/home", "JSon (*.json )");
                print str(filename[0])
                self.lineEdit_filepath.setText(filename[0])
            fileHandle = open(str(self.lineEdit_filepath.text())).read()
        else:
            fileHandle = open(fileName).read()
        jsonData = json.loads(fileHandle)
        
        self.lineEdit_searchId.setText(str(""))
        self.lineEdit_activeID.setText(str(""))
        self.lineEdit_activeName.setText(str(""))
        
        if jsonData != "":
            self.lineEdit_searchId.setEnabled(True)
            
            self.pushButton_saveAndUpdate.setEnabled(True)
            self.checkBox_checkIn.setEnabled(True)
            self.pushButton_saveBrowse.setEnabled(True)
            self.pushButton_addID.setEnabled(True)
            self.pushButton_removeID.setEnabled(True)
            self.lineEdit_savefilepath.setText(self.lineEdit_filepath.text())            
            self.checkBox_fix_source.setEnabled(True)
            self.checkBox_fix_texture.setEnabled(True)
            self.checkBox_fix_redemption.setEnabled(True)
            self.pushButton_fixDatabase.setEnabled(True)
            
        
        ''' Populate the "items" in the list field '''
        items = {}
        id = []
        names = []
        
        items = jsonData['items']
        items = sorted(items.iterkeys(), key=lambda x:int(x))
        for secondKey in items:
            name = jsonData['items'][secondKey]['name']
            names.append(name) 
            id.append(secondKey)

        for i in range(0, len(names)): 
            #print int(id[i])  
            self.tableWidget_id.insertRow(i)  
            self.tableWidget_id.setItem(i , 0, QtGui.QTableWidgetItem(id[i]))             
            self.tableWidget_id.setItem(i , 1, QtGui.QTableWidgetItem(names[i]))
             
            self.tableWidget_id_iconGen.insertRow(i)  
            self.tableWidget_id_iconGen.setItem(i , 0, QtGui.QTableWidgetItem(id[i]))             
            self.tableWidget_id_iconGen.setItem(i , 1, QtGui.QTableWidgetItem(names[i])) 
        # to resize the column width based on the text of column-name
        # if extra width is needed add extra " " spaces in the column-name eg. "Name       "    
        self.tableWidget_id.resizeColumnsToContents()
        #self.tableWidget_id_iconGen.resizeColumnsToContents()
        self.allDataIsSaved() 
        
        ''' Files in Icon Directory '''
        try:
            self.iconDirectory = r'Z:\pim\Maya\avatars\penguin\icon\icon_cards'
            self.eightViewDirectory = r'Z:\pim\Maya\avatars\penguin\icon\icon_8view'
            self.files = os.listdir(self.iconDirectory.replace("\\","/"))
        except:
            print "Icon folder could not be found."        


    def filterIds(self):
        global jsonData
        searchKey = str(self.lineEdit_searchId.text())
        print "running"
        #self.tableWidget_duplicates.resizeColumnsToContents()
        
        ''' Empty ListBox '''
        while self.tableWidget_id.rowCount() > 0:
            self.tableWidget_id.removeRow(self.tableWidget_id.rowCount() - 1)
        
        
        ''' Populate the "items" in the list field '''
        items = {}
        id = []
        names = []
        
        items = jsonData['items']
        items = sorted(items.iterkeys(), key=lambda x:int(x))
        for secondKey in items:
            name = jsonData['items'][secondKey]['name']
            names.append(name) 
            id.append(secondKey)
         
       
        counter = 0
        if " " in searchKey:
            searchKey = searchKey.split(" ")
        try:
            searchKey = int(searchKey)
        except:
            pass
        ''' if searchKey is a Number '''
        if isinstance(searchKey, int):
            for i in xrange(len(names)):
                if str(searchKey) in id[i]:
                    self.tableWidget_id.insertRow(counter)  
                    self.tableWidget_id.setItem(counter , 0, QtGui.QTableWidgetItem(id[i]))             
                    self.tableWidget_id.setItem(counter, 1, QtGui.QTableWidgetItem(names[i]))
                    counter += 1


            ''' if searchKey is a List or Tupple '''               
        elif isinstance(searchKey, (list, tuple)):
            hasWildCards = False
            regex = "^"
            for num in xrange(len(searchKey)):
                if ("*" in str(searchKey[num])) or ("?" in str(searchKey[num])):
                    searchKey[num] = searchKey[num].replace("*", r'[\w\s\d]+')
                    searchKey[num] = searchKey[num].replace("?", r'[\w\s\d]')
                    if num < len(searchKey) - 1:
                        searchKey[num] += " "
                    hasWildCards = True
                regex += searchKey[num]    
            regex += "$"
            if hasWildCards: 
                for i in xrange(len(names)):
                    condition = False
                    allitemsCheck = []
                    match = re.match(regex , str(names[i]).lower())
                    try:
                        if match.group(0):
                            condition = True
                    except:
                        allitemsCheck.append('False')
                    if condition:
                        self.tableWidget_id.insertRow(counter)  
                        self.tableWidget_id.setItem(counter , 0, QtGui.QTableWidgetItem(id[i]))             
                        self.tableWidget_id.setItem(counter , 1, QtGui.QTableWidgetItem(names[i]))
                        counter += 1
            else:                
                for i in xrange(len(names)):
                    condition = False
                    allitemsCheck = []
                    for num in xrange(len(searchKey)):
                        if searchKey[num] in str(names[i]).lower():
                            allitemsCheck.append('True')
                        else:
                            allitemsCheck.append('False')
        
                    if not ('False' in allitemsCheck):
                        condition = True                        
                    if condition:
                       self.tableWidget_id.insertRow(counter)  
                       self.tableWidget_id.setItem(counter , 0, QtGui.QTableWidgetItem(id[i]))             
                       self.tableWidget_id.setItem(counter , 1, QtGui.QTableWidgetItem(names[i]))
                       counter += 1               

            ''' if searchKey has Wild cards in it * or ? '''
        elif isinstance(searchKey, str) and (("*" in str(searchKey)) or ("?" in str(searchKey))):
            searchKey = searchKey + "$"
            searchKey = searchKey.replace("*", r'[\w\s\d]+')
            searchKey = searchKey.replace("?", r'[\w\s\d]')
            for i in xrange(len(names)):
                match = re.match(searchKey , str(names[i]).lower())
                try:
                    if match.group():
                        pass
                    self.tableWidget_id.insertRow(counter)  
                    self.tableWidget_id.setItem(counter , 0, QtGui.QTableWidgetItem(id[i]))             
                    self.tableWidget_id.setItem(counter , 1, QtGui.QTableWidgetItem(names[i]))
                    counter += 1
                except:
                    pass 
                
        elif isinstance(searchKey, str):
            for i in xrange(len(names)):
                if searchKey.lower() in str(names[i]).lower():     
                    self.tableWidget_id.insertRow(counter)  
                    self.tableWidget_id.setItem(counter , 0, QtGui.QTableWidgetItem(id[i]))             
                    self.tableWidget_id.setItem(counter , 1, QtGui.QTableWidgetItem(names[i]))
                    counter += 1
                    
        self.tableWidget_id.resizeColumnsToContents()


        ''' Making tableWidget_id_iconGen list similar to tableWidget_id list '''
        
        ''' Empty ListBox '''
        while self.tableWidget_id_iconGen.rowCount() > 0:
            self.tableWidget_id_iconGen.removeRow(self.tableWidget_id_iconGen.rowCount() - 1)   
        
        for counter in xrange(self.tableWidget_id.rowCount()):
            self.tableWidget_id_iconGen.insertRow(counter) 
            itemId =  self.tableWidget_id.item(counter, 0).text()
            itemName =  self.tableWidget_id.item(counter, 1).text()
            self.tableWidget_id_iconGen.setItem(counter , 0, QtGui.QTableWidgetItem(itemId)) 
            self.tableWidget_id_iconGen.setItem(counter , 1, QtGui.QTableWidgetItem(itemName))


    def setSameSelectionInListWidget(self):
        self.tableWidget_id.selectRow(self.tableWidget_id_iconGen.currentRow())


    def loadInfoFromSelectedId(self):
        global jsonData
        self.tableWidget_duplicates.resizeColumnsToContents()
        
        #print self.tableWidget_id_iconGen.currentRow()
        list = self.tableWidget_id.selectedIndexes()
        self.tableWidget_id_iconGen.selectRow(self.tableWidget_id.currentRow())
        #self.tableWidget_id_iconGen.selectRow(self.tableWidget_id.currentRow())
        if len(list) > 0:
            #self.tableWidget_id_iconGen.selectRow(int(self.tableWidget_id.currentRow()))
            
            selectedId = self.tableWidget_id.item(list[0].row(), 0).text()
            #print selectedId
            duplicateID = ""
            duplicateNames = ""
            
            if jsonData != "":
                items = jsonData['items']
            
                if not items == "":
                    ''' Enable UI '''
                    self.pushButton_addDuplicate.setEnabled(True)
                    self.pushButton_removeDuplicate.setEnabled(True)
                    self.lineEdit_activeName.setEnabled(True)
                    self.lineEdit_source.setEnabled(True)
                    self.pushButton_browse_source.setEnabled(True)
                    self.lineEdit_texture.setEnabled(True)                    
                    self.pushButton_browse_texture.setEnabled(True)
            
                    self.checkBox_rebemption.setEnabled(True)
                    self.checkBox_member.setEnabled(True)
                    self.checkBox_hackerBait.setEnabled(True)
                    self.checkBox_size.setEnabled(True)
                    

                    self.checkBox_skin.setEnabled(True) 
                    self.checkBox_in_Progress.setEnabled(True)
                    self.checkBox_feet_tight.setEnabled(True)
                    self.checkBox_feet_loose.setEnabled(True) 
                    self.checkBox_hips_tight.setEnabled(True)
                    self.checkBox_hips_loose.setEnabled(True) 
                    self.checkBox_neck_tight.setEnabled(True) 
                    self.checkBox_neck_loose.setEnabled(True) 
                    self.checkBox_hands_tight.setEnabled(True) 
                    self.checkBox_hands_loose.setEnabled(True) 
                    self.checkBox_belt_tight.setEnabled(True)
                    self.checkBox_belt_loose.setEnabled(True) 
                    self.checkBox_torso_tight.setEnabled(True) 
                    self.checkBox_torso_loose.setEnabled(True)
                    self.checkBox_head_tight.setEnabled(True)
                    self.checkBox_hat.setEnabled(True)
                    self.checkBox_handheld.setEnabled(True) 
                    self.checkBox_beak.setEnabled(True)
                    self.checkBox_back.setEnabled(True)
                    self.checkBox_facemask.setEnabled(True)
                    self.checkBox_face_paint.setEnabled(True)
                    self.checkBox_costume.setEnabled(True)
                    self.checkBox_other.setEnabled(True)
                    

                    
                    '''
                    self.checkBox_head.setEnabled(True)
                    self.checkBox_face.setEnabled(True)
                    self.checkBox_torso.setEnabled(True)
                    self.checkBox_hips.setEnabled(True)
                    self.checkBox_hand.setEnabled(True)
                    self.checkBox_feet.setEnabled(True)
                    self.checkBox_other.setEnabled(True)
                    '''
                    
                    
                    
                    
                    ''' Load Duplicates '''
                    self.lineEdit_activeID.setText(selectedId)
                    self.lineEdit_activeName.setText(jsonData['items'][str(selectedId)]['name'])
                    duplicateID = []
                    try:
                        duplicateID = jsonData['duplicate'][str(selectedId)]
                        duplicateID = duplicateID.split(",")
                    except:
                        pass
                    #except:
                    #    pass
                    ''' Load Member only, Redemption and Hacker Bait '''            
                    
                    memberOnly = bool(jsonData['items'][str(selectedId)]['member'])
                    redemption = bool(jsonData['items'][str(selectedId)]['redemption'])
                    hackerBait = bool(jsonData['items'][str(selectedId)]['hackerbait']) 
                    itemSize   = jsonData['items'][str(selectedId)]['size']
                    
                    self.checkBox_member.setChecked(memberOnly)
                    self.checkBox_rebemption.setChecked(redemption)
                    self.checkBox_hackerBait.setChecked(hackerBait)
                    if itemSize==1:
                        self.checkBox_size.setChecked(True)
                    elif itemSize==0:
                        self.checkBox_size.setChecked(False)
                    
                    
                    ''' Load '''
                    try:
                        self.lineEdit_source.setText(jsonData['items'][str(selectedId)]['sourceMesh'])
                    except:
                        self.lineEdit_source.setText("")
                    ''' reset all check boxes and line edits '''
                    self.lineEdit_texture.setText("")

                    self.checkBox_skin.setChecked(False) 
                    self.checkBox_in_Progress.setChecked(False)
                    self.checkBox_feet_tight.setChecked(False)
                    self.checkBox_feet_loose.setChecked(False) 
                    self.checkBox_hips_tight.setChecked(False)
                    self.checkBox_hips_loose.setChecked(False) 
                    self.checkBox_neck_tight.setChecked(False) 
                    self.checkBox_neck_loose.setChecked(False) 
                    self.checkBox_hands_tight.setChecked(False) 
                    self.checkBox_hands_loose.setChecked(False) 
                    self.checkBox_belt_tight.setChecked(False)
                    self.checkBox_belt_loose.setChecked(False) 
                    self.checkBox_torso_tight.setChecked(False) 
                    self.checkBox_torso_loose.setChecked(False)
                    self.checkBox_head_tight.setChecked(False)
                    self.checkBox_hat.setChecked(False)
                    self.checkBox_handheld.setChecked(False) 
                    self.checkBox_beak.setChecked(False)
                    self.checkBox_back.setChecked(False)
                    self.checkBox_facemask.setChecked(False)
                    self.checkBox_face_paint.setChecked(False)
                    self.checkBox_costume.setChecked(False)
                    self.checkBox_other.setChecked(False)
                    

                    '''
                    self.checkBox_head.setChecked(False)
                    self.checkBox_face.setChecked(False)
                    self.checkBox_torso.setChecked(False)
                    self.checkBox_hips.setChecked(False)
                    self.checkBox_hand.setChecked(False)
                    self.checkBox_feet.setChecked(False)
                    self.checkBox_other.setChecked(False)
                    '''
                             


                    for i in xrange(len(self.files)):
                        if str(selectedId) == str(re.findall(r'[0-9]+', self.files[i])[0]):
                            self.loadImageFile(fileName=self.files[i])     
                            break
     
                    slots = jsonData['items'][str(selectedId)]['slots'] 
                    
                    if not slots == "":
                        try:
                            self.lineEdit_texture.setText(str(jsonData['items'][str(selectedId)]['colortex']))
                            self.lineEdit_texture.setEnabled(True)
                            self.pushButton_browse_texture.setEnabled(True)
                        except:
                            pass
                        try:
                            read = str(jsonData['items'][str(selectedId)]['slots']['skin'])
                            self.checkBox_skin.setChecked(True)
                            #self.lineEdit_face.setEnabled(True)
                        except:
                            pass
                        try:
                            read = str(jsonData['items'][str(selectedId)]['slots']['in_Progress'])
                            self.checkBox_in_Progress.setChecked(True)
                        except:
                            pass
                        try:
                            read = str(jsonData['items'][str(selectedId)]['slots']['feet_tight'])
                            self.checkBox_feet_tight.setChecked(True)
                        except:
                            pass
                        try:
                            read = str(jsonData['items'][str(selectedId)]['slots']['feet_loose'])
                            self.checkBox_feet_loose.setChecked(True)
                        except:
                            pass                
                        try:
                            read = str(jsonData['items'][str(selectedId)]['slots']['hips_tight'])
                            self.checkBox_hips_tight.setChecked(True)
                        except:
                            pass                                
                        try:
                            read = str(jsonData['items'][str(selectedId)]['slots']['hips_loose'])
                            self.checkBox_hips_loose.setChecked(True)
                        except:
                            pass
                        try:
                            read = str(jsonData['items'][str(selectedId)]['slots']['hips_loose'])
                            self.checkBox_hips_loose.setChecked(True)
                        except:
                            pass                    
                        try:
                            read = str(jsonData['items'][str(selectedId)]['slots']['neck_tight'])
                            self.checkBox_neck_tight.setChecked(True)
                        except:
                            pass             
                        try:
                            read = str(jsonData['items'][str(selectedId)]['slots']['hands_tight'])
                            self.checkBox_in_hands_tight.setChecked(True)
                        except:
                            pass
                        try:
                            read = str(jsonData['items'][str(selectedId)]['slots']['hands_loose'])
                            self.checkBox_hands_loose.setChecked(True)
                        except:
                            pass                        
                        try:
                            read = str(jsonData['items'][str(selectedId)]['slots']['belt_tight'])
                            self.checkBox_belt_tight.setChecked(True)
                        except:
                            pass                        
                        try:
                            read = str(jsonData['items'][str(selectedId)]['slots']['belt_loose'])
                            self.checkBox_belt_loose.setChecked(True)
                        except:
                            pass                                               
                        try:
                            read = str(jsonData['items'][str(selectedId)]['slots']['torso_tight'])
                            self.checkBox_torso_tight.setChecked(True)
                        except:
                            pass  
                        try:
                            read = str(jsonData['items'][str(selectedId)]['slots']['torso_loose'])
                            self.checkBox_torso_loose.setChecked(True)
                        except:
                            pass                       
                        try:
                            read = str(jsonData['items'][str(selectedId)]['slots']['head_tight'])
                            self.checkBox_head_tight.setChecked(True)
                        except:
                            pass                        
                        try:
                            read = str(jsonData['items'][str(selectedId)]['slots']['hat'])
                            self.checkBox_hat.setChecked(True)
                        except:
                            pass                        
                        try:
                            read = str(jsonData['items'][str(selectedId)]['slots']['handheld'])
                            self.checkBox_in_handheld.setChecked(True)
                        except:
                            pass
                        try:
                            read = str(jsonData['items'][str(selectedId)]['slots']['beak'])
                            self.checkBox_beak.setChecked(True)
                        except:
                            pass                          
                        try:
                            read = str(jsonData['items'][str(selectedId)]['slots']['back'])
                            self.checkBox_back.setChecked(True)
                        except:
                            pass                          
                        try:
                            read = str(jsonData['items'][str(selectedId)]['slots']['facemask'])
                            self.checkBox_facemask.setChecked(True)
                        except:
                            pass                          
                        try:
                            read = str(jsonData['items'][str(selectedId)]['slots']['costume'])
                            self.checkBox_costume.setChecked(True)
                        except:
                            pass                          
                        try:
                            read = str(jsonData['items'][str(selectedId)]['slots']['other'])
                            self.checkBox_other.setChecked(True)
                        except:
                            pass                          
                                                                            
                                        
                '''  --  Convert duplicateID array into int array '''
                       
                for i in xrange(len(duplicateID)):
                    duplicateID[i] = int(duplicateID[i])
                duplicateID.sort()
                #duplicateID = sorted(duplicateID,key=lambda x:int(x)) 
               
                
                '''   --  clear Duplicate Table  '''
                '''       Does not work for some reason 
                    for i in range (0, self.tableWidget_duplicates.rowCount() - 1):
                        self.tableWidget_duplicates.removeRow(i)
                '''
                while self.tableWidget_duplicates.rowCount() > 0:
                    self.tableWidget_duplicates.removeRow(self.tableWidget_duplicates.rowCount() - 1)
        
        
                if len(duplicateID) > 0:
                    for i in range(0, len(duplicateID)):
                        self.tableWidget_duplicates.insertRow(i)
                        self.tableWidget_duplicates.setItem(i, 0, QtGui.QTableWidgetItem(str(duplicateID[i])))
                        ''' find name of the id and insert name is another column '''
                        duplicateName = jsonData['items'][str(duplicateID[i])]['name']
                        self.tableWidget_duplicates.setItem(i, 1, QtGui.QTableWidgetItem(duplicateName))     
                        
                self.tableWidget_duplicates.resizeColumnsToContents()
                
                
                
   
    def addDuplicate(self):
        print "Add Duplicates"
        '''
        list = self.tableWidget_id.selectedIndexes()
        selectedId = self.tableWidget_id.item(list[0].row(), 0).text()
        '''
        selectedID = self.lineEdit_activeID.text()
        duplicateID = []
        items = jsonData['items']
        try:
            duplicateID = jsonData['duplicate'][str(selectedID)]

            
            if isinstance(duplicateID,list) :
                duplicateID = sorted(duplicateID, key=lambda x:int(x))
            else:
                try:
                    duplicateID = [int(duplicateID)]
                except:
                    QtGui.QErrorMessage.showMessage(QtGui.QErrorMessage.qtHandler(), "Error: " + "ID entered is not a number")
        except:
            pass
        
        newItem = int(str(self.lineEdit_addDuplicates.text()))
        if str(newItem) == "":
            QtGui.QErrorMessage.showMessage(QtGui.QErrorMessage.qtHandler(), "Error: " + "First enter Duplicate Id in text field")
        

        elif not newItem in duplicateID:
            duplicateName = ""
            try:
                duplicateName = jsonData['items'][str(newItem)]['name']
            except:
                print "Error: ID does not exist"  
                             

            
            ''' Adding new ID in jsonData ''' 
            if duplicateName!="":
                self.tableWidget_duplicates.insertRow(self.tableWidget_duplicates.rowCount())
                self.tableWidget_duplicates.setItem(self.tableWidget_duplicates.rowCount() - 1, 0, QtGui.QTableWidgetItem(newItem))  
                self.tableWidget_duplicates.setItem(self.tableWidget_duplicates.rowCount() - 1, 1, QtGui.QTableWidgetItem(duplicateName))

                duplicateID.append(int(newItem))
                duplicateID.sort()
                
                jsonData['duplicate'][str(selectedID)] = duplicateID
       
                ''' Sorting and arranging the Duplicate Table again '''
                while self.tableWidget_duplicates.rowCount() > 0:
                    self.tableWidget_duplicates.removeRow(self.tableWidget_duplicates.rowCount() - 1)

                if len(duplicateID) > 0:
                    for i in range(0, len(duplicateID)):
                        self.tableWidget_duplicates.insertRow(i)
                        self.tableWidget_duplicates.setItem(i, 0, QtGui.QTableWidgetItem(str(duplicateID[i])))
                        ''' find name of the id and insert name is another column '''
                        duplicateName = jsonData['items'][str(duplicateID[i])]['name']
                        self.tableWidget_duplicates.setItem(i, 1, QtGui.QTableWidgetItem(duplicateName))     
                
                self.tableWidget_duplicates.resizeColumnsToContents()
                self.lineEdit_status.setText("Added : " + str(newItem) + " " + duplicateName)

        else:
            # error message 
            QtGui.QErrorMessage.showMessage(QtGui.QErrorMessage.qtHandler(), "Error: " + "Item already exists in duplicate list")
    
        self.tableWidget_duplicates.setCurrentItem (QtGui.QTableWidgetItem(newItem))
        self.haveUnsavedData()
        
    def removeDuplicate(self):
        itemID = self.lineEdit_activeID.text()
        duplicateID = ""
        

        items = jsonData['items']
        duplicateID = jsonData['duplicate'][str(itemID)]
        
        if len(duplicateID) >= 1:
            '''  --  Convert duplicateID array into int array '''
            for i in range(0, len(duplicateID)):
                duplicateID[i] = int(duplicateID[i])
            duplicateID.sort()
            
            list = self.tableWidget_duplicates.selectedIndexes()
            selectedId = self.tableWidget_duplicates.item(list[0].row(), 0).text()        
            print "selectedId removed"
            duplicateID.remove(int(selectedId))
            duplicateID.sort()
            jsonData['duplicate'][str(itemID)]= duplicateID 
            self.tableWidget_duplicates.removeRow(list[0].row())
            duplicateName = jsonData['items'][str(selectedId)]['name']
            self.lineEdit_status.setText("Removed : " + str(selectedId) + " " + duplicateName)
            self.haveUnsavedData()
        else:
            pass

    def addID(self):
        global jsonData
        
        #self.emit(QtGui.QInputDialog.getText(None, "Enter New ID", "New ID", QtGui.QLineEdit.Normal, "16133"))
        (newId, okCancel) = QtGui.QInputDialog.getText(None, "Enter New ID", "New ID", QtGui.QLineEdit.Normal, "")
        newId = str(newId)
        print newId
        if okCancel:
            try:
                try:
                    int(newId)
                except:
                    print "Not an integer value"
                #items = jsonData['items']
                try:
                    entryValue = jsonData['items'][str(newId)]
                    print entryValue 
                    QtGui.QErrorMessage.showMessage(QtGui.QErrorMessage.qtHandler(), "Error: " + "Item already exists in the list")
                except:
                    (newName, okCancel) = QtGui.QInputDialog.getText(None, "Enter New ID", "New Name", QtGui.QLineEdit.Normal, "New Id Name")
                    jsonData['items'][newId] = {}
                
                    if newName != "":
                        ''' new list is assigned as jsonData['items'][newId] ''' 
                        jsonData['items'][newId]['name'] = str(newName)
                        jsonData['items'][newId]['colTex'] = ""
                        jsonData['items'][newId]['member'] = False
                        jsonData['items'][newId]['hackerbait'] = False
                        jsonData['items'][newId]['redemption'] = False
                        jsonData['items'][newId]['size'] = 0
                        jsonData['items'][newId]['slots'] = {}
                
                        
                        ''' Populate the "items" in the list field '''
                        while self.tableWidget_id.rowCount() > 0:
                            self.tableWidget_id.removeRow(self.tableWidget_id.rowCount() - 1)
                                        
                        items = {}
                        id = []
                        names = []
                        items = jsonData['items']
                        items = sorted(items.iterkeys(), key=lambda x:int(x))
                        for secondKey in items:
                            name = jsonData['items'][secondKey]['name']
                            names.append(name) 
                            id.append(secondKey)
                        for i in range(0, len(names)): 
                            #print int(id[i])  
                            self.tableWidget_id.insertRow(i)  
                            self.tableWidget_id.setItem(i , 0, QtGui.QTableWidgetItem(id[i]))             
                            self.tableWidget_id.setItem(i , 1, QtGui.QTableWidgetItem(names[i])) 
                        # to resize the column width based on the text of column-name
                        # if extra width is needed add extra " " spaces in the column-name eg. "Name       "    
                        self.tableWidget_id.resizeColumnsToContents()
                        self.lineEdit_status.setText("New Id Added : " + str(newId) + " " + str(newName))
                        self.haveUnsavedData()
                    else:
                        QtGui.QErrorMessage.showMessage(QtGui.QErrorMessage.qtHandler(), "Error: " + "Item Name not entered")
                         
            except:
                print inspect.stack()
                if okCancel:
                    self.addID()
        



        
            
            
                    
        '''
        warningDlg = QtGui.QMessageBox(QtGui.QMessageBox.Warning, " %d potentially dangerous actions" % len("dangerMsgs"), "You are about to apply %d actions that may be potentially dangerous. Proceed?" % len("dangerMsgs"),
                                 QtGui.QMessageBox.Ok | QtGui.QMessageBox.Cancel,
                                 self)
        details = "\n".join("dangerMsgs")
        warningDlg.setDetailedText(details)
        result = warningDlg.exec_()
        '''       

    def removeID(self):
        global jsonData
        list = self.tableWidget_id.selectedIndexes()
        selectedId = self.tableWidget_id.item(list[0].row(), 0).text()
        print selectedId
        selectedIdName = ""
        if jsonData != "":
            #jsonData.remove(jsonData['items'][str(selectedId)])
            if selectedId != "":
                try:
                    selectedIdName = jsonData['items'][str(selectedId)]['name']
                except:
                    pass
                del jsonData['items'][str(selectedId)]
                items = {}
                id = []
                names = []
                items = jsonData['items']
                items = sorted(items.iterkeys(), key=lambda x:int(x))
                for secondKey in items:
                    name = jsonData['items'][secondKey]['name']
                    names.append(name) 
                    id.append(secondKey)
    
                '''
                while self.tableWidget_id.rowCount() > 0:
                    self.tableWidget_id.removeRow(self.tableWidget_id.rowCount() - 1)
                    
                                    
                for i in range(0, len(names)):  
                    self.tableWidget_id.insertRow(i)  
                    self.tableWidget_id.setItem(i , 0, QtGui.QTableWidgetItem(id[i]))             
                    self.tableWidget_id.setItem(i , 1, QtGui.QTableWidgetItem(names[i])) 
                '''
                self.tableWidget_id.removeRow(list[0].row())
                # to resize the column width based on the text of column-name
                # if extra width is needed add extra " " spaces in the column-name eg. "Name "    
                self.tableWidget_id.resizeColumnsToContents()
                self.lineEdit_status.setText("Id Removed : " + str(selectedId) + " " + str(selectedIdName))
                self.haveUnsavedData()                
                
                
                     

    def stateChange(self, sender, msg):
        itemID = self.lineEdit_activeID.text()        
        items = jsonData['items']
        if sender == "checkBox_member":
            jsonData['items'][str(itemID)]['member'] = self.checkBox_member.isChecked()
        elif sender == "checkBox_rebemption":
            jsonData['items'][str(itemID)]['redemption'] = self.checkBox_rebemption.isChecked()
        elif sender == "checkBox_hackerBait":
            jsonData['items'][str(itemID)]['hackerbait'] = self.checkBox_hackerBait.isChecked()
        elif sender == "checkBox_size":
            if self.checkBox_size.isChecked():
                jsonData['items'][str(itemID)]['size'] = 1
            else:
                jsonData['items'][str(itemID)]['size'] = 0             
        
        elif sender == "checkBox_skin":  
            if self.checkBox_skin.isChecked():
                jsonData['items'][str(itemID)]['slots']['skin'] = ""
            else:
                del jsonData['items'][str(itemID)]['slots']['skin']  
        
        elif sender == "checkBox_in_Progress":  
            if self.checkBox_in_Progress.isChecked():
                jsonData['items'][str(itemID)]['slots']['in_Progress'] = ""
            else:
                del jsonData['items'][str(itemID)]['slots']['in_Progress']        
        
        elif sender == "checkBox_feet_tight":  
            if self.checkBox_feet_tight.isChecked():
                jsonData['items'][str(itemID)]['slots']['feet_tight'] = ""
            else:
                del jsonData['items'][str(itemID)]['slots']['feet_tight']           
        
        elif sender == "checkBox_feet_loose":  
            if self.checkBox_feet_loose.isChecked():
                jsonData['items'][str(itemID)]['slots']['feet_loose'] = ""
            else:
                del jsonData['items'][str(itemID)]['slots']['feet_loose']           
        
        elif sender == "checkBox_hips_tight":  
            if self.checkBox_hips_tight.isChecked():
                jsonData['items'][str(itemID)]['slots']['hips_tight'] = ""
            else:
                del jsonData['items'][str(itemID)]['slots']['hips_tight']            
        
        elif sender == "checkBox_hips_loose":  
            if self.checkBox_hips_loose.isChecked():
                jsonData['items'][str(itemID)]['slots']['hips_loose'] = ""
            else:
                del jsonData['items'][str(itemID)]['slots']['hips_tight']              

        elif sender == "checkBox_neck_tight":  
            if self.checkBox_neck_tight.isChecked():
                jsonData['items'][str(itemID)]['slots']['neck_tight'] = ""
            else:
                del jsonData['items'][str(itemID)]['slots']['neck_tight']            

        elif sender == "checkBox_neck_loose":  
            if self.checkBox_neck_loose.isChecked():
                jsonData['items'][str(itemID)]['slots']['neck_loose'] = ""
            else:
                del jsonData['items'][str(itemID)]['slots']['neck_loose']    

        elif sender == "checkBox_hands_tight":  
            if self.checkBox_hands_tight.isChecked():
                jsonData['items'][str(itemID)]['slots']['hands_tight'] = ""
            else:
                del jsonData['items'][str(itemID)]['slots']['hands_tight']            
        
        elif sender == "checkBox_hands_loose":  
            if self.checkBox_hands_loose.isChecked():
                jsonData['items'][str(itemID)]['slots']['hands_loose'] = ""
            else:
                del jsonData['items'][str(itemID)]['slots']['hands_loose']    

        elif sender == "checkBox_belt_tight":  
            if self.checkBox_belt_tight.isChecked():
                jsonData['items'][str(itemID)]['slots']['belt_tight'] = ""
            else:
                del jsonData['items'][str(itemID)]['slots']['belt_tight']                    
                
        elif sender == "checkBox_belt_loose":  
            if self.checkBox_belt_loose.isChecked():
                jsonData['items'][str(itemID)]['slots']['belt_loose'] = ""
            else:
                del jsonData['items'][str(itemID)]['slots']['belt_loose']                    
                
        elif sender == "checkBox_torso_tight":  
            if self.checkBox_torso_tight.isChecked():
                jsonData['items'][str(itemID)]['slots']['torso_tight'] = ""
            else:
                del jsonData['items'][str(itemID)]['slots']['torso_tight']                    
                
        elif sender == "checkBox_torso_loose":  
            if self.checkBox_torso_loose.isChecked():
                jsonData['items'][str(itemID)]['slots']['torso_loose'] = ""
            else:
                del jsonData['items'][str(itemID)]['slots']['torso_loose']                                                    
                
        elif sender == "checkBox_head_tight":  
            if self.checkBox_head_tight.isChecked():
                jsonData['items'][str(itemID)]['slots']['head_tight'] = ""
            else:
                del jsonData['items'][str(itemID)]['slots']['head_tight']         
                
        elif sender == "checkBox_hat":  
            if self.checkBox_hat.isChecked():
                jsonData['items'][str(itemID)]['slots']['hat'] = ""
            else:
                del jsonData['items'][str(itemID)]['slots']['hat']                         
                
        elif sender == "checkBox_handheld":  
            if self.checkBox_handheld.isChecked():
                jsonData['items'][str(itemID)]['slots']['handheld'] = ""
            else:
                del jsonData['items'][str(itemID)]['slots']['handheld']                         
                
        elif sender == "checkBox_beak":  
            if self.checkBox_beak.isChecked():
                jsonData['items'][str(itemID)]['slots']['beak'] = ""
            else:
                del jsonData['items'][str(itemID)]['slots']['beak']                         
                
        elif sender == "checkBox_back":  
            if self.checkBox_back.isChecked():
                jsonData['items'][str(itemID)]['slots']['back'] = ""
            else:
                del jsonData['items'][str(itemID)]['slots']['back']                         
                                
        elif sender == "checkBox_facemask":  
            if self.checkBox_facemask.isChecked():
                jsonData['items'][str(itemID)]['slots']['facemask'] = ""
            else:
                del jsonData['items'][str(itemID)]['slots']['facemask']                         
                
        elif sender == "checkBox_face_paint":  
            if self.checkBox_face_paint.isChecked():
                jsonData['items'][str(itemID)]['slots']['face_paint'] = ""
            else:
                del jsonData['items'][str(itemID)]['slots']['face_paint']                         
                                
        elif sender == "checkBox_costume":  
            if self.checkBox_costume.isChecked():
                jsonData['items'][str(itemID)]['slots']['costume'] = ""
            else:
                del jsonData['items'][str(itemID)]['slots']['costume']         
                
        elif sender == "checkBox_other":  
            if self.checkBox_other.isChecked():
                jsonData['items'][str(itemID)]['slots']['other'] = ""
            else:
                del jsonData['items'][str(itemID)]['slots']['other']                         
                
                
                                        
        '''
        elif sender == "checkBox_head":
            self.lineEdit_head.setEnabled(self.checkBox_head.isChecked())
            self.pushButton_browse_head.setEnabled(self.checkBox_head.isChecked())    
            if self.checkBox_head.isChecked():
                jsonData['items'][str(itemID)]['slots']['head'] = ""
            else:
                del jsonData['items'][str(itemID)]['slots']['head']  
        
        elif sender == "checkBox_face":
            self.lineEdit_face.setEnabled(self.checkBox_face.isChecked())
            self.pushButton_browse_face.setEnabled(self.checkBox_face.isChecked()) 
            jsonData['items'][str(itemID)]['slots']['face'] = self.checkBox_face.isChecked()           
            if self.checkBox_face.isChecked():
                jsonData['items'][str(itemID)]['slots']['face'] = ""
            else:
                del jsonData['items'][str(itemID)]['slots']['face']  
                        
        elif sender == "checkBox_torso":
            self.lineEdit_torso.setEnabled(self.checkBox_torso.isChecked())
            self.pushButton_browse_torso.setEnabled(self.checkBox_torso.isChecked())
            jsonData['items'][str(itemID)]['slots']['torso'] = self.checkBox_torso.isChecked()
            if self.checkBox_torso.isChecked():
                jsonData['items'][str(itemID)]['slots']['torso'] = ""
            else:
                del jsonData['items'][str(itemID)]['slots']['torso']  
        
        elif sender == "checkBox_hips":
            self.lineEdit_hips.setEnabled(self.checkBox_hips.isChecked())
            self.pushButton_browse_hips.setEnabled(self.checkBox_hips.isChecked())
            jsonData['items'][str(itemID)]['slots']['hips'] = self.checkBox_hips.isChecked()
            if self.checkBox_hips.isChecked():
                jsonData['items'][str(itemID)]['slots']['hips'] = ""
            else:
                del jsonData['items'][str(itemID)]['slots']['hips'] 
        
        elif sender == "checkBox_hand":
            self.lineEdit_hand.setEnabled(self.checkBox_hand.isChecked())
            self.pushButton_browse_hand.setEnabled(self.checkBox_hand.isChecked())
            jsonData['items'][str(itemID)]['slots']['hand'] = self.checkBox_hand.isChecked()
            if self.checkBox_hand.isChecked():
                jsonData['items'][str(itemID)]['slots']['hand'] = ""
            else:
                del jsonData['items'][str(itemID)]['slots']['hand']  
                       
        elif sender == "checkBox_feet":
            self.lineEdit_feet.setEnabled(self.checkBox_feet.isChecked())
            self.pushButton_browse_feet.setEnabled(self.checkBox_feet.isChecked())
            if self.checkBox_feet.isChecked():
                jsonData['items'][str(itemID)]['slots']['feet'] = ""
            else:
                del jsonData['items'][str(itemID)]['slots']['feet'] 
                                      
        elif sender == "checkBox_other":
            self.lineEdit_other.setEnabled(self.checkBox_other.isChecked()) 
            self.pushButton_browse_other.setEnabled(self.checkBox_other.isChecked())
            if self.checkBox_other.isChecked():
                jsonData['items'][str(itemID)]['slots']['other'] = ""
            else:
                del jsonData['items'][str(itemID)]['slots']['other']             

        '''                
        self.lineEdit_status.setText(msg)    
        self.haveUnsavedData()
            
    def lineEditChange(self, sender, msg):
        itemID = self.lineEdit_activeID.text()        
        items = jsonData['items']
        #jsonData['duplicate'][str(itemID)]
        if not self.tableWidget_id.hasFocus(): 
            '''
            if sender == "checkBox_head":
                jsonData['items'][str(itemID)]['slots']['head'] = str(self.lineEdit_head.text())           
            elif sender == "checkBox_face":
                jsonData['items'][str(itemID)]['slots']['face'] = str(self.lineEdit_face.text())             
            elif sender == "checkBox_torso":
                jsonData['items'][str(itemID)]['slots']['torso'] = str(self.lineEdit_torso.text())   
            elif sender == "checkBox_hips":
                jsonData['items'][str(itemID)]['slots']['hips'] = str(self.lineEdit_hips.text())   
            elif sender == "checkBox_feet":
                jsonData['items'][str(itemID)]['slots']['feet'] = str(self.lineEdit_feet.text())               
            elif sender == "checkBox_other":
                jsonData['items'][str(itemID)]['slots']['other'] = str(self.lineEdit_other.text())
            '''
            
            if sender == "lineEdit_activeName":
                jsonData['items'][str(itemID)]['name'] = str(self.lineEdit_activeName.text())   
                if self.lineEdit_activeName.hasFocus():
                    msg = str(itemID) + "'s name changed to :" + str(self.lineEdit_activeName.text())
                list = self.tableWidget_id.selectedIndexes()
                if len(list) > 0: 
                    self.tableWidget_id.setItem(list[0].row() , 1, QtGui.QTableWidgetItem(str(self.lineEdit_activeName.text()))) 
            elif sender == "lineEdit_source": 
                jsonData['items'][str(itemID)]['sourceMesh'] = str(self.lineEdit_source.text())
                if self.lineEdit_source.hasFocus():
                    msg = str(itemID) + "'s source Mesh changed to :" + str(self.lineEdit_source.text())
            elif sender == "lineEdit_texture": 
                jsonData['items'][str(itemID)]['colortex'] = str(self.lineEdit_texture.text())
                if self.lineEdit_texture.hasFocus():
                    msg = str(itemID) + "'s texture changed to :" + str(self.lineEdit_texture.text())
                    
                                        
            self.lineEdit_status.setText(msg)
            self.haveUnsavedData()

    def browseDatabase(self, sender):
        fd = QtGui.QFileDialog()
        global jsonDirectory    
        defaultDirectory = jsonDirectory
        if sender == "pushButton_browse": 
            if os.path.exists(defaultDirectory):
                fileName = fd.getOpenFileName(None, "Select json file to open", defaultDirectory, "Json (*.json )");
            else:
                fileName = fd.getOpenFileName(None, "Select json file to open", "/home", "Json (*.json )"); 
            if fileName != "":
                self.lineEdit_filepath.setText(str(fileName))
        elif sender == "pushButton_saveBrowse":
            if os.path.exists(defaultDirectory):
                fileName = fd.getOpenFileName(None, "Select json file to save", defaultDirectory, "Json (*.json )");
            else:
                fileName = fd.getOpenFileName(None, "Select json file to save", "/home", "Json (*.json )");
            if fileName != "":   
                self.lineEdit_savefilepath.setText(str(fileName))
    
    def browseDirectory(self,sender):
        fd = QtGui.QFileDialog()
        global meshDirectoryPath
        directoryPath = meshDirectoryPath
        if os.path.exists(directoryPath):
            fd.setDirectory(directoryPath)
        else:
            pass
        directoryPath = fd.getExistingDirectory().replace("\\", "/")
        if sender =="pushButton_browse_rootAssetDirectory":
            self.lineEdit_rootAssetDirectory.setText(directoryPath)
        elif sender =="pushButton_browse_generatedDirectory":
            self.lineEdit_generatedDirectory.setText(directoryPath)
                
  
            
    def browseItem(self, sender, msg):
        fd = QtGui.QFileDialog()
        global meshDirectoryPath
        defaultDirectory = meshDirectoryPath
        # I divided "if" condition here because of type of files QFileDialog is browsing.
        if os.path.exists(defaultDirectory):
            fileName = fd.getOpenFileNames(None, "Select directory ", defaultDirectory);
        else:
            fileName = fd.getOpenFileNames(None, "Select directory ", "/home");
        try:
            temp, temp, fileName = str(fileName[0]).rpartition("\\")     
        except:
            pass
        if sender == "pushButton_browse_source" :
            if fileName != "":  
                self.lineEdit_source.setText(fileName)
        elif sender == "pushButton_browse_texture" :
            self.lineEdit_texture.setText(fileName) 
        else:
            '''           
            if os.path.exists(defaultDirectory):
                fileName = fd.getOpenFileNames(None, "Select directory ", defaultDirectory,"Mmf (*.mmf )");
            else:
                fileName = fd.getOpenFileNames(None, "Select directory ", "/home","Mmf (*.mmf )");
            try:
                temp, temp, fileName = str(fileName[0]).rpartition("\\")     
            except:
                pass
            '''
            if fileName != "":          
                if sender == "pushButton_browse_head" :
                    self.lineEdit_head.setText(fileName)
                  
                    
                    
                '''
                if sender == "pushButton_browse_face" :
                    self.lineEdit_face.setText(fileName)
                if sender == "pushButton_browse_torso" :
                    self.lineEdit_torso.setText(fileName)        
                if sender == "pushButton_browse_hips" :
                    self.lineEdit_hips.setText(fileName)
                if sender == "pushButton_browse_hand" :
                    self.lineEdit_hand.setText(fileName)
                if sender == "pushButton_browse_feet" :
                    self.lineEdit_feet.setText(fileName)            
                if sender == "pushButton_browse_other" :
                    self.lineEdit_other.setText(fileName)
                '''
            self.haveUnsavedData()
            
        
    def haveUnsavedData(self):
        self.pushButton_saveAndUpdate.setStyleSheet("background-color: rgb(255, 179, 179);")

    def allDataIsSaved(self):
        self.pushButton_saveAndUpdate.setStyleSheet("background-color: rgb(188, 255, 190);")        
 
    def saveAndUpdateJsonFile(self,filePath="",checkIn=False):
        print " Save "
        if filePath=="":
            filePath = str(self.lineEdit_savefilepath.text()).replace("\\", "/")
            directory, temp, fileName = filePath.rpartition("/")
            print directory

        if platform=='standalone':
            maya.standalone.initialize()

        print self.checkBox_checkIn.isChecked()
        try:
            print AlienbrainMaya.checkOutFile(filePath,multi=True)
        except:
            print "File could not be checked-out, please check path and permissions."
        try:
            fileHandle = open(filePath, "w")
            fileData = json.dumps(jsonData, sort_keys=True)                
            fileHandle.write(fileData)
            fileHandle.close()
            print fileData
            ''' do not use following command'''
            #fileHandle.write(json.dumps(jsonData, sort_keys=True))
        except:
            if not os.path.isdir(directory):
                print "Directory does not exist. "
            QtGui.QErrorMessage.showMessage(QtGui.QErrorMessage.qtHandler(), "Error: " + "writing file, make sure file exists and checked-out by you.")
            
            
            
        if checkIn==False:
            try:
                if self.checkBox_checkIn.isChecked():
                    print 'Check-in'
                    print AlienbrainMaya.checkInFile(filePath,comment="Updated by Catalog Tool")
            except:
                print "File not checked-in"
        elif checkIn==True:
            AlienbrainMaya.checkInFile(filePath,comment="Updated by Catalog Tool")
                
        #json.dumps(data, sort_keys=True)
        
        self.allDataIsSaved()
        
        #else:
        #    QtGui.QErrorMessage.showMessage(QtGui.QErrorMessage.qtHandler(), "Error: " + "Directory doesn't exist")


    def duplicateSourceFileVerifier(self):
        global jsonData
        duplicates = []
        itemIDs = []
        for key, value in jsonData['items'].iteritems():
            itemIDs.append(int(key))
            
        for num in xrange(len(itemIDs)):
            sourceFile = jsonData['items'][str(itemIDs[num])][sourceMesh]
            sourceFileNumber = re.findall(r'[0-9]+', sourceFile)[0]             
            duplicateList = jsonData['items'][str(itemIDs[num])]['duplicates']
            if len(duplicateList)>0:
                for numD in xrange(duplicateList):
                    pass
                    
                sys.stdout.write("Source : "+ str(itemIDs[num])+ "  Dup : "+ str (duplicateList) + "\n" )
                
    def fileExistswithID(self,id,list):
        for i in xrange(len(list)):
            if int(id) == int(re.findall(r'[0-9]+', list[i])[0]):
                return list[i]
        return ""
            

    def jsonTextureVerification(self):
        global jsonData
        # generate texture file list, if it already not generated.
        global textureFilePathList
        global texFileList
        try:
            if not len(textureFilePathList)>=1:
                self.generateTextureList()
        except:
            print "generating Texture File List"
            self.generateTextureList()
        itemIDs = []
        for key, value in jsonData['items'].iteritems():
            itemIDs.append(int(key))
        itemIDs.sort()    
        filtered = []
        idschanged = ""
        idFilesNotPresent = []
        filesNotFound = []
        haveUnsavedData = False
        duplicates,duplicateAndParent = self.generateDuplicateParentPair()
        for num in xrange(len(itemIDs)):
            print str(itemIDs[num])

            # If it is a Redemption item
            isRedemption = jsonData['items'][str(itemIDs[num])]['redemption']
            if isRedemption:
                # If item is duplicate of something      
                if itemIDs[num] in duplicates:
                    # If item ID is greater than 10,000
                    if int(itemIDs[num]) >=10000:
                        parentId = duplicateAndParent[int(itemIDs[num])]
                        parentId = int(parentId)
                        # If Parent of this item is == itemID - 10,000
                        if ( parentId == ( int(itemIDs[num]) - 10000)):
                            idealId = parentId
                            # Check if File exists with the idealId
                            idealFile = self.fileExistswithID(idealId,textureFilePathList).replace("\\","/")
                            # If idealFile is not null
                            if idealFile !="": 
                                oldTexture = jsonData['items'][str(itemIDs[num])]['colortex']  
                                jsonData['items'][str(itemIDs[num])]['colortex'] = idealFile.split("/")[-1]
                                newTexture = jsonData['items'][str(itemIDs[num])]['colortex']
                                if oldTexture != newTexture :
                                    idschanged += "Item : " + str(itemIDs[num]) + " Old Texture :" + oldTexture + " New Texture : " + newTexture + "\r\n"
                            else:
                                idFilesNotPresent.append(idealId)
                                
                else:
                    # Do further checking only if current ID in Tex does not match with the id of item
                    oldTexture = jsonData['items'][str(itemIDs[num])]['colortex'] 
                    currentTexID = -1
                    try:
                         currentTexID = int((re.findall(r'[0-9]+', oldTexture))[0])
                    except:
                        pass
                    if int(itemIDs[num]) != int(currentTexID) :
                        # If it is not a duplicate of something.
                        idealFile = self.fileExistswithID(itemIDs[num],textureFilePathList).replace("\\","/")
                        # If idealFile is not null
                        if idealFile !="": 
                                             
                            jsonData['items'][str(itemIDs[num])]['colortex'] = idealFile.split("/")[-1]
                            newTexture = jsonData['items'][str(itemIDs[num])]['colortex']
                            if oldTexture != newTexture :
                                idschanged += "Item : " + str(itemIDs[num]) + " Old Texture :" + oldTexture + " New Texture : " + newTexture + "\r\n"   
                        else:
                            idFilesNotPresent.append(itemIDs[num])
                    else:
                        if (oldTexture not in texFileList):
                            filesNotFound.append(oldTexture)
            else:
                # Do further checking only if current ID in Tex does not match with the id of item
                oldTexture = jsonData['items'][str(itemIDs[num])]['colortex']
                currentTexID = -1
                try:
                     currentTexID = int((re.findall(r'[0-9]+', oldTexture))[0])
                except:
                    pass
                if int(itemIDs[num]) != int(currentTexID) :
                    # If it is not a redemption item
                    idealFile = self.fileExistswithID(itemIDs[num],textureFilePathList).replace("\\","/")
                    # If idealFile is not null
                    if idealFile !="":           
                        jsonData['items'][str(itemIDs[num])]['colortex'] = idealFile.split("/")[-1]
                        newTexture = jsonData['items'][str(itemIDs[num])]['colortex']
                        if oldTexture != newTexture :
                            idschanged += "Item : " + str(itemIDs[num]) + " Old Texture :" + oldTexture + " New Texture : " + newTexture + "\r\n"   
                    else:
                        idFilesNotPresent.append(itemIDs[num]) 
                else:
                    if (oldTexture not in texFileList):
                        filesNotFound.append(oldTexture)
        
        print "Textures Changed : "
        print idschanged
        print "ID for which files are not present:  "                              
        for i in xrange(len(idFilesNotPresent)):
            print idFilesNotPresent[i]  
        print "Textures Files Missing : "         
        for i in xrange(len(filesNotFound)):
            print filesNotFound[i]              
        

        if len(idschanged)>=1:
            self.haveUnsavedData()                        
                                
                    

                
    def jsonTextureVerificationOld(self):
        #jsonData = json.loads(fileHandle)
        global jsonData
        itemIDs = []
        for key, value in jsonData['items'].iteritems():
            itemIDs.append(int(key))
        itemIDs.sort()    
        filtered = []
        idschanged = ""
        incorrectNamingConvention = ""
        haveUnsavedData = False
        for num in xrange(len(itemIDs)):
            ''' 
            If item is Redemption Item then :
                if its item-id number is greater than 10,000 then :
                    if there is an item in Duplicate list which equal to  = 10,000 - item's id then :
                        assing the texture 
            '''
            isRedemption = jsonData['items'][str(itemIDs[num])]['redemption']
            masterTexture = jsonData['items'][str(itemIDs[num])]['colortex']
            if isRedemption:
                hasDuplicates = []
                try:
                    hasDuplicates = jsonData['duplicates'][str(itemIDs[num])]
                except:
                    pass
                if len(hasDuplicates) >= 1 :
                    if itemIDs[num] > 10000 :
                        for num2 in xrange(len(hasDuplicates)):
                            if hasDuplicates[num2] == (itemIDs[num] - 10000):
                                #print hasDuplicates[num2]
                                lowestTexture = jsonData['items'][str(hasDuplicates[num2])]['colortex']
                                itemTexture = jsonData['items'][str(itemIDs[num])]['colortex']
                                lowestTextureId = re.findall(r'[0-9]+', masterTexture)[0]
                                currentTextureId = re.findall(r'[0-9]+', itemTexture)[0]
                                if currentTextureId != lowestTextureId :
                                    haveUnsavedData= True
                                    ''' replace currentTextureID with the masterTextureID '''
                                    jsonData['items'][str(itemIDs[num])]['colortex'] = itemTexture.replace(currentTextureId, lowestTextureId)
                                    idschanged += "Item : " + str(itemIDs[num]) + " Old Texture :" + itemTexture + " New Texture : " + itemTexture.replace(currentTextureId, idealTextureId) + "\r\n"
                                
                                
                else:
                    itemTexture = jsonData['items'][str(itemIDs[num])]['colortex']
                    idealTextureId = str(itemIDs[num])
                    try:
                        currentTextureId = re.findall(r'[0-9]+', itemTexture)[0]
                        if currentTextureId != idealTextureId :
                            haveUnsavedData = True
                            ''' replace currentTextureID with the masterTextureID '''
                            jsonData['items'][str(itemIDs[num])]['colortex'] = itemTexture.replace(currentTextureId, idealTextureId)
                            idschanged += "Item : " + str(itemIDs[num]) + " Old Texture :" + itemTexture + " New Texture : " + itemTexture.replace(currentTextureId, idealTextureId) + "\r\n"              
                    except:
                        currentTextureId = None
                        #jsonData['items'][str(itemIDs[num])]['colortex'] = itemTexture.replace(currentTextureId, idealTextureId)
                        incorrectNamingConvention += ("Item id : " + str(itemIDs[num]) + "  Texture : " + itemTexture + "\r\n")              
           
            else:
                itemTexture = jsonData['items'][str(itemIDs[num])]['colortex']
                idealTextureId = str(itemIDs[num])
                try:
                    currentTextureId = re.findall(r'[0-9]+', itemTexture)[0]
                    if currentTextureId != idealTextureId :
                        ''' replace currentTextureID with the masterTextureID '''
                        jsonData['items'][str(itemIDs[num])]['colortex'] = itemTexture.replace(currentTextureId, idealTextureId)
                        idschanged += "Item : " + str(itemIDs[num]) + " Old Texture :" + itemTexture + " New Texture : " + itemTexture.replace(currentTextureId, idealTextureId) + "\r\n" 
                except:
                    incorrectNamingConvention += ("Item id : " + str(itemIDs[num]) + "  Texture : " + itemTexture + "\r\n")    
        print "Incorrect Naming Conventions : "
        print incorrectNamingConvention
        print "Textures Changed : "                                 
        print idschanged
        if haveUnsavedData:
            self.haveUnsavedData()

    def readDuplicatesFromCvs(self,fileName="",saveJsonPath=""):
        global jsonData
        if fileName!="":
            fileHandle = open(fileName,"r")
            content = fileHandle.read()
            fileHandle.close()
            lines = content.split("\r\n")
            duplicate= ""
            id = ""
            type=""
            vertices = 0
            num = 0
            nextNum = 0
            for numtemp in xrange(len(lines)):
                id=""
                name=""
                type=""
                vertices=0
                try:
                    id,name,type,vertices = lines[num].split(",")
                except:
                    try:
                        id,name,type = lines[num].split(",")
                        vertices=0    
                    except:
                        pass

                if not (nextNum == len(lines)-2):
                    duplicate = duplicate.replace(":[,",":[") + "\"" +str(id)+"\"" +":["
                for num1 in range(num+1,len(lines)-1):
                    num=num1
                    nextNum = num
                    id1=""
                    name1=""
                    type1=""
                    vertices1=0   
                    try:
                        id1,name1,type1,vertices1 = lines[num1].split(",")
                    except:
                        try:
                            id1,name1,type1 = lines[num1].split(",")    
                        except:
                            pass
                    if type==type1 and vertices==vertices1 and (vertices1!=0 and vertices!=0):
                        duplicate = duplicate + ","+ "\"" + str(id1) + "\""
                    else:
                        duplicate = duplicate + "],"
                        break
                #num = num + 1
                #print duplicate
            test = duplicate.replace("],","],-")
            #for i in test.split("-"):
            #    print i
                        
            #print duplicate
            self.mergeDuplicateData(duplicate.rstrip(",")) 
            '''          
            csvJsonData = json.loads("{"+duplicate.rstrip(",")+"}")
            for secondKey in csvJsonData:
                name = csvJsonData[secondKey]
                #print name
            csvItemIDs = []
            jsonItemIDs = []
            sorted(csvJsonData.iterkeys(), key=lambda x:int(x))
            for key, value in csvJsonData.iteritems():
                csvItemIDs.append(int(key))
            for key, value in jsonData['duplicate'].iteritems():
                jsonItemIDs.append(int(key))

            csvItemIDs.sort()
            jsonItemIDs.sort()
  
            for i in xrange(len(csvItemIDs)):
                if (csvItemIDs[i] in jsonItemIDs) and (csvJsonData[str(csvItemIDs[i])] !=[] ):
                    #print csvItemIDs[i]
                    #print csvJsonData[str(csvItemIDs[i])]
                    for num in xrange(len(csvJsonData[str(csvItemIDs[i])])):
                                      if csvJsonData[str(csvItemIDs[i])][num] not in jsonData['duplicate'][str(csvItemIDs[i])]:
                                          #print " New :"
                                          print str("Json : ") + str(jsonData['duplicate'][str(csvItemIDs[i])])
                                          print str("New Element : " ) + str(csvJsonData[str(csvItemIDs[i])][num])
                                          allItems = []
                                          for num2 in jsonData['duplicate'][str(csvItemIDs[i])]:
                                              #print num2
                                              allItems.append(num2)  
                                          allItems.append(csvJsonData[str(csvItemIDs[i])][num])                                                
                                          jsonData['duplicate'][str(csvItemIDs[i])] =  allItems
                                          print jsonData['duplicate'][str(csvItemIDs[i])]
            '''
                                          
                                          
            if saveJsonPath!="":
                self.saveAndUpdateJsonFile(saveJsonPath)
                
            
    def changeCsvtoJson(self,fileName=""):
        import re
        if fileName!="":
            content = open(fileName).read()
            content = "],\n" + content
            
            # 1 . Adding ], at the end of each line and removing multiple commas.
            #re.findall(r',,+',content)
            content = re.sub(r'(\s+)',"],\\1",content)
            content = re.sub(r'(,,+)',"",content)
            
            # 2. Removing extra newlines
            #re.findall(r'\[\s',content)
            content = re.sub(r'(\[\s+)', "[",content)
            # 3. Replacing [---,---,---] with [---:---,---]
            re.findall(r'\],\s+(\d+),',content)
            content = re.sub(r'\],\s+(\d+),', "],\\1:[",content)
            content = re.sub(r'(\d+)',"\"\\1\"",content) 
            content = re.sub(r'\s+',"",content)
            content = content.rstrip("[").rstrip(",").lstrip("],")
            content = "{" + content + "}"           
            
            fileHandle = open(fileName.split(".")[0] + ".json","w")
            fileHandle.write(content)
            fileHandle.close()
            return content
            
    def mergeDuplicateData(self,newDupJsonData,saveJsonPath=""):
        global jsonData
        print jsonData['duplicate']
        if newDupJsonData !="":            
            newDupJsonData = json.loads("{"+newDupJsonData.lstrip("{").rstrip("}")+"}")
            for secondKey in newDupJsonData:
                name = newDupJsonData[secondKey]
                #print name
            newItemIDs = []
            jsonItemIDs = []
            sorted(newDupJsonData.iterkeys(), key=lambda x:int(x))
            for key, value in newDupJsonData.iteritems():
                newItemIDs.append(int(key))
            for key, value in jsonData['duplicate'].iteritems():
                jsonItemIDs.append(int(key))

            newItemIDs.sort()
            jsonItemIDs.sort()
            for i in xrange(len(newItemIDs)):
                if (newItemIDs[i] in jsonItemIDs) and (newDupJsonData[str(newItemIDs[i])] !=[] ):
                    #print newItemIDs[i]
                    #print newDupJsonData[str(newItemIDs[i])]
                    for num in xrange(len(newDupJsonData[str(newItemIDs[i])])):
                                      if newDupJsonData[str(newItemIDs[i])][num] not in jsonData['duplicate'][str(newItemIDs[i])]:
                                          #print " New :"
                                          print str("Json : ") + str(jsonData['duplicate'][str(newItemIDs[i])])
                                          print str("New Element : " ) + str(newDupJsonData[str(newItemIDs[i])][num])
                                          allItems = []
                                          for num2 in jsonData['duplicate'][str(newItemIDs[i])]:
                                              #print num2
                                              allItems.append(num2)  
                                          allItems.append(newDupJsonData[str(newItemIDs[i])][num])                                                
                                          jsonData['duplicate'][str(newItemIDs[i])] =  allItems
                                          print jsonData['duplicate'][str(newItemIDs[i])]
            if saveJsonPath!="":
                self.saveAndUpdateJsonFile(saveJsonPath)
            
    def mergeDuplicateCVS(self,filePath):
        global jsonData
        if filePath !="":
            if os.path.exists(filePath):
                content = open(filePath).read()
                lines = content.split("\r\n")
                jsonItemIDs = []
                allDuplicates = []
                notFound = []
                errorId = []
                newID = []
                newDuplicates = []
                duplicateAlreadyExist = []
                for key, value in jsonData['duplicate'].iteritems():
                    jsonItemIDs.append(int(key))
                for num in xrange(len(jsonItemIDs)):
                    duplicates= jsonData['duplicate'][str(jsonItemIDs[num])]     
                    for num1 in xrange(len(duplicates)):
                        if duplicates[num1] not in allDuplicates:
                            allDuplicates.append(duplicates[num1])
                    
                
                for num in xrange(len(lines)):
                    duplicate = ""
                    parent = ""
                    try:
                        parent,duplicate = lines[num].split(",")  
                    except:
                        pass
                    if duplicate !="" and parent !="":
                        #print parent 
                        exist =False
                        try:
                            jsonData['duplicate'][str(parent)]  
                            exist=True
                        except:
                            pass    
                        if exist:    
                            if (parent in jsonItemIDs) and (duplicate not in jsonData['duplicate'][str(parent)] ):
                                print parent + " : " + duplicate
                                jsonData['duplicate'][str(parent)] = jsonData['duplicate'][str(parent)] + duplicate
                                newDuplicates.append(duplicate)
                            else:
                                duplicateAlreadyExist.append(duplicate)
                            
                        else:
                            if parent not in allDuplicates:
                                jsonData['duplicate'][str(parent)]= duplicate
                                newID.append(parent)
                            else:
                                errorId.append(parent)

        
        print "New ID"
        print newID
        print "New Duplicates"
        print newDuplicates
        print "Duplicates elready exist"
        print duplicateAlreadyExist
        print "Error ID"
        print errorId
            
    def generateFileList(self):
        ''' This function generates the list of all the files in the mesh directory '''
        global meshFilePathList
        global meshDirectoryPath
        directory = meshDirectoryPath
        meshFilePathList = []
        fileList = []
        if directory!="" and os.path.exists(directory):
            for basedir, pathnames, files in os.walk(directory,topdown=True):
                #print "\n"+ basedir
                #print pathnames
                #print files
                if (not "archive" in basedir.lower()) and (not "incremental" in basedir.lower()) and ( not "swatches" in basedir.lower()) :
                    for i in xrange(len(files)):
                        fullPath = os.path.join(basedir,files[i])
                        if fullPath not in fileList:
                            if (".ma" in fullPath.lower() or ".mb" in fullPath.lower()) and (not "_rig" in fullPath.lower()) and (not "swatches" in fullPath.lower()) :
                                #Ignore file if it doesn't have any number in it
                                try:
                                    #re.findall(r'[0-9]+', files[i])[0]
                                    meshFilePathList.append(fullPath)
                                    fileList.append(files[i])
                                except:
                                    pass
        return fileList,meshFilePathList
                        
                        
    def generateTextureList(self):
        ''' This function generates the list of all the files in the texture directory '''
        global textureFilePathList
        global textureDirectoryPath
        global texFileList
        texFileList = []
        textureFilePathList = []
        
        if textureDirectoryPath!="" and os.path.exists(textureDirectoryPath):
            for basedir, pathnames, files in os.walk(textureDirectoryPath,topdown=True):
                if (not "source" in basedir.lower() ) and (not "temp" in basedir.lower()) and ( not "swatches" in basedir.lower()) and ( not "archive" in basedir.lower()) :
                    for i in xrange(len(files)):
                        fullPath = os.path.join(basedir,files[i])
                        if fullPath not in texFileList:
                            if (".png" in fullPath or ".jpg" in fullPath) and (".swatch" not in fullPath) :
                                #Ignore file if it doesn't have any number in it
                                try:
                                    re.findall(r'[0-9]+', files[i])[0]
                                    textureFilePathList.append(fullPath)
                                    texFileList.append(files[i])
                                except:
                                    pass
        return textureFilePathList,texFileList                  

    def generateDuplicateParentPair(self):                            
        global jsonData
        duplicates = []
        duplicateAndParent = dict()
        itemIDs = []
        for key, value in jsonData['items'].iteritems():
            itemIDs.append(int(key))
        itemIDs.sort()
        for num in xrange(len(itemIDs)):
            try:
                sourceFile = jsonData['items'][str(itemIDs[num])]['sourceMesh']
                sourceFileNumber = re.findall(r'[0-9]+', sourceFile)[0] 
            except:
                pass
            duplicateList = []
            try:
                duplicateList = jsonData['duplicate'][str(itemIDs[num])]
                if not isinstance(duplicateList,list):
                    duplicateList = [int(duplicateList)]
            except:
                pass
            if len(duplicateList)>0:
                for numD in xrange(len(duplicateList)):
                    if not duplicateList[numD] in duplicates:                                                                                   
                        duplicates.append(int(duplicateList[numD]))
                        try:
                            duplicateAndParent[int(duplicateList[numD])]
                        except:
                            duplicateAndParent.update({int(duplicateList[numD]):int(itemIDs[num])})
        return duplicates,duplicateAndParent            
            

    def batchgenerateIcon(self,view8=True,viewFront=True):
        global jsonData
        duplicates = []
        duplicateAndParent = dict()
        itemIDs = []
        for key, value in jsonData['items'].iteritems():
            itemIDs.append(int(key))
        itemIDs.sort()
        for num in xrange(len(itemIDs)):
            try:
                self.generateIcon(selectedId=itemIDs[num],view8=True,viewFront=True)
            except:
                print sys.exc_info()       

            
    def generateIcon(self,selectedId=None,view8=None,viewFront=None,forceOpenSameScene=True):
        if platform=="standalone":
            print "Can not generate Icon in Standalone version."
            return "Can not generate Icon in Standalone version."
        global jsonData    
        global meshFilePathList   
        global textureFilePathList
        openedSceneFile =  cmds.file(q=True, sn=True)
        if len(meshFilePathList) <=1:      
            self.generateFileList()
        if len(textureFilePathList) <=1:          
            self.generateTextureList()

        # 1. Open source mesh file.
        list = self.tableWidget_id_iconGen.selectedIndexes()
        sourceMeshFileName = ""
        sourceTexture = ""
        # ---- 1 a : find source fileName and source texture.
        #            check if a scene is already open
        #            if not : 
        #                   then open the scene of selected item in the list
        if selectedId == None:
            try:
                selectedId = re.findall(r'[0-9]+', openedSceneFile)[0]
                print selectedId 
            except:
                if len(list) > 0:
                    selectedId = self.tableWidget_id_iconGen.item(list[0].row(), 0).text()
                    print selectedId
                else:
                    print "Please select an item in the list to render icon"
                    return "Please select an item in the list to render icon"
        try:
            sourceMeshFileName = jsonData['items'][str(selectedId)]['sourceMesh']    
            sourceTexture = jsonData['items'][str(selectedId)]['colortex']
        except:
            print  "Item Id does not exist in Database : " + str(selectedId)
            return "Item Id does not exist in Database : " + str(selectedId)
            
        if sourceMeshFileName == "":
            print "sourceMesh field in database is empty for Item Id : " + str(selectedId)
            return "sourceMesh field in database is empty for Item Id : " + str(selectedId)
            
        # ---- 1 b : find source filePath from source fileName 
        sourceMeshFilePath = "empty"
        for i in xrange(len(meshFilePathList)):
            if sourceMeshFileName in meshFilePathList[i]:
                sourceMeshFilePath= meshFilePathList[i].replace("\\","/")
        if sourceMeshFilePath == "empty":
            print "sourceMesh file not found : " + str(sourceMeshFileName)
            return "sourceMesh file not found : " + str(sourceMeshFileName)
        
        try:
            # If scene file is already open then don't reopen it and set forceOpenSameScene to false.
            if openedSceneFile != sourceMeshFilePath:
                cmds.file(sourceMeshFilePath,open=True,force=True,ignoreVersion=True,prompt=False)
            else:
                forceOpenSameScene= False
        except:
            print "Error opening file : " + sourceMeshFilePath
            return "Error opening file : " + sourceMeshFilePath
        
        # 2. Apply Texture.
        if sourceTexture == "":
            print "Color Texture field in database is empty for Item Id : " + str(selectedId)
            return "Color Texture field in database is empty for Item Id : " + str(selectedId)
        meshName = ""
        try:
            meshName = sourceMeshFileName.split(".")[0]
            cmds.select(meshName)
        except:
            print "Mesh not found : " + sourceMeshFileName.split(".")[0]
            return "Mesh not found : " + sourceMeshFileName.split(".")[0]
    
        # 2. a : Reading Texture from database file to be applied on mesh.
        shadersConnected,materialsConnected,texturesConnected,imageFile = iconRender.getMaterialsConnected(meshName)

        
        sourceTexturePath = ""
        for i in xrange(len(textureFilePathList)):
            if sourceTexture in textureFilePathList[i]:
                sourceTexturePath = textureFilePathList[i]
           
        # 2. b : Applying ideal Texture file on mesh
        if len(imageFile) >= 1 :
            if sourceTexturePath != imageFile[0]:          
                mSel = OpenMaya.MSelectionList()
                mObj = OpenMaya.MObject()
                mSel.add(texturesConnected[0])
                mSel.getDependNode(0,mObj)
                mFnDependNode = OpenMaya.MFnDependencyNode(mObj)
                mPlug_fileTextureName = mFnDependNode.findPlug("fileTextureName")
                mPlug_fileTextureName.setString(sourceTexturePath)
                print "Texture Applied"
        
        
        # 3. Generating Icon
        
        textureCompression = 0
        if self.radioButton_compression256.isChecked():
            textureCompression = 1
        elif self.radioButton_compression512.isChecked():
            textureCompression = 2

        
        bringBaseMesh = False
        if self.checkBox_bringBaseMesh.isChecked():
            bringBaseMesh = True
            
        compositeTexture = False
        if self.checkBox_compositeTexture.isChecked():
            compositeTexture = True        
        
        applyToonShader = False
        if self.checkBox_applyToonShader.isChecked():
            compositeTexture = True        
                
        iconRender.setViewportRenderSettings()
        print " _____________________________"
        print iconFolderPath+ "/icon_cards/"+str(selectedId) +"_card.png"
        print " _____________________________"
        
        if viewFront ==None or view8 == None:
            if self.checkBox_frontView.isChecked()==True and self.checkBox_8view.isChecked()==True:
                AlienbrainMaya.checkOutFile(iconFolderPath+ "/icon_cards/"+str(selectedId) +"_card.png", comment='Checked-out by Catalog Tool', showDialog=False, force=False, multi=False, indent=0)
                AlienbrainMaya.checkOutFile(iconFolderPath+ "/icon_8view/"+str(selectedId) +"_comp.png", comment='Checked-out by Catalog Tool', showDialog=False, force=False, multi=False, indent=0)
                savedFile = iconRender.doRender(empty=False,cardType=3,renderType=2,forceOpenSameScene=forceOpenSameScene,bringBaseMesh=None,compositeTexture=None,applyToonShader=None,resizeTexture=0,fileName=str(selectedId),folder = iconFolderPath)
                AlienbrainMaya.checkInFile(iconFolderPath+ "/icon_cards/"+str(selectedId) +"_card.png", comment='Checked-out by Catalog Tool', showDialog=False, indent=0)  
                AlienbrainMaya.checkInFile(iconFolderPath+ "/icon_8view/"+str(selectedId) +"_comp.png", comment='Checked-out by Catalog Tool', showDialog=False, indent=0)
                print savedFile
        else:                    
            if viewFront==None:
                if self.checkBox_frontView.isChecked()==True:
                    AlienbrainMaya.checkOutFile(iconFolderPath+ "/icon_cards/"+str(selectedId) +"_card.png", comment='Checked-out by Catalog Tool', showDialog=False, force=False, multi=False, indent=0)
                    savedFile = iconRender.doRender(empty=False,cardType=1,renderType=2,forceOpenSameScene=forceOpenSameScene,bringBaseMesh=None,compositeTexture=None,applyToonShader=None,resizeTexture=0,fileName=str(selectedId),folder = iconFolderPath+ "/icon_cards")
                    AlienbrainMaya.checkInFile(iconFolderPath+ "/icon_cards/"+str(selectedId) +"_card.png", comment='Checked-out by Catalog Tool', showDialog=False, indent=0)
                    print savedFile
            else:
                if viewFront==True:
                    AlienbrainMaya.checkOutFile(iconFolderPath+ "/icon_cards/"+str(selectedId) +"_card.png", comment='Checked-out by Catalog Tool', showDialog=False, force=False, multi=False, indent=0)
                    savedFile = iconRender.doRender(empty=False,cardType=1,renderType=2,forceOpenSameScene=forceOpenSameScene,bringBaseMesh=None,compositeTexture=None,applyToonShader=None,resizeTexture=0,fileName=str(selectedId),folder = iconFolderPath+ "/icon_cards")
                    AlienbrainMaya.checkInFile(iconFolderPath+ "/icon_cards/"+str(selectedId) +"_card.png", comment='Checked-out by Catalog Tool', showDialog=False, indent=0)
                    print savedFile
                    
            if view8 == None:                
                if self.checkBox_8view.isChecked()==True:
                    AlienbrainMaya.checkOutFile(iconFolderPath+ "/icon_8view/"+str(selectedId) +"_comp.png", comment='Checked-out by Catalog Tool', showDialog=False, force=False, multi=False, indent=0)
                    savedFile = iconRender.doRender(empty=False,cardType=2,renderType=2,forceOpenSameScene=forceOpenSameScene,bringBaseMesh=None,compositeTexture=None,applyToonShader=None,resizeTexture=0,fileName=str(selectedId),folder = iconFolderPath+ "/icon_8view")
                    AlienbrainMaya.checkInFile(iconFolderPath+ "/icon_8view/"+str(selectedId) +"_comp.png", comment='Checked-out by Catalog Tool', showDialog=False, indent=0)
                    print savedFile
            else:
                if view8==True:
                    AlienbrainMaya.checkOutFile(iconFolderPath+ "/icon_8view/"+str(selectedId) +"_comp.png", comment='Checked-out by Catalog Tool', showDialog=False, force=False, multi=False, indent=0)
                    savedFile = iconRender.doRender(empty=False,cardType=2,renderType=2,forceOpenSameScene=forceOpenSameScene,bringBaseMesh=None,compositeTexture=None,applyToonShader=None,resizeTexture=0,fileName=str(selectedId),folder = iconFolderPath+ "/icon_8view")
                    AlienbrainMaya.checkInFile(iconFolderPath+ "/icon_8view/"+str(selectedId) +"_comp.png", comment='Checked-out by Catalog Tool', showDialog=False, indent=0)
                    print savedFile
        try:
            self.loadImageFile(fileName=str(selectedId) +"_card.png")
            #self.label_smallPreview.setPixmap(self.imagepixmap2)
            #self.label_fullPreview.setPixmap(self.imagepixmap)       
        except:
            print "Could not load updated icon file."
        
        #duplicates,duplicateAndParent = generateDuplicateParentPair()
        #def doRender(empty=False,cardType=0,renderType=0,forceOpenSameScene=True,bringBaseMesh=None,compositeTexture=None,applyToonShader=None,resizeTexture=0)
                


    def fixDatabase(self):
        if self.checkBox_fix_redemption.isChecked():
            self.jsonRedemptionVerification() 
        if self.checkBox_fix_source.isChecked():
            self.jsonSourceMeshVerification()
        if self.checkBox_fix_texture.isChecked():
            self.jsonTextureVerification()


    def jsonRedemptionVerification(self):
        global jsonData
        itemIDs = []
        for key, value in jsonData['items'].iteritems():
            itemIDs.append(int(key))
        itemIDs.sort()
        redemptionAdded = "" 
        for num in xrange(len(itemIDs)):
            name = jsonData['items'][str(itemIDs[num])]['name']
            #if ("R -"in name) or (not re.findall(r' R\W',name) == []):
            if (re.findall(r'^R -',name ) !=[]) or (re.findall(r' R$',name) !=[]) or ("REDEMPTION" in name.upper()):
                jsonData['items'][str(itemIDs[num])]['redemption'] = True
                redemptionAdded += str(itemIDs[num]) + " : " + name + "\r\n"
        print redemptionAdded
                
   
    def jsonSourceMeshVerification(self):
        '''
        This function verifies the sourceMesh file name of each item in json file.
        If number in sourceMesh file does not match with the number of item 
        then it changes the sourceMesh to correct sourceMesh File
        
        To check correct source File :
            1. Find if any file in repository exists with the item number 
        
        '''
        
        ''' Creating File List in Directory -------------------------------'''
        global meshDirectoryPath
        directory = meshDirectoryPath
        meshFilePathList = []
        fileList = []
        if directory!="" and os.path.exists(directory):
            for basedir, pathnames, files in os.walk(directory,topdown=True):
                #print "\n"+ basedir
                #print pathnames
                #print files
                for i in xrange(len(files)):
                    fullPath = os.path.join(basedir,files[i])
                    if fullPath not in fileList:
                        if (".ma" in fullPath or ".mb" in fullPath) and (not "_rig" in fullPath) :
                            #Ignore file if it doesn't have any number in it
                            try:
                                re.findall(r'[0-9]+', files[i])[0]
                                meshFilePathList.append(fullPath)
                                fileList.append(files[i])
                            except:
                                pass
                   
        '''   Preparing Data 
                - generating a list of all items.
                - generating a list of all duplicate items.
                - generating a list of [parent:child]
        
        '''
                            
        global jsonData
        duplicates = []
        duplicateAndParent = dict()
        itemIDs = []
        for key, value in jsonData['items'].iteritems():
            itemIDs.append(int(key))
        itemIDs.sort()
        for num in xrange(len(itemIDs)):
            try:
                sourceFile = jsonData['items'][str(itemIDs[num])]['sourceMesh']
                sourceFileNumber = re.findall(r'[0-9]+', sourceFile)[0] 
            except:
                pass
            duplicateList = []
            try:
                duplicateList = jsonData['duplicate'][str(itemIDs[num])]
                if not isinstance(duplicateList,list):
                    duplicateList = [int(duplicateList)]
            except:
                pass
            if len(duplicateList)>0:
                for numD in xrange(len(duplicateList)):
                    if not duplicateList[numD] in duplicates:                                                                                   
                        duplicates.append(int(duplicateList[numD]))
                        try:
                            duplicateAndParent[int(duplicateList[numD])]
                        except:
                            duplicateAndParent.update({int(duplicateList[numD]):int(itemIDs[num])})
                            
                            
        '''          

        '''                    

        itemIDs.sort()    
        filtered = []
        idschanged = ""
        fileNotFound = []
        incorrectNamingConvention = ""
        haveUnsavedData=False
        for num in xrange(len(itemIDs)):
                # Check if source path is found or not
                try:
                    # If Source Mesh Path found
                    itemSourceMesh = ""
                    try:
                        itemSourceMesh = jsonData['items'][str(itemIDs[num])]['sourceMesh']
                        idealSourceMeshId = str(itemIDs[num])
                        if (itemSourceMesh not in fileList) and (itemSourceMesh not in fileNotFound):
                            fileNotFound.append(itemSourceMesh)
                    except:
                        
                        pass
                    # If item is duplicate                    
                    if int(itemIDs[num]) in duplicates:
                        parentId = duplicateAndParent[int(itemIDs[num])]
                        # Read Parent Source Mesh
                        parentSourceMesh =""
                        parentSourceMeshId = None
                        try:
                            # If Parent Source Mesh Path found
                            parentSourceMesh = jsonData['items'][str(parentId)]['sourceMesh']
                            parentSourceMeshId = re.findall(r'[0-9]+', parentSourceMesh)[0]

                            # Check if Parent Id number and Parent Source Mesh number matches
                            if int(parentId)== int(parentSourceMeshId):
                                if not itemSourceMesh==parentSourceMesh:
                                    jsonData['items'][str(itemIDs[num])]['sourceMesh']= parentSourceMesh
                                    idschanged += "Item to Parent : " + str(itemIDs[num]).ljust(6)  + ", Old Mesh Source  : " + str(itemSourceMesh).ljust(60) + ", New Mesh Source : " + str(parentSourceMesh).ljust(90) + "\r\n" 
                            else:
                                for numFiles in xrange(len(fileList)):
                                    if  str(parentId) == str(re.findall(r'[0-9]+', fileList[numFiles])[0]):
                                        newSourceMeshFile = fileList[numFiles]
                                        jsonData['items'][str(itemIDs[num])]['sourceMesh']= newSourceMeshFile
                                        jsonData['items'][str(parentId)]['sourceMesh']= newSourceMeshFile
                                        idschanged += "Duplicate Item : " + str(itemIDs[num]).ljust(6) + ", Old Mesh Source  : " + str(itemSourceMesh).ljust(60)   + ", New Mesh Source : " + str(newSourceMeshFile).ljust(90) + "\r\n" 
                                        idschanged += "Parent    Item : " + str(parentId).ljust(6)     + ", Old Mesh Source  : " + str(parentSourceMesh).ljust(60) + ", New Mesh Source : " + str(newSourceMeshFile).ljust(90) + "\r\n" 
                                        break
                        except:
                            # If Parent Source Mesh Path not found
                            for numFiles in xrange(len(fileList)):
                                if  int(parentId) == int(re.findall(r'[0-9]+', fileList[numFiles])[0]):
                                    newSourceMeshFile = fileList[numFiles]
                                    jsonData['items'][str(itemIDs[num])]['sourceMesh']= newSourceMeshFile
                                    jsonData['items'][str(parentId)]['sourceMesh']= newSourceMeshFile
                                    idschanged += "Duplicate Item : " + str(itemIDs[num]).ljust(6) + ", Old Mesh Source  : " + str(itemSourceMesh).ljust(60)   + ", New Mesh Source : " + str(newSourceMeshFile).ljust(90) + "\r\n" 
                                    idschanged += "Parent    Item : " + str(parentId).ljust(6)     + ", Old Mesh Source  : " + str(parentSourceMesh).ljust(60) + ", New Mesh Source : " + str(newSourceMeshFile).ljust(90) + "\r\n" 
                                    break
                    # If item is not duplicate
                    else:
                        itemSourceMeshId = None
                        try:
                            itemSourceMeshId = re.findall(r'[0-9]+', itemSourceMesh)[0]
                        except:
                            pass
                        if not str(itemSourceMeshId) == str(itemIDs[num]):
                            print str(itemIDs[num])
                            for numFiles in xrange(len(fileList)):
                                if  str(itemIDs[num]) == str(re.findall(r'[0-9]+', fileList[numFiles])[0]):
                                    print str(itemIDs[num]) + " : " + fileList[numFiles]
                                    newSourceMeshFile = fileList[numFiles]
                                    jsonData['items'][str(itemIDs[num])]['sourceMesh']= newSourceMeshFile
                                    idschanged += "Duplicate Item : " + str(itemIDs[num]).ljust(6) + ", Old Mesh Source  : " + str(itemSourceMesh).ljust(60)   + ", New Mesh Source : " + str(newSourceMeshFile).ljust(90) + "\r\n" 
                                    break
                    

                except:
                    # If Source Mesh Path NOT found
                    #print itemIDs[num]
                    print sys.exc_info()
                    for numFiles in xrange(len(fileList)):
                        #print itemIDs[num]
                        #print fileList[numFiles]
                        if  int(itemIDs[num]) == int(re.findall(r'[0-9]+', fileList[numFiles])[0]):
                            newSourceMeshFile = fileList[numFiles]
                            jsonData['items'][str(itemIDs[num])]['sourceMesh'] = newSourceMeshFile
                            idschanged += "Duplicate Item : " + str(itemIDs[num]).ljust(6) + ", Old Mesh Source  : " + ("").ljust(90) + ", New Mesh Source : " + str(newSourceMeshFile).ljust(90) + "\r\n" 
                            break            

                        
        print "Incorrect Naming Conventions :"    
        print incorrectNamingConvention       
        print "IDs Changed : "                          
        print idschanged
        print "Correct Files not found :"
        for num in xrange(len(fileNotFound)):
            print fileNotFound[num]

        if haveUnsavedData:
            self.haveUnsavedData()     
   
           
    def generateDuplicates(self):
        '''
        Generate duplicate list of identical meshes '''
        newPath = "Z:/Art_Tools/maya/python/clubPenguin/databaseUpdater"
        if newPath not in sys.path:
            sys.path.append(newPath)
        from inMaya import duplicateFinder as duplicateFinder
        reload(duplicateFinder)
        
        rootDirectory = str(self.lineEdit_rootAssetDirectory.text())
        directoryOFgeneratedFiles = str (self.lineEdit_generatedDirectory.text())

        '''
        if not os.path.exists(rootDirectory):
            os.mkdir(rootDirectory)
        '''
        if not os.path.exists(directoryOFgeneratedFiles):
            os.mkdir(directoryOFgeneratedFiles)               
            
        if len(os.listdir(rootDirectory)) > 0:
            duplicateFinder.generateAll(rootDirectory, directoryOFgeneratedFiles, True)
            
        else:
            print "None file found in root directory"
        
        
        
def main(): 


    if platform == 'maya':
        print "Maya Version"
        #global cp_InventoryWin
        
        cp_InventoryWin = CP_inventory()
        if cmds.dockControl('cp_InventoryWin_dock', q=1, ex=1):
            cmds.deleteUI('cp_InventoryWin_dock')
        allowedAreas = ['right', 'left']
        
        renderToolLayout = cmds.paneLayout(configuration='single', width=345)
        
        docControl = cmds.dockControl('cp_InventoryWin_dock', allowedArea=allowedAreas, area='right', content=renderToolLayout, label='cp_Inventory')
        cmds.control('cp_Inventory', e=True, p=renderToolLayout)



        '''  To fix maya bug where Maya does not dock the windows properly '''
        '''
        currentParent = cmds.control('cp_Inventory', q=True, p=1)
        #while (currentParent.split("|")[len(currentParent.split("|")) - 1] in renderToolLayout):
        if cmds.dockControl('cp_InventoryWin_dock', q=1, ex=1):
            cmds.deleteUI('cp_InventoryWin_dock')
        allowedAreas = ['right', 'left']
        renderToolLayout = cmds.paneLayout(configuration='single', width=345)
        docControl = cmds.dockControl('cp_InventoryWin_dock', allowedArea=allowedAreas, area='right', content=renderToolLayout, label='cp_Inventory')
        cmds.control('cp_Inventory', e=True, p=renderToolLayout)
      '''
    elif platform == 'standalone':
        print "Standalone Version"
        app = QtGui.QApplication(sys.argv)
        win = CP_inventory()
        win.show()
        sys.exit(app.exec_())

            

        
    
if __name__ == "__main__":
    main()
    
