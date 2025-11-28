import sys, os, json
# Always import xml.etree.ElementTree if you are using PyQt4 and creating .exe using py2exe
import xml.etree.ElementTree
path = sys.path
try:
    import sys 
    import subprocess, stat, shutil
    import math
    import datetime
    from time import gmtime, strftime, ctime, strptime
except:
    print "Library not loaded"



new_path = "C:/Program Files/Autodesk/Maya2012/Python/lib/site-packages"
if not (new_path in path):
    sys.path.append(new_path)
try:
    import maya.cmds as cmds
    import maya.mel as mel
    #import maya.OpenMaya as OpenMaya
    #import pymel.core as pm 
except:
    print "Library not loaded"


new_path = "Z:/Art_Tools/python/Libs/2.6/PyQt64bit/Lib/site-packages"
if not (new_path in path):
    sys.path.append(new_path)
try:
    #from PyQt4.QtGui import *
    #from PyQt4.QtCore import *
    #from PyQt4 import uic
    from PyQt4 import QtGui, QtCore, uic
except:
    print sys.exc_info()
    print "\nPyQt Library not loaded"



frozen = getattr(sys, 'frozen', '')
directory = ""
if not frozen:
    directory = os.path.dirname(__file__).replace("\\", "/") 

elif frozen in ('dll', 'console_exe', 'windows_exe'):
    directory = os.path.dirname(sys.executable).replace("\\", "/") 

elif frozen in ('macosx_app',):
    directory = os.environ['RESOURCEPATH'].replace("\\", "/") 
    
ui_filename = directory + "/cpinventory.ui"

print ui_filename
form_class, base_class = uic.loadUiType(ui_filename)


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
  
  
global jsonData 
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
        QtCore.QObject.connect(self.pushButton_load, QtCore.SIGNAL("clicked()"), self.loadFile)
        self.tableWidget_id.resizeColumnsToContents()
        #QtCore.QObject.connect(self.tableWidget_id, QtCore.SIGNAL("itemClicked(QTableWidgetItem*)"), self.loadInfoFromSelectedId)
        QtCore.QObject.connect(self.tableWidget_id, QtCore.SIGNAL("itemSelectionChanged()"), self.loadInfoFromSelectedId)
        QtCore.QObject.connect(self.pushButton_addDuplicate, QtCore.SIGNAL("clicked()"), self.addDuplicate)
        QtCore.QObject.connect(self.pushButton_removeDuplicate, QtCore.SIGNAL("clicked()"), self.removeDuplicate)

        
        
        QtCore.QObject.connect(self.pushButton_addID, QtCore.SIGNAL("clicked()"), self.addID)
        QtCore.QObject.connect(self.pushButton_removeID, QtCore.SIGNAL("clicked()"), self.removeID)
        
        
        ''' check boxes '''
        #QtCore.QObject.connect(self.checkBox_member, QtCore.SIGNAL("stateChanged(int)"), self.modifyMember)
        #QtCore.QObject.connect(self.checkBox_rebemption, QtCore.SIGNAL("stateChanged(int)"), self.modifyRedemption)
        #QtCore.QObject.connect(self.checkBox_hackerBait, QtCore.SIGNAL("stateChanged(int)"), self.modifyHackerBait)
             
 
        QtCore.QObject.connect(self.checkBox_member, QtCore.SIGNAL("clicked()"), lambda:self.stateChange("checkBox_member", "State changed : Member"))
        QtCore.QObject.connect(self.checkBox_rebemption, QtCore.SIGNAL("clicked()"), lambda:self.stateChange("checkBox_rebemption", "State changed : Redemption"))
        QtCore.QObject.connect(self.checkBox_hackerBait, QtCore.SIGNAL("clicked()"), lambda:self.stateChange("checkBox_hackerBait", "State changed : Hacker Bait"))
        QtCore.QObject.connect(self.checkBox_head, QtCore.SIGNAL("clicked()"), lambda:self.stateChange("checkBox_head", "State changed : Head"))
        QtCore.QObject.connect(self.checkBox_face, QtCore.SIGNAL("clicked()"), lambda:self.stateChange("checkBox_face", "State changed : Face"))        
        QtCore.QObject.connect(self.checkBox_torso, QtCore.SIGNAL("clicked()"), lambda:self.stateChange("checkBox_torso", "State changed : Torso"))
        QtCore.QObject.connect(self.checkBox_hips, QtCore.SIGNAL("clicked()"), lambda:self.stateChange("checkBox_hips", "State changed : Hips"))        
        QtCore.QObject.connect(self.checkBox_hand, QtCore.SIGNAL("clicked()"), lambda:self.stateChange("checkBox_hand", "State changed : Hand"))        
        QtCore.QObject.connect(self.checkBox_feet, QtCore.SIGNAL("clicked()"), lambda:self.stateChange("checkBox_feet", "State changed : Feet"))
        QtCore.QObject.connect(self.checkBox_other, QtCore.SIGNAL("clicked()"), lambda:self.stateChange("checkBox_other", "State changed : Other"))                 
        
        ''' line Edits '''
        #QtCore.QObject.connect(self.lineEdit_head, QtCore.SIGNAL("textEdited(QString)"), lambda:self.lineEditChange("checkBox_head", "File Path changed : Head"))    
        QtCore.QObject.connect(self.lineEdit_head, QtCore.SIGNAL("textChanged (QString)"), lambda:self.lineEditChange("checkBox_head", "File Path changed : Head"))    
        QtCore.QObject.connect(self.lineEdit_face, QtCore.SIGNAL("textChanged (QString)"), lambda:self.lineEditChange("checkBox_face", "File Path changed : Face"))   
        QtCore.QObject.connect(self.lineEdit_torso, QtCore.SIGNAL("textChanged (QString)"), lambda:self.lineEditChange("checkBox_torso", "File Path changed : Torso"))   
        QtCore.QObject.connect(self.lineEdit_hips, QtCore.SIGNAL("textChanged (QString)"), lambda:self.lineEditChange("checkBox_hips", "File Path changed : Hips"))
        QtCore.QObject.connect(self.lineEdit_hand, QtCore.SIGNAL("textChanged (QString)"), lambda:self.lineEditChange("checkBox_hand", "File Path changed : Hand"))   
        QtCore.QObject.connect(self.lineEdit_feet, QtCore.SIGNAL("textChanged (QString)"), lambda:self.lineEditChange("checkBox_feet", "File Path changed : Feet"))   
        QtCore.QObject.connect(self.lineEdit_other, QtCore.SIGNAL("textChanged (QString)"), lambda:self.lineEditChange("checkBox_other", "File Path changed : Other"))                  
    
        ''' browse buttons '''
        QtCore.QObject.connect(self.pushButton_browse_head, QtCore.SIGNAL("clicked()"), lambda:self.browseItem("pushButton_browse_head", "Item updates : Head"))                 
        QtCore.QObject.connect(self.pushButton_browse_face, QtCore.SIGNAL("clicked()"), lambda:self.browseItem("pushButton_browse_face", "Item updates : Face"))                 
        QtCore.QObject.connect(self.pushButton_browse_torso, QtCore.SIGNAL("clicked()"), lambda:self.browseItem("pushButton_browse_torso", "Item updates : Torso"))                 
        QtCore.QObject.connect(self.pushButton_browse_hips, QtCore.SIGNAL("clicked()"), lambda:self.browseItem("pushButton_browse_hips", "Item updates : Hips"))                 
        QtCore.QObject.connect(self.pushButton_browse_hand, QtCore.SIGNAL("clicked()"), lambda:self.browseItem("pushButton_browse_hand", "Item updates : Hand"))                 
        QtCore.QObject.connect(self.pushButton_browse_feet, QtCore.SIGNAL("clicked()"), lambda:self.browseItem("pushButton_browse_feet", "Item updates : Feet"))                 
        QtCore.QObject.connect(self.pushButton_browse_other, QtCore.SIGNAL("clicked()"), lambda:self.browseItem("pushButton_browse_other", "Item updates : Item"))                 
        

        
        ''' Save and Update Json File '''
        QtCore.QObject.connect(self.pushButton_saveAndUpdate, QtCore.SIGNAL("clicked()"), self.saveAndUpdateJsonFile)



    def loadFile(self):
        '''
        loadFile() :
        This function open the browse dialog to select the .json file if none of the path is entered in the path field.
        After reading the provided .json file it populates the "items" in the list field of the UI.

        '''
        global jsonData
        if str(self.lineEdit_filepath.text()) == "":
            fd = QtGui.QFileDialog()
            defaultDirectory = 'Z:/pim/Maya/jsonData/'
            try:
                filename = fd.getOpenFileNames(None, "Select json file to open", defaultDirectory, "JSon (*.json )");
            except:
                filename = fd.getOpenFileNames(None, "Select json file to open", "/home", "JSon (*.json )");
            print str(filename[0])
            self.lineEdit_filepath.setText(filename[0])
        fileHandle = open(str(self.lineEdit_filepath.text())).read()
        jsonData = json.loads(fileHandle)
        
        if jsonData != "":
            self.pushButton_saveAndUpdate.setEnabled(True)
            self.pushButton_saveBrowse.setEnabled(True)
            self.pushButton_addID.setEnabled(True)
            self.pushButton_removeID.setEnabled(True)
            
        
        ''' Populate the "items" in the list field '''
        items = {}
        id = []
        names = []
        
        
        #for firstKey in jsonData:
        #    items = jsonData[firstKey]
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
        self.allDataIsSaved()    

    def loadInfoFromSelectedId(self):
        self.tableWidget_duplicates.resizeColumnsToContents()
        list = self.tableWidget_id.selectedIndexes()
        selectedId = self.tableWidget_id.item(list[0].row(), 0).text()

        
        duplicateID = ""
        duplicateNames = ""
        
        if jsonData != "":
            items = jsonData['items']
        
            if not items == "":
                ''' Enable UI '''
                self.pushButton_addDuplicate.setEnabled(True)
                self.pushButton_removeDuplicate.setEnabled(True)
                self.checkBox_rebemption.setEnabled(True)
                self.checkBox_member.setEnabled(True)
                self.checkBox_hackerBait.setEnabled(True)
                self.checkBox_head.setEnabled(True)
                self.checkBox_face.setEnabled(True)
                self.checkBox_torso.setEnabled(True)
                self.checkBox_hips.setEnabled(True)
                self.checkBox_hand.setEnabled(True)
                self.checkBox_feet.setEnabled(True)
                self.checkBox_other.setEnabled(True)
                
                             
            
                ''' Load Duplicates '''
                self.lineEdit_activeID.setText(selectedId)
                self.lineEdit_activeName.setText(jsonData['items'][str(selectedId)]['name'])
                duplicateID = jsonData[firstKey][str(selectedId)]['duplicates']
                ''' Load Member only, Redemption and Hacker Bait '''            
                
                memberOnly = bool(jsonData[firstKey][str(selectedId)]['member'])
                redemption = bool(jsonData[firstKey][str(selectedId)]['redemption'])
                hackerBait = bool(jsonData[firstKey][str(selectedId)]['hackerbait']) 
                
                self.checkBox_member.setChecked(memberOnly)
                self.checkBox_rebemption.setChecked(redemption)
                self.checkBox_hackerBait.setChecked(hackerBait)
                
                ''' Load '''
                ''' reset all check boxes and line edits '''
                self.lineEdit_head.setText("")
                self.checkBox_head.setChecked(False)
                self.lineEdit_face.setText("")
                self.checkBox_face.setChecked(False)
                self.lineEdit_torso.setText("")
                self.checkBox_torso.setChecked(False)
                self.lineEdit_hips.setText("")
                self.checkBox_hips.setChecked(False)
                self.lineEdit_hand.setText("")
                self.checkBox_hand.setChecked(False)
                self.lineEdit_feet.setText("")
                self.checkBox_feet.setChecked(False)
                self.lineEdit_other.setText("")
                self.checkBox_other.setChecked(False)
                         
                self.lineEdit_head.setEnabled(False)
                self.lineEdit_face.setEnabled(False)
                self.lineEdit_torso.setEnabled(False)
                self.lineEdit_hips.setEnabled(False)
                self.lineEdit_hand.setEnabled(False)
                self.lineEdit_feet.setEnabled(False)
                self.lineEdit_other.setEnabled(False)  
                
                self.pushButton_browse_head.setEnabled(False)
                self.pushButton_browse_face.setEnabled(False)
                self.pushButton_browse_torso.setEnabled(False)
                self.pushButton_browse_hips.setEnabled(False)
                self.pushButton_browse_hand.setEnabled(False)
                self.pushButton_browse_feet.setEnabled(False)
                self.pushButton_browse_other.setEnabled(False)                                    
                              
                slots = jsonData[firstKey][str(selectedId)]['slots'] 
                if not slots == "":
                    try:
                        self.lineEdit_head.setText(str(jsonData[firstKey][str(selectedId)]['slots']['head']))
                        self.checkBox_head.setChecked(True)
                        self.lineEdit_head.setEnabled(True)
                        self.pushButton_browse_head.setEnabled(True)
                        
                    except:
                        pass
                    try:
                        self.lineEdit_face.setText(str(jsonData[firstKey][str(selectedId)]['slots']['face']))
                        self.checkBox_face.setChecked(True)
                        self.lineEdit_face.setEnabled(True)
                        self.pushButton_browse_face.setEnabled(True)
                    except:
                        pass
                    try:
                        self.lineEdit_torso.setText(str(jsonData[firstKey][str(selectedId)]['slots']['torso']))
                        self.checkBox_torso.setChecked(True)
                        self.lineEdit_torso.setEnabled(True)
                        self.pushButton_browse_face.setEnabled(True)
                    except:
                        pass
                    try:
                        self.lineEdit_hips.setText(str(jsonData[firstKey][str(selectedId)]['slots']['hips']))
                        self.checkBox_hips.setChecked(True)
                        self.lineEdit_hips.setEnabled(True)
                        self.pushButton_browse_hips.setEnabled(True)                            
                    except:
                        pass
                    try:
                        self.lineEdit_hand.setText(str(jsonData[firstKey][str(selectedId)]['slots']['hand']))
                        self.checkBox_hand.setChecked(True)
                        self.lineEdit_hand.setEnabled(True)
                        self.pushButton_browse_hand.setEnabled(True)
                    except:
                        pass                
                    try:
                        self.lineEdit_feet.setText(str(jsonData[firstKey][str(selectedId)]['slots']['feet']))
                        self.checkBox_feet.setChecked(True)
                        self.lineEdit_feet.setEnabled(True)
                        self.pushButton_browse_feet.setEnabled(True)
                    except:
                        pass                                
                    try:
                        self.lineEdit_other.setText(str(jsonData[firstKey][str(selectedId)]['slots']['other']))
                        self.checkBox_other.setChecked(True)
                        self.lineEdit_other.setEnabled(True)
                        self.pushButton_browse_other.setEnabled(True)
                    except:
                        pass                
                    
                                    
            '''  --  Convert duplicateID array into int array '''
            for i in range(0, len(duplicateID)):
                duplicateID[i] = int(duplicateID[i])
            duplicateID.sort()
           
            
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
                    duplicateName = jsonData[firstKey][str(duplicateID[i])]['name']
                    self.tableWidget_duplicates.setItem(i, 1, QtGui.QTableWidgetItem(duplicateName))     
                    
            self.tableWidget_duplicates.resizeColumnsToContents()
   
    def addDuplicate(self):
        print "Add Duplicates"
        '''
        list = self.tableWidget_id.selectedIndexes()
        selectedId = self.tableWidget_id.item(list[0].row(), 0).text()
        '''
        selectedID = self.lineEdit_activeID.text()
        duplicateID = ""
        for firstKey in jsonData:
            items = jsonData[firstKey]
            duplicateID = jsonData[firstKey][str(selectedID)]['duplicates']
        
        newItem = str(self.lineEdit_addDuplicates.text())
        if str(newItem) == "":
            QtGui.QErrorMessage.showMessage(QtGui.QErrorMessage.qtHandler(), "Error: " + "First enter Duplicate Id in text field")
        elif int(newItem) not in duplicateID :
            try:
                duplicateName = jsonData[firstKey][str(newItem)]['name']
                
                self.tableWidget_duplicates.insertRow(self.tableWidget_duplicates.rowCount())
                self.tableWidget_duplicates.setItem(self.tableWidget_duplicates.rowCount() - 1, 0, QtGui.QTableWidgetItem(newItem))  
                self.tableWidget_duplicates.setItem(self.tableWidget_duplicates.rowCount() - 1, 1, QtGui.QTableWidgetItem(duplicateName))
                
                ''' Adding new ID in jsonData ''' 
                
                duplicateID.append(int(newItem))
                duplicateID.sort()

                jsonData[firstKey][str(selectedID)]['duplicates'] = duplicateID
                
                ''' Sorting and arranging the Duplicate Table again '''
                while self.tableWidget_duplicates.rowCount() > 0:
                    self.tableWidget_duplicates.removeRow(self.tableWidget_duplicates.rowCount() - 1)

                if len(duplicateID) > 0:
                    for i in range(0, len(duplicateID)):
                        self.tableWidget_duplicates.insertRow(i)
                        self.tableWidget_duplicates.setItem(i, 0, QtGui.QTableWidgetItem(str(duplicateID[i])))
                        ''' find name of the id and insert name is another column '''
                        duplicateName = jsonData[firstKey][str(duplicateID[i])]['name']
                        self.tableWidget_duplicates.setItem(i, 1, QtGui.QTableWidgetItem(duplicateName))     
                
                self.tableWidget_duplicates.resizeColumnsToContents()
                self.lineEdit_status.setText("Added : " + str(newItem) + " " + duplicateName)
            except:
                print "Id does not exist in Database"
        else:
            # error message 
            QtGui.QErrorMessage.showMessage(QtGui.QErrorMessage.qtHandler(), "Error: " + "Item already exists in duplicate list")
    
        self.tableWidget_duplicates.setCurrentItem (QtGui.QTableWidgetItem(newItem))
        self.haveUnsavedData()
        
    def removeDuplicate(self):
        itemID = self.lineEdit_activeID.text()
        duplicateID = ""
        
        for firstKey in jsonData:
            items = jsonData[firstKey]
            duplicateID = jsonData[firstKey][str(itemID)]['duplicates']
        
        if len(duplicateID) > 1:
            '''  --  Convert duplicateID array into int array '''
            for i in range(0, len(duplicateID)):
                duplicateID[i] = int(duplicateID[i])
            duplicateID.sort()
            
            list = self.tableWidget_duplicates.selectedIndexes()
            selectedId = self.tableWidget_duplicates.item(list[0].row(), 0).text()        
            print "selectedId removed"
            duplicateID.remove(int(selectedId))
            duplicateID.sort()
            jsonData[firstKey][str(itemID)]['duplicates'] = duplicateID 
            self.tableWidget_duplicates.removeRow(list[0].row())
            duplicateName = duplicateName = jsonData[firstKey][str(selectedId)]['name']
            self.lineEdit_status.setText("Removed : " + str(selectedId) + " " + duplicateName)
            self.haveUnsavedData()
        else:
            pass

    def addID(self):
        global jsonData
        self.emit(QtGui.QInputDialog.getText(self, "Enter New ID", "New ID", QtGui.QLineEdit.Normal, "16133"))
        (newId, okCancel) = QtGui.QInputDialog.getText(self, "Enter New ID", "New ID", QtGui.QLineEdit.Normal, "16133")
        newId = str(newId)
        print newId
        try:
            int(newId)
            for firstKey in jsonData:
                items = jsonData[firstKey]
                try:
                    entryValue = jsonData[firstKey][str(newId)]
                    QtGui.QErrorMessage.showMessage(QtGui.QErrorMessage.qtHandler(), "Error: " + "Item already exists in the list")
                except:
                    (newName, okCancel) = QtGui.QInputDialog.getText(self, "Enter New ID", "New Name", QtGui.QLineEdit.Normal, "Test-ID")
                    jsonData[firstKey][newId] = {}

                    if newName != "":
                        ''' new list is assigned as jsonData[firstKey][newId] ''' 
                        jsonData[firstKey][newId]['name'] = str(newName)
                        jsonData[firstKey][newId]['duplicates'] = []
                        jsonData[firstKey][newId]['member'] = False
                        jsonData[firstKey][newId]['hackerbait'] = False
                        jsonData[firstKey][newId]['redemption'] = False
                        jsonData[firstKey][newId]['slots'] = {}
 
                        
                        ''' Populate the "items" in the list field '''
                        while self.tableWidget_id.rowCount() > 0:
                            self.tableWidget_id.removeRow(self.tableWidget_id.rowCount() - 1)
                                        
                        items = {}
                        id = []
                        names = []
                        items = jsonData[firstKey]
                        items = sorted(items.iterkeys(), key=lambda x:int(x))
                        for secondKey in items:
                            name = jsonData[firstKey][secondKey]['name']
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
            for firstKey in jsonData:
                #jsonData.remove(jsonData[firstKey][str(selectedId)])
                if selectedId != "":
                    try:
                        selectedIdName = jsonData[firstKey][str(selectedId)]['name']
                    except:
                        pass
                del jsonData[firstKey][str(selectedId)]
                items = {}
                id = []
                names = []
                items = jsonData[firstKey]
                items = sorted(items.iterkeys(), key=lambda x:int(x))
                for secondKey in items:
                    name = jsonData[firstKey][secondKey]['name']
                    names.append(name) 
                    id.append(secondKey)
                for i in range(0, len(names)):  
                    self.tableWidget_id.insertRow(i)  
                    self.tableWidget_id.setItem(i , 0, QtGui.QTableWidgetItem(id[i]))             
                    self.tableWidget_id.setItem(i , 1, QtGui.QTableWidgetItem(names[i])) 
                # to resize the column width based on the text of column-name
                # if extra width is needed add extra " " spaces in the column-name eg. "Name "    
                self.tableWidget_id.resizeColumnsToContents()
                self.lineEdit_status.setText("Id Removed : " + str(selectedId) + " " + str(selectedIdName))
                self.haveUnsavedData()                
                
                
                     

    def stateChange(self, sender, msg):
        itemID = self.lineEdit_activeID.text()        
        for firstKey in jsonData:
            items = jsonData[firstKey]
        if sender == "checkBox_member":
            jsonData[firstKey][str(itemID)]['member'] = self.checkBox_member.isChecked()
        elif sender == "checkBox_rebemption":
            jsonData[firstKey][str(itemID)]['redemption'] = self.checkBox_rebemption.isChecked()
        elif sender == "checkBox_hackerBait":
            jsonData[firstKey][str(itemID)]['hackerbait'] = self.checkBox_hackerBait.isChecked()            
        elif sender == "checkBox_head":
            self.lineEdit_head.setEnabled(self.checkBox_head.isChecked())
            self.pushButton_browse_head.setEnabled(self.checkBox_head.isChecked())    
        elif sender == "checkBox_face":
            self.lineEdit_face.setEnabled(self.checkBox_face.isChecked())
            self.pushButton_browse_face.setEnabled(self.checkBox_face.isChecked())            
        elif sender == "checkBox_torso":
            self.lineEdit_torso.setEnabled(self.checkBox_torso.isChecked())
            self.pushButton_browse_torso.setEnabled(self.checkBox_torso.isChecked())
        elif sender == "checkBox_hips":
            self.lineEdit_hips.setEnabled(self.checkBox_hips.isChecked())
            self.pushButton_browse_hips.setEnabled(self.checkBox_hips.isChecked())
        elif sender == "checkBox_feet":
            self.lineEdit_feet.setEnabled(self.checkBox_feet.isChecked())
            self.pushButton_browse_feet.setEnabled(self.checkBox_feet.isChecked())                        
        elif sender == "checkBox_other":
            self.lineEdit_other.setEnabled(self.checkBox_other.isChecked()) 
            self.pushButton_browse_other.setEnabled(self.checkBox_other.isChecked())             
        self.lineEdit_status.setText(msg)    
        self.haveUnsavedData()
            
    def lineEditChange(self, sender, msg):
        itemID = self.lineEdit_activeID.text()        
        for firstKey in jsonData:
            items = jsonData[firstKey]
        jsonData[firstKey][str(itemID)]['duplicates'] 
        if sender == "checkBox_head":
            jsonData[firstKey][str(itemID)]['slots']['head'] = str(self.lineEdit_head.text())           
        elif sender == "checkBox_face":
            jsonData[firstKey][str(itemID)]['slots']['face'] = str(self.lineEdit_face.text())             
        elif sender == "checkBox_torso":
            jsonData[firstKey][str(itemID)]['slots']['torso'] = str(self.lineEdit_torso.text())   
        elif sender == "checkBox_hips":
            jsonData[firstKey][str(itemID)]['slots']['hips'] = str(self.lineEdit_hips.text())   
        elif sender == "checkBox_feet":
            jsonData[firstKey][str(itemID)]['slots']['feet'] = str(self.lineEdit_feet.text())               
        elif sender == "checkBox_other":
            jsonData[firstKey][str(itemID)]['slots']['other'] = str(self.lineEdit_other.text())   
                                             
        self.lineEdit_status.setText(msg)
        self.haveUnsavedData()

    def browseItem(self, sender, msg):
        fd = QtGui.QFileDialog()
        defaultDirectory = 'Z:/pim/Maya/avatars/penguin/'
        if os.path.exists(defaultDirectory):
            fileName = fd.getOpenFileNames(None, "Select json file to open", defaultDirectory, "Mmf (*.mmf )");
        else:
            fileName = fd.getOpenFileNames(None, "Select json file to open", "/home", "Mmf (*.mmf )");
        try:
            temp, temp, fileName = str(fileName[0]).rpartition("\\")     
        except:
            pass
        if fileName != "":          
            if sender == "pushButton_browse_head" :
                self.lineEdit_head.setText(fileName)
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
            self.haveUnsavedData()
            
        
    def haveUnsavedData(self):
        self.pushButton_saveAndUpdate.setStyleSheet("background-color: rgb(255, 179, 179);")

    def allDataIsSaved(self):
        self.pushButton_saveAndUpdate.setStyleSheet("background-color: rgb(188, 255, 190);")        
 
    def saveAndUpdateJsonFile(self):
        print " Save "
        filePath = str(self.lineEdit_savefilepath.text()).replace("\\", "/")
        directory, temp, fileName = filePath.rpartition("/")
        print directory
        if os.path.isdir(directory):
            print "Directory Exists "
            fileHandle = open(filePath, "w")
            fileHandle.write(json.dumps(jsonData, sort_keys=True))
            #json.dumps(data, sort_keys=True)
            fileHandle.close()
        else:
            QtGui.QErrorMessage.showMessage(QtGui.QErrorMessage.qtHandler(), "Error: " + "Directory doesn't exist")
            
        
        
        
def main(): 
    plateform = ''
    try:
        print cmds.about(version=True)
        plateform = 'maya'
    except:
        plateform = 'standalone'

    if plateform == 'maya':
        print "Maya Version"
        global cp_InventoryWin
        cp_InventoryWin = CP_inventory()
        if cmds.dockControl('cp_InventoryWin_dock', q=1, ex=1):
            cmds.deleteUI('cp_InventoryWin_dock')
        allowedAreas = ['right', 'left']
        renderToolLayout = cmds.paneLayout(configuration='single', width=345)
        docControl = cmds.dockControl('cp_InventoryWin_dock', allowedArea=allowedAreas, area='right', content=renderToolLayout, label='cp_Inventory')
        try: 
            cmds.control('cp_Inventory', e=True, p=renderToolLayout)
        except:
            print sys.exc_info()
            pass

        '''  To fix maya bug where Maya does not dock the windows properly '''
        currentParent = cmds.control('cp_Inventory', q=True, p=1)
        while (currentParent.split("|")[len(currentParent.split("|")) - 1] in renderToolLayout):
            if cmds.dockControl('cp_InventoryWin_dock', q=1, ex=1):
                cmds.deleteUI('cp_InventoryWin_dock')
            allowedAreas = ['right', 'left']
            renderToolLayout = cmds.paneLayout(configuration='single', width=345)
            docControl = cmds.dockControl('cp_InventoryWin_dock', allowedArea=allowedAreas, area='right', content=renderToolLayout, label='cp_Inventory')
            cmds.control('cp_Inventory', e=True, p=renderToolLayout)
  
    elif plateform == 'standalone':
        print "Standalone Version"
        app = QtGui.QApplication(sys.argv)
        win = CP_inventory()
        win.show()
        sys.exit(app.exec_())

            

        
    
if __name__ == "__main__":
    main()
    
