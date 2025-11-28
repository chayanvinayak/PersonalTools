##########################
# Club Penguin Avatar Tool
# matt.antoski@disney.com    
# Main business logic
#
#########################

import maya.cmds as cmds
import os.path
import cpAvatarToolDataTreeHandler
import json
import cpGetCharacter
import cpErrorHandler
import cpWeight
import cpCamera
import cpBindPose
import ficus
import AlienbrainMaya
import alpineRamp
import cpGetAS3Folder
import shutil
import stat
import cpAvatarItemJSON
reload(cpAvatarItemJSON)
import sys
import re
import webbrowser

############ sys paths #########################
new_path = "Z:/Art_Tools/python/Libs/2.6/PyQt64bit/Lib/site-packages"
new_pathB = "Z:/Art_Tools/python/Libs/2.6/PyQt64bit/Lib/site-packages/PyQt4"
if not (new_path in sys.path):
    sys.path.append(new_path)
if not (new_pathB in sys.path):
    sys.path.append(new_pathB)
    
from PyQt4 import QtGui, QtCore, uic
from PyQt4.QtGui import QApplication, QLineEdit, QTableWidget, QTableWidgetItem, QWidget, QVBoxLayout
################################################


avatarJSON_CONST = 'Z:/pim/Maya/jsonData/penguin_items.json'
penguinMeshDirectory_CONST = 'Z:/pim/Maya/avatars/penguin/mesh/'
puffleMeshDirectory_CONST = ''
namespace_CONSTANT = "anim:"
penguinBlinn_CONSTANT = 'Z:/pim/Maya/avatars/penguin/texture/default/pim_defaultBlinn.ma'
mmfDirectory_CONSTANT = 'Z:/pim/build/3d/avatars/penguin/mesh/' #this will change
itemDataPenguinJSON_CONSTANT = 'Z:/pim/build/3d/data/itemDataPenguin.json' #this will change
itemDataPenguinJSONTemp_CONSTANT = 'Z:/pim/build/3d/data/itemDataPenguinTEMP.json' #this will change
penguinTextureDirectoryMAYA_CONSTANT = 'Z:/pim/Maya/avatars/penguin/texture/' #this will change
penguinTextureDirectoryBUILD_CONSTANT = 'Z:/pim/build/3d/avatars/penguin/texture/' #this will change

def populateItemsTextScrollList(scrollList, getLatest=True):
    
    #update for UI 2.0
    scrollList.clear()
    if getLatest == True:
        AlienbrainMaya.getLatest(avatarJSON_CONST)    
    json_data=open(avatarJSON_CONST)
    jsonData = json.load(json_data)
    json_data.close()
    
    items = jsonData.get("items")

    count = 0
    
    for item in items:
        children = items.get(item)
        for child in children:
            if child == "name":
                #print count
                name = children.get(child)
                scrollList.insertRow(count)   
                #itemNumber = QTableWidgetItem(str(item))
                #itemName = QTableWidgetItem(str(name))
                scrollList.setItem(count, 0, QtGui.QTableWidgetItem(item))
                scrollList.setItem(count, 1, QtGui.QTableWidgetItem(name))
                count += 1
                  
    scrollList.resizeColumnsToContents()

        
def getItemPiecesFromItemName(itemName):
    
    itemPieces = []
    
    json_data=open(avatarJSON_CONST)
    jsonData = json.load(json_data)
    json_data.close()
    
    itemTree = ficus.Tree(jsonData)
    nameBuffers = itemTree.search('*/name')
    #get the item ID
    for nameBuffer in nameBuffers:
        for name in nameBuffer:        
            if name == itemName:                
                itemID = nameBuffer[0].split("/")[1]
                break
    #get the itemPieces from the item ID
    itemPieceBuffer = itemTree.search('*/'+itemID+'/slots/*')
    
    for item in itemPieceBuffer:
        piece = item[len(item)-1]
        if not piece == None:
            itemPieces.append(piece)
    
    return itemPieces

def searchItemsScrollList(scrollList, textField):
        
        json_data=open(avatarJSON_CONST)
        jsonData = json.load(json_data)
        json_data.close()        
        
        searchKey = str(textField.text())

        #self.tableWidget_duplicates.resizeColumnsToContents()
        
        ''' Empty ListBox '''
        while scrollList.rowCount() > 0:
            scrollList.removeRow(scrollList.rowCount() - 1)
        
        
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
                    scrollList.insertRow(counter)  
                    scrollList.setItem(counter , 0, QtGui.QTableWidgetItem(id[i]))             
                    scrollList.setItem(counter, 1, QtGui.QTableWidgetItem(names[i]))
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
                        scrollList.insertRow(counter)  
                        scrollList.setItem(counter , 0, QtGui.QTableWidgetItem(id[i]))             
                        scrollList.setItem(counter , 1, QtGui.QTableWidgetItem(names[i]))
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
                        scrollList.insertRow(counter)  
                        scrollList.setItem(counter , 0, QtGui.QTableWidgetItem(id[i]))             
                        scrollList.setItem(counter , 1, QtGui.QTableWidgetItem(names[i]))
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
                    scrollList.insertRow(counter)  
                    scrollList.setItem(counter , 0, QtGui.QTableWidgetItem(id[i]))             
                    scrollList.setItem(counter , 1, QtGui.QTableWidgetItem(names[i]))
                    counter += 1
                except:
                    pass 
                
        elif isinstance(searchKey, str):
            for i in xrange(len(names)):
                if searchKey.lower() in str(names[i]).lower():     
                    scrollList.insertRow(counter)  
                    scrollList.setItem(counter , 0, QtGui.QTableWidgetItem(id[i]))             
                    scrollList.setItem(counter , 1, QtGui.QTableWidgetItem(names[i]))
                    counter += 1
                    
        scrollList.resizeColumnsToContents()

''' 
def searchItemsScrollList(scrollList, textField):    
    "search for string in Item Scroll List. Is not case sensitive"
    
    def getScrollListItems(scrollList):
        "returns all items in scroll list"
        items = []
        rows = scrollList.rowCount()        
        for i in range(rows):
            if scrollList.item(i,1):
                items.append(scrollList.item(i,1).text())
    
        return items
    
    def searchByItemNumber(scrollList, searchString):
        "search for the item number, and repopulate the scroll list."
        #cmds.textScrollList(scrollList, e=True, ra=True)        
        scrollList.clear()
        itemID = searchString
        
        s = cpAvatarItemJSON.cpAvatarItemJSON()
        jsonData = s.getJSONData(avatarJSON_CONST)
        
        itemName = cpAvatarItemJSON.getItemNameFromItemID(jsonData, itemID)        
        
        #cmds.textScrollList(scrollList, e=True, a=itemName)
        scrollList.insertRow(0)        
        item = QTableWidgetItem(str(itemName))
        itemNumber = QTableWidgetItem(str(itemID))
        scrollList.setItem(0, 0, QtGui.QTableWidgetItem(itemNumber))   
        scrollList.setItem(0, 1, QtGui.QTableWidgetItem(item))
        
   
    def searchByString(scrollList, searchString):
        "search for the item string, and repopulate the scroll list." 
        populateItemsTextScrollList(scrollList, getLatest=False)
        print "Searching..."
        if searchString:
            items = getScrollListItems(scrollList)

            itemsToAdd = []
            count = 0   
            for it in items:                
                item = str(it)         
                
                if(' ' in searchString) == True:
                    multiString = searchString.split(" ")
                    for ms in multiString:
                        lcItem = item.lower()
                        lcSearchKey = ms.lower()
                        itemBuffer = lcItem.find(lcSearchKey)            
                        if not itemBuffer == -1:
                            count += 1
                            if count == 2:    
                                itemsToAdd.append(item)
                    count = 0                                             
                else:
                    lcItem = item.lower()
                    lcSearchKey = searchString.lower()
                    itemBuffer = lcItem.find(lcSearchKey)            
                    if not itemBuffer == -1:        
                        itemsToAdd.append(item)      
     
            scrollList.clear()
            i = 0
            
            s = cpAvatarItemJSON.cpAvatarItemJSON()
            jsonData = s.getJSONData(avatarJSON_CONST)   
            
            #print itemsToAdd
            itemIDs = cpAvatarItemJSON.getItemIDNumbersFromItemNames(jsonData, itemsToAdd)            
            
            for x in range(len(itemsToAdd)):
                #cmds.textScrollList(scrollList, e=True, a=itemToAdd)
                scrollList.insertRow(i)
                #itemName = cpAvatarItemJSON.getItemIDNumberFromItemName(jsonData, itemToAdd)        
                #item = QTableWidgetItem(str(itemToAdd))                
                scrollList.setItem(i, 0, QtGui.QTableWidgetItem(itemIDs[x]))
                scrollList.setItem(i, 1, QtGui.QTableWidgetItem(itemsToAdd[x]))
                i += 1               
        else:
            scrollList.clear()
            populateItemsTextScrollList(scrollList)
        
    searchString = str(textField.text())
    #digit check
    if re.match("^[0-9]", searchString):
        searchByItemNumber(scrollList, searchString)  
    else:
        filterIds(scrollList, textField)
        #searchByString(scrollList, searchString)    
'''
def filterItemsInTextScrollList(scrollList, checkBoxGroup):    
    "filter items in the text scroll list"
    
    def emptyScollList(scrollList):
        while scrollList.rowCount() > 0:
            scrollList.removeRow(scrollList.rowCount() - 1)
    
    def getSlotNameFromCheckBoxIdentifier(checkBoxIdentifier):
        return str(checkBoxIdentifier[3:])
    
    def rePopulateList(scrollList, filteredItems, filteredItemIDs):
        "repopulates the scroll list with the filtered items"
                  
        i=0    
        for x in range(len(filteredItems)):
            scrollList.insertRow(i)        
            #item = QTableWidgetItem(str(it))            
            scrollList.setItem(i, 0, QtGui.QTableWidgetItem(filteredItemIDs[x]))
            scrollList.setItem(i, 1, QtGui.QTableWidgetItem(filteredItems[x]))
            i += 1            
            #cmds.textScrollList(scrollList, edit=True, a=item)
        scrollList.resizeColumnsToContents()

    
    #get json data
    s = cpAvatarItemJSON.cpAvatarItemJSON()
    jsonData = s.getJSONData(avatarJSON_CONST)    
    
    emptyScollList(scrollList)
    checkedSlots = []
    for cb in checkBoxGroup:
        if cb.checkState() == 2:
            # print cb.objectName()           
            checkedSlots.append(getSlotNameFromCheckBoxIdentifier(cb.objectName()))
    # print checkedSlots
    itemList = cpAvatarItemJSON.getItemNamesFromSlotTypes(jsonData, checkedSlots)
    itemIDs = cpAvatarItemJSON.getItemIDNumbersFromItemNames(jsonData, itemList)  
    rePopulateList(scrollList, itemList, itemIDs)
            
def sortItemsInTextScrollList(scrollList, filterType):
    "Sorts the items in the text scroll list"
    def getItems(scrollList,columnNumber):
        items = []
        rows = scrollList.rowCount()        
        for i in range(rows):
            if scrollList.item(i,columnNumber):
                items.append(scrollList.item(i,columnNumber).text())
    
        return items
    
    s = cpAvatarItemJSON.cpAvatarItemJSON()
    jsonData = s.getJSONData(avatarJSON_CONST)
    
    if filterType == "name":
        #itemIDs = getItems(scrollList,1)   
        itemNames = getItems(scrollList,1)
       
        sortedNames = itemNames
        sortedNames.sort()
        itemIDs = cpAvatarItemJSON.getItemIDNumbersFromItemNames(jsonData, sortedNames)  
        
        scrollList.clear()
        
        for i in range(len(sortedNames)):
            scrollList.insertRow(i)       
            scrollList.setItem(i, 0, QtGui.QTableWidgetItem(itemIDs[i]))
            scrollList.setItem(i, 1, QtGui.QTableWidgetItem(sortedNames[i]))
      
    if filterType == "id":
        
        itemIDs = getItems(scrollList,0)
       
        sortedIDs = itemIDs
        sortedIDs.sort()
                
        #itemIDs = cpAvatarItemJSON.getItemIDNumbersFromItemNames(jsonData, sortedNames)        
        scrollList.clear()
        
        for i in range(len(sortedIDs)):
            itemName = cpAvatarItemJSON.getItemNameFromItemID(jsonData, sortedIDs[i])
            scrollList.insertRow(i)       
            scrollList.setItem(i, 0, QtGui.QTableWidgetItem(sortedIDs[i]))
            scrollList.setItem(i, 1, QtGui.QTableWidgetItem(itemName))        
    
    '''
    items = getItems(scrollList)
    sortedItems = items
    sortedItems.sort()
    sortedIDs = cpAvatarItemJSON.getItemIDNumbersFromItemNames(jsonData, sortedItems)    
    scrollList.clear()
    
    print sortedItems
    print sortedIDs
    
    i=0 
    for x in range(len(sortedItems)):
        scrollList.insertRow(i)       
        scrollList.setItem(i, 0, QtGui.QTableWidgetItem(sortedIDs[x]))
        scrollList.setItem(i, 1, QtGui.QTableWidgetItem(sortedItems[x]))
        i += 1   
    
    
    for sortedItem in sortedItems: 
        scrollList.insertRow(i)        
        item = QTableWidgetItem(str(sortedItem))
        scrollList.setItem(i, 1, QtGui.QTableWidgetItem(item))
        i += 1   
    
    
    items = cmds.textScrollList(scrollList, q=True, ai=True)
    sortedItems = items
    sortedItems.sort()
    for item in items:
        cmds.textScrollList(scrollList, e=True, ri=item)
    for sortedItem in sortedItems:
        cmds.textScrollList(scrollList, e=True, a=sortedItem )
    '''
def attachWgtFile(item, itemPath, character):
    #import cpBindPose
    import avatarSkin
    #import os
    reload(avatarSkin)
    reload(cpBindPose)   
    
    wgtPath = (itemPath+item+'.wgt')                
     
    if os.path.exists(wgtPath):                   
        cpWeight.cleanWGT(wgtPath) 
        if cmds.objExists('Penguin_Avatar'):
            cpWeight.bindWGT(wgtPath, item)
        elif cmds.objExists('anim:Penguin_Avatar'):
            currentFrame = cmds.currentTime(query=True)
            cmds.currentTime(-5, edit=True)
            
            if character == 'penguin':
                cpBindPose.setPenguinBind()        
            if character == 'puffle':
                cpBindPose.setPuffleBind()  
            
            cpWeight.bindWGT(wgtPath, item)
            cmds.currentTime(currentFrame, edit=True)
        else:
            cpErrorHandler.cpError(errorMessage="Please import the penguin rig", cfmdialog=True, runtimeError=True)
    else:
        #cmds.error('%s does not exist! Please get lastest on file from AlienBrain \r. If file doesnt exist on AlienBrain a new wgt file is required.'%wgtPath)
        message = ('%s does not exist! Please get lastest on file from AlienBrain \r. If file doesnt exist on AlienBrain a new wgt file is required.'%wgtPath)
        cpErrorHandler.cpError(errorMessage=message, cfmdialog=True, runtimeError=True)
           
def itemIN(scrollList):
    "imports the item into the scene" 

    def getTexture(obj, itemID):
        "get the most recent texture for the source mesh"
        relat = cmds.listRelatives(obj)
        shadingEngine = cmds.listConnections(relat, type='shadingEngine')
        shader = cmds.ls(cmds.listConnections(shadingEngine), mat=True)
        textureNode = cmds.ls(cmds.listConnections(shader[0]), tex=True)
        textureFile = cpAvatarItemJSON.getKeyFromObjectName(jsonData, itemID, "colortex")
        slot = cpAvatarItemJSON.getKeyFromObjectName(jsonData, itemID, "oldSlot")
        textureDirectory = (penguinTextureDirectoryMAYA_CONSTANT+slot+"/")
        
        if not AlienbrainMaya.getLatest(textureDirectory+textureFile):             
            cmds.setAttr(textureNode[0]+".fileTextureName",(textureDirectory+textureFile),type="string")                
        else:
            cpErrorHandler.cpError(errorMessage=("**ERROR: Texture file %s doesnt exist on alienbrain"%textureFile), 
                                   cfmdialog=True, runtimeError=True)            
    
    s = cpAvatarItemJSON.cpAvatarItemJSON()
    jsonData = s.getJSONData(avatarJSON_CONST)
            
    #selectedItem = cmds.textScrollList(scrollList, q=True, si=True)
    selectedItem = str(scrollList.currentItem().text())
    #itemID = cpAvatarItemJSON.getItemIDNumberFromItemName(jsonData, selectedItem[0])
    itemID = cpAvatarItemJSON.getItemIDNumberFromItemName(jsonData, selectedItem)
    sourceMesh = cpAvatarItemJSON.getKeyFromObjectName(jsonData, itemID, "sourceMesh")   
    wgtFileName = sourceMesh.split(".")[0]
    slot = sourceMesh.split("_")[2] #this will change with item file name change eventually
    char = sourceMesh.split("_")[1] #this will change with item file name change eventually
    
    if char == "penguin":
        meshFolder = penguinMeshDirectory_CONST        
        #penguin check
        if not(cmds.objExists("anim:Penguin_Avatar")):
            cpGetCharacter.refChar(penguin=True)   
        
    if char == "puffle":
        meshFolder = puffleMeshDirectory_CONST
        #puffle check
        
    avatarFilePath = (meshFolder+slot+"/"+sourceMesh)   
    itemPath = (meshFolder+slot+"/")
    
    if AlienbrainMaya.getLatest(avatarFilePath):                        
        avatarFilePath = (meshFolder+slot+"/_archive/"+sourceMesh) #added code as source mesh isnt always correct in the json file.
    
    avatarItem = cmds.file(avatarFilePath, i=True, type="mayaAscii", rnn=True)       

    keyFrameState = 0
    
    if cmds.autoKeyframe(query=True, state=True) == True:
        keyFrameState = 1        
        cmds.autoKeyframe(state=False)               
    attachWgtFile(wgtFileName, itemPath, char)
    if keyFrameState == 1:
        cmds.autoKeyframe(state=True)                            

    getTexture(avatarItem,itemID)

def itemOUT(scrollList):    
    "removes the item from the scene"
    
    def deleteItemShader(item):    
        relat = cmds.listRelatives(item)
        shadingEngine = cmds.listConnections(relat[0],type='shadingEngine')
        shader = cmds.ls(cmds.listConnections(shadingEngine), mat=True)
        texture = cmds.ls(cmds.listConnections(shader), type='file')
        
        cmds.delete(shadingEngine)
        cmds.delete(shader)
        cmds.delete(texture)
        
        if cmds.objExists(item+'_MAT'):
            toonTexture = cmds.ls(cmds.listConnections(item+'_MAT'), type='file')
            cmds.delete(item+'_MAT')
            cmds.delete(toonTexture)
        if cmds.objExists(item+'_mayaMAT'):
            mayaTexture = cmds.ls(cmds.listConnections(item+'_mayaMAT'), type='file')
            cmds.delete(item+'_mayaMAT')
            cmds.delete(mayaTexture)
          
    selected = cmds.ls(sl=True)
        
    if selected:
        for each in selected:
            deleteItemShader(each)
            cmds.delete(each)    

def batchExportMMF():  
    
    def defaultShaderCheck():
        if not cmds.objExists('pim_DefaultBlinn1'):
            if os.path.exists(penguinBlinn_CONSTANT):
                AlienbrainMaya.getLatest(penguinBlinn_CONSTANT)
            else:
                try:
                    AlienbrainMaya.getLatest(penguinBlinn_CONSTANT)   
                except:
                    cpErrorHandler.cpError(errorMessage=('%s does not exist on AlienBrain'%penguinBlinn_CONSTANT), 
                                           cfmdialog=True, runtimeError=True)                                       
                    return False
        return True   
    
    def attachDefaultShaderToMesh(shader):     
        
        if defaultShaderCheck:
            if not cmds.objExists('pim_DefaultBlinn1'):
                cmds.file(penguinBlinn_CONSTANT, i=True, type="mayaAscii")        
        
        cmds.select(shader)
        cmds.hyperShade(assign='pim_DefaultBlinn1')   
    
    def exportTextureFile(meshName):
         
        slotName = meshName.split("_")[2]
        
        #get from Maya folder and copy to Build folder
        src = (penguinTextureDirectoryMAYA_CONSTANT+slotName+'/'+meshName+'.png')
        dstBuild = (penguinTextureDirectoryBUILD_CONSTANT+slotName+'/'+meshName+'.png')
        dstWare = (cpGetAS3Folder.getTextureFolder(slotName)+meshName+'.png')
        
        if os.path.exists(dstBuild):
            try:
                AlienbrainMaya.checkOutFile(dstBuild)
            except:
                print '** Error: Unable to checkout %s'%dstBuild 
        try:
            AlienbrainMaya.getLatest(src)        
            print '** Success: Got latest on %s'%src
        except:
            print '** Error: Failed to get latest on %s'%src
            cmds.error('** Error: Failed to get latest on %s'%src)           
        
        if os.path.exists(src):  
            try:
                AlienbrainMaya.checkOutFile(src)
            except:
                print '** Error: Unable to checkout %s'%src        
            try:            
                shutil.copyfile(src,dstBuild)  
                print '***Success: Texture Exported to build folder. %s'%dstBuild        
            except:
                print '***Error: Failed to copy Texture path %s to build folder %s.!'%(src,dstBuild)
            try:
                if os.path.exists(src):
                    shutil.copyfile(src,dstWare)  
                print '***Success: Texture Exported to ware-as3 folder. %s'%dstWare
            except:
                print '***Error: Failed to copy Texture path %s to As3-ware folder %s.!'%(src, dstWare)
            try:
                AlienbrainMaya.checkInFile(src)
            except:
                print '** Error: Unable to checkin %s'%src
                   
        if os.path.exists(dstBuild):                
            AlienbrainMaya.checkInFile(dstBuild)

    def writePenguinItemJsonFile(meshName):
        
        try:
            AlienbrainMaya.getLatest(itemDataPenguinJSON_CONSTANT)
        except:
            #errorPrompt('%s does not exist in Alienbrain'%itemDataPenguinJSON_CONSTANT)
            cmds.error('%s does not exist in Alienbrain'%itemDataPenguinJSON_CONSTANT)
            print '### ERROR: %s does not exist'%itemDataPenguinJSON_CONSTANT
        
        json_data=open(itemDataPenguinJSON_CONSTANT)
        jsonData = json.load(json_data)
        json_data.close()
        #jsonData = getJsonData(itemDataPenguinJSON_CONSTANT)
        itemNumber = meshName.split("_")[3]  
    
        found = 0
        for each in jsonData:
            if itemNumber == each:
                print ('item number %s found in!, no action taken'%itemNumber)
                found = 1
                                
        if found == 0:
            #data = json.load(itemDataPenguinJSON_CONSTANT)        
            textureString = meshName + '.png'
            meshString = meshName + '.mmf'
            slotNameString = meshName.split("_")[2]
                               
            jsonData[itemNumber] = {'colorTexture': textureString, 'mesh': meshString, 'slotName': slotNameString}
            try:
                AlienbrainMaya.checkOutFile(itemDataPenguinJSON_CONSTANT)
            except:
                cmds.error('Cannot checkout %s'%itemDataPenguinJSON_CONSTANT)
            result = json.dumps(jsonData)
            print '---------------------------'
            print 'writing json file %s' %result
            print '---------------------------'
            write_file = open(itemDataPenguinJSON_CONSTANT, "w")
            write_file.write(json.dumps(jsonData))       
            write_file.close() 
            
            while write_file.close(): #added as file was not closing
                print 'working...'  
              
            try:
                AlienbrainMaya.flush('Z:/pim/build/3d/data/') #remove once Andy commits his change
                AlienbrainMaya.flush(itemDataPenguinJSON_CONSTANT) #remove once Andy commits his change
                AlienbrainMaya.checkInFile(itemDataPenguinJSON_CONSTANT)
            except:
                cmds.error('Cannot checkin %s'%itemDataPenguinJSON_CONSTANT)
        
        wareDataPath = (cpGetAS3Folder.getDataFolder()+'itemDataPenguin.json')
        #copy file to ware-as3 server        
        if os.path.exists(itemDataPenguinJSON_CONSTANT):
            shutil.copyfile(itemDataPenguinJSON_CONSTANT,wareDataPath) 
    
    alpineOptions = ("-exportSkeleton=false;"
                "-exportSkinningData=true;"
                "-jointPrefix=def_;"
                "-hardpointPrefix=hpj_;"
                "-skeletonSegment=;"
                "-exportLODs=false;"
                "-exportBlendShapes=false;"
                "-onlySkinnedGeometry=false;"
                "-mergeMeshes=false;"
                "-genBumpSpec=false;"
                "-useDebugTextures=false;"
                "-mergeBlendShapeTargets=false;"
                "-exportNormals=true;"
                "-exportTangents=true;"
                "-exportBinormals=false;"
                "-exportColors=false;"
                "-encodeNormals=2;"
                "-encodeTangents=2;"
                "-encodeBinormals=2;"
                "-encodeUVs=2;"
                "-encodeColors=2;"
                "-encodeWeights=2;"
                "-tolerance=0.001;"
                "-tempDirectory=C:/Temp/;"
                "-png2atfPath=Z:/Art_Tools/bin/png2atf.exe;"
                "-frameSkip=1;"
                "-startFrame=-1;"
                "-endFrame=-1;"
                "-exportingScale=2;"
                "-textureCompression=1;")

    plugin = cmds.pluginInfo("AlpineExporter.mll", query=True, l=True)
    if not plugin:    
        cpErrorHandler.cpError(errorMessage=('please load AlpineExporter.mll plugin via plugin manager'), cfmdialog=True, runtimeError=True)  
    
    cmds.currentTime(1)    
    objects = cmds.ls(sl=True)
    
    exportedItem = [] 
    
    for each in objects:
        slotName = each.split("_")[2]
        directory = (mmfDirectory_CONSTANT + slotName)        
        filepath = (directory+"/"+each+'.mmf')        
        #get original shader
        relat = cmds.listRelatives(each)
        shadingEngine = cmds.listConnections(relat, type='shadingEngine')
        originalShader = cmds.ls(cmds.listConnections(shadingEngine), mat=True)
        #attach default shader
        attachDefaultShaderToMesh(each)        
        cmds.select(each)
        
        try:
            AlienbrainMaya.getLatest(filepath)
        except:
            cmds.warning('File doesnt exist on alienbrain, making one from scratch')
                           
        if not os.path.exists(filepath):
            cmds.file(filepath, force=True, options=alpineOptions, typ="Alpine Model", pr=True, es=True)
            AlienbrainMaya.importNew(filepath)
        else:                       
            abUser = AlienbrainMaya.getCurrentUserLock(filepath)
            if not abUser:
                try:
                    AlienbrainMaya.checkOutFile(filepath)
                except:
                    cmds.error('Unable to checkout %s'%filepath)
                cmds.file(filepath, force=True, options=alpineOptions, typ="Alpine Model", pr=True, es=True)
                try:
                    AlienbrainMaya.flush(directory) #remove once Andy commits his change
                    AlienbrainMaya.flush(filepath) #remove once Andy commits his change
                    AlienbrainMaya.checkInFile(filepath)
                except:
                    cmds.error('Unable to checkin %s'%filepath)
            else:
                cmds.error('%s is checkout by %s ,Please have them check the file back in'%(filepath,abUser))
        
        #export file to ware-AS3-build
        wareDirectory = cpGetAS3Folder.getMeshFolder(slotName)        
        wareFilePath = (wareDirectory+each+'.mmf')

        if os.path.exists(wareFilePath):
            os.chmod(wareFilePath, stat.S_IWRITE)     
        cmds.file(wareFilePath, force=True, options=alpineOptions, typ="Alpine Model", pr=True, es=True)
        #copy texture to build and ware
        exportTextureFile(each)              
        
        #re-attach original shader  
        cmds.select(each)
        cmds.hyperShade(assign=originalShader[0]) 
        cmds.select(clear=True)        
        #append to json file        
        writePenguinItemJsonFile(each)        
        
        exportedItem.append(each)
    
    expItems = ','.join(exportedItem)                
    cmds.confirmDialog( title='export', message=('Exported %s. \n\r Export Complete.')%expItems, button=['OK'])

def importWGT():
    "Imports the WGT file and binds it to the model using the cpAvatarSkin.py"
    
    if not cmds.objExists('anim:Penguin_Avatar'):
        cpErrorHandler.cpError(errorMessage='No Avatar found in scene. Please import a penguin in.', cfmdialog=True, runtimeError=True)
       
    wgtFilePath = cmds.fileDialog2(fileFilter="*.wgt", dialogStyle=2, fileMode=1, okc='Open')
    
    wgtFileNameBufferA = wgtFilePath[0].split(".")[0]
    wgtFileNameBufferB = wgtFileNameBufferA.split("/")
    wgtFileName = wgtFileNameBufferB[len(wgtFileNameBufferB)-1]
    
    itemPath = (os.path.dirname(wgtFilePath[0])+"/")
    
    char = wgtFilePath[0].split("/")[4]
    
    if cmds.autoKeyframe(query=True, state=True) == True:
        keyFrameState = 1        
        cmds.autoKeyframe(state=False)               
    attachWgtFile(wgtFileName, itemPath, char)
    if keyFrameState == 1:
        cmds.autoKeyframe(state=True)               
    
def exportWGT():
    "Export the WGT file to Alienbrain"
    items=cmds.ls(selection=True, fl=True)    
    if not items:
        cmds.error('Nothing is selected')
    
    subFolder = items[0].split("_")[2]
    wgtPath = (penguinMeshDirectory_CONST + subFolder + '/' + items[0] + '.wgt')
    
    cpWeight.exportWGT(wgtPath, items[0])
    
def cleanScene():
    "removes all objects from the scene"
    cmds.file(new=True,force=True)
    
def toToonShader():
    "Converts the selected objects shaders to a toon shader"    
    objects = cmds.ls(sl=True, fl=True)
    
    for obj in objects:
        relat = cmds.listRelatives(obj)
        shadingEngine = cmds.listConnections(relat, type='shadingEngine')
        shader = cmds.ls(cmds.listConnections(shadingEngine), mat=True)
        if len(shader) > 0:
            if cmds.objExists(shader[0]):
                cmds.select(shader)
                shader = cmds.rename(shader,(obj+'_mayaMAT'))
                alpineRamp.convertMaterial()
                cmds.select(cl=True)
                cmds.select(obj)
                cmds.hyperShade(assign=(obj+'_MAT'))                
        else:
            cpErrorHandler.cpError(errorMessage="Object has no shader!", cfmdialog=True, runtimeError=True)   
    
def toLambertShader():
    "Converts the selected objects shaders to a phong"

    objects = cmds.ls(sl=True, fl=True)    
    
    for obj in objects:        
        #lambert Check
        shadingGrps = cmds.listConnections((obj+'Shape'),type='shadingEngine')
        shaders = cmds.ls(cmds.listConnections(shadingGrps),materials=1) 
        
        if not cmds.objectType(shaders[0]) == 'lambert':          
            print "converting to Lambert..."
            existingMaterial = (obj+"_mayaMAT")
            if cmds.objExists(existingMaterial):
                cmds.delete(obj+"_mayaMAT")            
            
            penguinLambert = cmds.shadingNode('lambert', asShader=True, name=(obj+"_mayaMAT"))
            cmds.connectAttr((obj+"_col_FILE")+'.outColor', penguinLambert+'.color')
            cmds.select(obj)
            cmds.hyperShade(assign=penguinLambert)  
    
def importCPCamera():
    "imports the CP camera into the scene"    

    if cmds.objExists('MetaplaceCamera'):
        cmds.delete('MetaplaceCamera')
            
    cpCamera.getCamera()
    cmds.lookThru('MetaplaceCamera')

def getPenguinRig():
    "imports the penguin rig"
    if not(cmds.objExists("anim:Penguin_Avatar")):
        cpGetCharacter.refChar(penguin=True)
        
def getPuffleRig():
    "import the puffle rig"
    pass
   
def publish():
    "publishes scene content into the engine"
    pass

def lauchHelpDoc():
    "Launch the documenation on the avatar tool"
    print "Launching help documentation"
    url = "https://docs.wdig.com/display/CPPIM/Avatar+Tool+User+Documentation"
    webbrowser.open(url, new=2)
