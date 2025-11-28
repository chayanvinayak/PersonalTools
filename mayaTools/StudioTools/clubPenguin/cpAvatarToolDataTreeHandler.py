########################
# Avatar Data Tree handler
# matt.antoski@disney.com
# Class to handle the data in the Avatar Data UI
########################
import maya.cmds as cmds
import json
import ficus

itemJSON_CONST = "Z:/pim/build/3d/data/example.json"

class treeJsonDictionary(object):
    '''
    Simple class to give tree items index numbers. This is a work around
    for having the same objects in the maya's data tree structure
    '''
    def __init__(self, treeDict={}):
        self.treeDict = treeDict

def setTreeItemDict(itemIdxNum, item, itemLabel):
    "sets the tree item dictionary into memory calling the treeJsonDictionary class"
    dct = treeJsonDictionary()    
    dct.treeDict.update({itemIdxNum:(item+"/"+itemLabel)})
    return True

def getTreeItemDict():
    "returns the tree item dictionary from memory calling the treeJsonDictionary class"
    dct = treeJsonDictionary()
    return dct.treeDict

def getItemLabelfromItemName(itemName):
    "returns the label item from the tree dict passing the item name"
    
    dct = getTreeItemDict()
    itemNameBuffer = []
    for d in dct:
        itemNameBuffer = dct[d].split("/")        
        if itemNameBuffer[0] == itemName:            
            return itemNameBuffer[1]
            break
          
def cleanTreeItemDict():
    "clears the tree item dictionary into memory calling the treeJsonDictionary class"
    dct = treeJsonDictionary()
    dct.treeDict.clear()       
    
def replaceValueInTreeDict(nodeName, nodeValue):
    "find a the value in the dict and replaces with the value parameter"
    DATA = getTreeItemDict()
    
    for name, datalist in DATA.iteritems():               
        dataBufferA = datalist.split("/")
        dataBufferB = dataBufferA[1].split(":")
        if dataBufferA[0] == nodeName:
            DATA[name] = (dataBufferA[0]+"/"+dataBufferB[0]+":"+nodeValue)

def importJsonDataToUITree(treeViewID, jsonFile, itemIDNumber):    
    "reads and imports json data to the avatar data UI tree using ficus"
    cleanTreeItemDict()
    currentTreeItems = []
            
    json_data=open(jsonFile)
    jsonData = json.load(json_data)
    json_data.close()
    
    itemTree = ficus.Tree(jsonData)
    objectBuffers = itemTree.search("*/"+itemIDNumber+"/*")
    
    cmds.treeView(treeViewID, e=True, ra=True)
    cmds.treeView(treeViewID, e=True, addItem = ("items", ""))
    cmds.treeView(treeViewID, e=True, scl=(("items"), 0.4, 0.4, 0.4)) 
                  
    for objects in objectBuffers:
          
        maItems = objects[0].split("/")
    
        for i in range(len(maItems)):
            currentTreeItems = cmds.treeView(treeViewID, q=True, children=True) 
            if maItems[i-1]: 
                if not any(maItems[i] in s for s in currentTreeItems):            
                    cmds.treeView(treeViewID, e=True, addItem = ((maItems[i]),maItems[i-1]))
                    cmds.treeView(treeViewID, e=True, scl=((maItems[i]), 0.4, 0.4, 0.4))                                                            
            else:
                cmds.treeView(treeViewID, e=True, addItem = (maItems[i],'items'))
    i = 0
              
    for obj in objectBuffers:
        currentTreeItemsB = cmds.treeView(treeViewID, q=True, children=True)
            
        if any(obj[1] in s for s in currentTreeItemsB):
            if isinstance(obj[2], list):
                itemString = ', '.join(obj[2])
            elif obj[2] == None or obj[2] == "":
                itemString = ''
            elif obj[2] == False:
                itemString = "false"
            elif obj[2] == True:
                itemString = "true"
            else:
                itemString = obj[2]
            i += 1
            
            labelName = (obj[1]+" : "+itemString)    
            cmds.treeView(treeViewID, e=True, dl=(obj[1], labelName),idx=0)
            cmds.treeView(treeViewID, e=True, idc=avatarDataTreeItemSelectHandler)
            cmds.treeView(treeViewID, e=True, scl=(obj[1], 0.404, 0.553, 0.698))            
            setTreeItemDict(i, obj[1], labelName)             
    
def updateNodeTextFields(itemLabel=None,nodeName=False, nodeValue=False):
    "updates the text fields from the selection in the UI Tree"
    if itemLabel:
        if nodeName:
            nodeNameData = itemLabel.split(":")[0]
            cmds.textField('nodeNameTF', e=True, tx=nodeNameData)
        if nodeValue:
            nodeValueData = itemLabel.split(":")[1]
            cmds.textField('nodeValueTF', e=True, tx=nodeValueData)
    return

def avatarDataTreeItemSelectHandler(*args):
    "handles the calls on item select" 
    selectedItems = cmds.treeView('avatarDataTree_TV', q=True, si=True) #Cant figure out a way NOT to hardcode this. (Maya is retarded!)
    itemLabel = getItemLabelfromItemName(selectedItems[0])    
    updateNodeTextFields(itemLabel, nodeName=True, nodeValue=True)

def avatarDataTreeUpdateBTNHandler():
    '''
    handles the calls when the update button is pressed
    takes the value from Node value and updates the item label
    '''
    nodeNameBuffer = cmds.textField('nodeNameTF', query=True, tx=True)
    nodeName = nodeNameBuffer.strip()
    nodeValue = cmds.textField('nodeValueTF', query=True, tx=True)    
    treeItem = cmds.treeView('avatarDataTree_TV', q=True, si=True)   
    
    if treeItem[0] == nodeName:
        replaceValueInTreeDict(nodeName, nodeValue)
        cmds.treeView('avatarDataTree_TV',e=True,dl=(nodeName, nodeName+" : "+nodeValue))
    
def avatarDataTreeSaveBTNHandler():
    '''
    handles the calls when the "save button" is pressed.
    Data will need to be written to a json temp file, validated
    once passed, written to final file.    
    '''
    print "saving..."        
def avatarDataTreeAddEntryBTNHandler():
    '''
    handles the calls when the "add Entry" button is pressed.
    '''
    #get contents of the tree
    #get the selection
    #rebuild tree with new underneath 

def avatarDataTreeRemoveEntryBTNHandler():
    '''
    handles the calls when the "add Entry" button is pressed.
    '''
    #get the contest of the tree
    #get the selection
    #rebuild tree without Selection
 
