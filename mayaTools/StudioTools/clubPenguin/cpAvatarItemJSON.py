#####################################
# Club Pengiun JSON
# matt.antoski@disney.com
# CP Avatar JSON helper class
#####################################
import json
import ficus

class cpAvatarItemJSON():
        
    def getJSONData(self,jsonFile):
        json_data=open(jsonFile)
        jsonData = json.load(json_data)
        json_data.close()
        
        return jsonData
        
def getKeyFromObjectName(jsonData, itemID, objectName):
    """
    get keys the key from object name. Required parameters are the json file, the 
    item ID number and the object name you want the keys returned to
    """
    key = []
    
    items = jsonData.get("items")
    
    
    for item in items:
        if item == str(itemID):
            children = items.get(item)
            key = children.get(objectName)

    return key

def getItemIDNumberFromItemName(jsonData, itemName):
    "function to get the itemID from the item name"
    itemID = ''
     
    itemTree = ficus.Tree(jsonData)        
    nameBuffers = itemTree.search('items/?/name')
    """
    for nameBuffer in nameBuffers:
        for name in nameBuffer:        
            if name == itemName:                
                itemID = nameBuffer[0].split("/")[1]
                break
    """
    for namebuffs in nameBuffers:
        if namebuffs[2] == itemName:
            itemID = namebuffs[0].split("/")[1]                
    
    return itemID

def getItemIDNumbersFromItemNames(jsonData, itemNames):
    "takes an array and return an array of itemIDs"
    itemIDs = []
     
    itemTree = ficus.Tree(jsonData)        
    nameBuffers = itemTree.search('items/?/name')
    
    for item in itemNames:
        for namebuffs in nameBuffers:  
            if item == namebuffs[2]:
                itemIDs.append(namebuffs[0].split("/")[1])
                break
                            
    return itemIDs


def getItemNameFromItemID(jsonData, itemID):
    "function to get the item name from item ID"
    itemName = ''
    
    itemIDs = jsonData.get("items")
    
    for itID in itemIDs:
        if itemID == itID:
            itemName = itemIDs[itID].get("name")
            break
    
    if itemName:
        return itemName
    else:
        itemName = '<Item Number does not exist!>'
        return itemName
       
    
def getDuplicateListFromItemID(jsonData, itemID):
    "function to get the itemID from the item name"
    duplicateList = ''
    
    duplicateDict = jsonData.get("duplicates")
    
    for duplicateItems in duplicateDict:
        for dItems in duplicateItems:        
            if dItems == str(itemID):
                duplicateList = duplicateItems            
                break
            
    return duplicateList    

def getItemNamesFromSlotType(jsonData, slotType):
    print("getItemNamesFromSlotType(%s, %s)" % ("data", slotType))
    itemNames = []
    
    itemIDs = jsonData.get("items")
    
    for itemID in itemIDs:
        print itemID
        slots = itemIDs[itemID].get("slots")
        for slot in slots.keys():
            print("\t%s" % slot)
            if slot == slotType:
                if not slots[slot] == None:
                    print("\tTRUE!")
                    itemNames.append(itemName)
        # slotName = itemIDs[itemID].get("slots")
        # itemName = itemIDs[itemID].get("name")
        # if slotName:
            # if slotName.keys()[0] == slotType:
                # itemNames.append(itemName)
                
    return itemNames
    
def getItemNamesFromSlotTypes(jsonData, slotTypes):
    # print("getItemNamesFromSlotType(%s, %s)" % ("data", slotTypes))
    itemNames = []
    
    itemIDs = jsonData.get("items")
    for itemID in itemIDs:
        slots = itemIDs[itemID].get("slots")
        for slot in slots.keys():
            if slot in slotTypes:
                if isinstance(slots[slot], basestring):
                    itemNames.append(itemIDs[itemID].get("name"))
    return itemNames
    
    
    
    
    