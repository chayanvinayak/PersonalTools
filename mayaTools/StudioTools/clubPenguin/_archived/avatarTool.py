import maya.cmds as cmds
import os
import stat
import cpBindPose
import AlienbrainMaya
import fileinput
import json

namespace_CONSTANT = 'item_penguin_'
penguinSchema_CONSTANT = 'Z:/pim/Maya/jsonData/penguin_schema_meters.json'
puffleSchema_CONSTANT = 'Z:/pim/Maya/jsonData/puffle_schema_meters.json'
penguinParentFolder_CONSTANT = 'Z:/pim/Maya/avatars/penguin/mesh'
penguinBlinn_CONSTANT = 'Z:/pim/Maya/avatars/penguin/texture/default/pim_defaultBlinn.ma'
penguinRig_CONSTANT = 'Z:/pim/Maya/rig/penguin/Penguin_Rig_a.ma'
itemDataPenguinJSON_CONSTANT = 'Z:/pim/build/3d/data/itemDataPenguin.json'
itemDataPenguinJSONTemp_CONSTANT = 'Z:/pim/build/3d/data/itemDataPenguinTEMP.json'
mmfDirectory_CONSTANT = 'Z:/pim/build/3d/avatars/penguin/mesh/'
penguinTextureDirectoryMAYA_CONSTANT = 'Z:/pim/Maya/avatars/penguin/texture/'
penguinTextureDirectoryBUILD_CONSTANT = 'Z:/pim/build/3d/avatars/penguin/texture/'

def errorPrompt(errorMessage):
    cmds.confirmDialog( title='Error', message=errorMessage, button=['OK']) 

def loadRig():
    import INreadJSON
    
    outputList = INreadJSON.readJSON((cmds.optionVar( q='jsonMayaToolsSchema')), 'mesh')
    pathName = outputList[4]    
    inputDir = cmds.fileDialog2(dir=pathName, fm=4)
    cmds.textFieldButtonGrp('rigField', edit=True, tx=inputDir[0], fcc=True)
    theRig = cmds.textFieldButtonGrp('rigField', query=True, text=True)
    cmds.file(theRig, open=True, force=True)
    populateMain()
    populateLists()    

def jsonFileCheck():    
    if not os.path.exists(penguinSchema_CONSTANT):
        AlienbrainMaya.getLatest(penguinSchema_CONSTANT)    
    
    jsonSchemaToRead = penguinSchema_CONSTANT
    cmds.optionVar( sv=('jsonMayaToolsSchema', jsonSchemaToRead))    
    return  jsonSchemaToRead  

def getCharType():   
    charType = 'penguin'
    return charType

def defaultShaderCheck():
    if not cmds.objExists('pim_DefaultBlinn1'):
        if os.path.exists(penguinBlinn_CONSTANT):
            AlienbrainMaya.getLatest(penguinBlinn_CONSTANT)
        else:
            try:
                AlienbrainMaya.getLatest(penguinBlinn_CONSTANT)   
            except:
                cmds.error('%s does not exist on AlienBrain'%penguinBlinn_CONSTANT)
                return False
    return True  

def attachDefaultShaderToMesh(shader):     
                  
    if defaultShaderCheck:
        if not cmds.objExists('pim_DefaultBlinn1'):
            cmds.file(penguinBlinn_CONSTANT, i=True, type="mayaAscii")
         
    cmds.select(shader)
    cmds.hyperShade(assign='pim_DefaultBlinn1')
     
def showAndHide(mode):

    import maya.mel as mel
    #everything = []
    everything = cmds.textScrollList('mainScrollList', query=True, ai=True)
    #selectedLines = []
    selectedLines = cmds.textScrollList('mainScrollList', query=True, si=True)
    if mode == "hideAll":
        for each in everything:
            cmds.select(each, r=True)
            mel.eval("HideSelectedObjects")
    if mode == "showAll":
        for each in everything:
            cmds.select(each, r=True)
            mel.eval("ShowSelectedObjects")
    if mode == "hideSelected":
        for each in selectedLines:
            cmds.select(each, r=True)
            mel.eval("HideSelectedObjects")
    if mode == "showSelected":
        for each in selectedLines:
            cmds.select(each, r=True)
            mel.eval("ShowSelectedObjects")        

def cleanWgtFile(wgtFile):    
    #hack to remove anim: namespacing on import
    text = 'anim:'
    data = open(wgtFile).read()
    position = data.find(text)
    if position != -1:
        print("Found at position", position)
        try:
            AlienbrainMaya.checkOutFile(wgtFile)
        except:
            print '***Error: Cannot checkout .wgt file to fix anim: namespacing '
        for line in fileinput.FileInput(wgtFile,inplace=1):
            line = line.replace("anim:","")
            print line,
        try:
            AlienbrainMaya.checkInFile(wgtFile)
        except:
            print '***ERROR: Cannot checkIn .wgt file'
    else:
        print '***Sucess: wgt file is clean!'
    
def attachWgtFile(item, itemPath):
    #import cpBindPose
    import avatarSkin
    #import os
    reload(avatarSkin)
    reload(cpBindPose)   
    
    wgtPath = (itemPath+item+'.wgt')                
     
    if os.path.exists(wgtPath):                   
        cleanWgtFile(wgtPath) 
        if cmds.objExists('Penguin_Avatar'):       
            avatarSkin.skinMeshFromWeightFile(item,wgtPath)
        elif cmds.objExists('anim:Penguin_Avatar'):
            currentFrame = cmds.currentTime(query=True)
            cmds.currentTime(-5, edit=True)
            cpBindPose.setPenguinBind()        
            avatarSkin.skinMeshFromWeightFileNameSpace(item,wgtPath,'anim')
            cmds.currentTime(currentFrame, edit=True)
        else:
            errorPrompt('Please import the penguin rig')
            cmds.error('Please import the penguin rig')
    else:
        cmds.error('%s does not exist! Please get lastest on file from AlienBrain \r. If file doesnt exist on AlienBrain a new wgt file is required.'%wgtPath)

############### Export Functions ####################

def writePenguinItemJsonFile(meshName):
    import shutil
    import cpGetAS3Folder
    
    try:
        AlienbrainMaya.getLatest(itemDataPenguinJSON_CONSTANT)
    except:
        errorPrompt('%s does not exist in Alienbrain'%itemDataPenguinJSON_CONSTANT)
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

def exportTextureFile(meshName):
    import cpGetAS3Folder
    #import os
    import shutil
     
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
          
def exportWgtFile():
    #import cpBindPose
    #import AlienbrainMaya
    import avatarSkin
    reload(avatarSkin)
    
    items=cmds.ls(selection=True, fl=True)    
    if not items:
        cmds.error('Nothing is selected')
    
    subFolder = items[0].split("_")[2]
    wgtPath = (penguinParentFolder_CONSTANT + '/' + subFolder + '/' + items[0] + '.wgt')
    
    if os.path.exists(wgtPath):
        confirmCheckOut = cmds.confirmDialog( title='ConfirmA', message=(wgtPath+' already exists, would you like to overwrite?'), button=['OK','Cancel'])
        if confirmCheckOut == 'OK':
            AlienbrainMaya.checkOutFile(wgtPath)
            currentFrame = cmds.currentTime(query=True)
            cmds.currentTime(-5, edit=True) 
            cpBindPose.setPenguinBind()           
            try:                
                meshSkin = avatarSkin.AvatarSkin(items[0])
                meshSkin.writeWeightsToFile(wgtPath)                             
                print 'exported %s'%wgtPath
            except:
                cmds.confirmDialog( title='ConfirmError', message=('Cannot checkOut weighting file, please manually checkout before proceeding'), button=['OK','Cancel'])
                print('!!!ERROR writing %s. You may need to check out the file form alien brain.? '%wgtPath)
                cmds.error('Check the script editor for details')       
            cmds.currentTime(currentFrame, edit=True)
            confirmCheckIn = cmds.confirmDialog( title='ConfirmB', message=('Exported to:' + wgtPath + '\r Would you like to check the file in?'), button=['OK','Cancel'])
            if confirmCheckIn == 'OK':
                AlienbrainMaya.checkInFile(wgtPath)
            else:
                print '%s remains local.'%wgtPath
        if confirmCheckOut == 'Cancel':
            cmds.warning('Operation Cancelled!')
    else:
        AlienbrainMaya.checkOutFile(wgtPath)
        currentFrame = cmds.currentTime(query=True)
        cmds.currentTime(-5, edit=True) 
        cpBindPose.setPenguinBind()
        try:
            meshSkin = avatarSkin.AvatarSkin(items[0])
            meshSkin.writeWeightsToFile(wgtPath)                             
            print 'exported %s'%wgtPath 
        except:
            cmds.confirmDialog( title='ConfirmError', message=('Cannot checkOut weighting file, please manually checkout the wgt file before proceeding'), button=['OK','Cancel'])
            print('!!!ERROR writing %s. You may need to check out the file form alien brain.? '%wgtPath)
            cmds.error('Check the script editor for details')  
        cmds.currentTime(currentFrame, edit=True)
        cmds.confirmDialog( title='ConfirmB', message=('Exported to:' + wgtPath + '\r Would you like to import file to Alienbrain?'), button=['OK','Cancel'])
        if confirmCheckIn == 'OK':
            AlienbrainMaya.importNew(wgtPath)
        else:
            print '%s remains local.'%wgtPath  

def batchExportMMA():
    #Launch Kristin's tool
    import maya.mel as mel
    try:
        mel.eval("VRP_penguinAnimationExportTool()")
    except:
        cmds.error('failed to launch VRP_penguinAnimationExportTool()')  

def batchExportMMF():  
    import cpGetAS3Folder
    #import stat
    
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
                "-exportTangents=false;"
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
        cmds.error('please load AlpineExporter.mll plugin via plugin manager')
    objects = cmds.ls(sl=True)
    #directory = cmds.fileDialog2(fm=3)    
    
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
        try:
            writePenguinItemJsonFile(each)
            cmds.confirmDialog( title='export', message='Export Complete.', button=['OK'])
        except:                    
            print ''
            
def deselectScrollItems():
    import INreadJSON
    reload(INreadJSON)
    
    #itemNumber = cmds.textField('TF_search', query=True, text=True)           
    outputList = INreadJSON.readJSON((cmds.optionVar( q='jsonMayaToolsSchema')),'mesh')
    
    for ol in outputList[2]:        
        scollList = str(ol+"ScrollList1")        
        cmds.textScrollList(scollList, edit=True, deselectAll=True)
        cmds.frameLayout((ol+"CFrame"), edit=True, cl=True)        
    
def searchItemList():
    import INreadJSON
    reload(INreadJSON)
    
    deselectScrollItems()
    itemNumber = cmds.textField('TF_search', query=True, text=True)           
    outputList = INreadJSON.readJSON((cmds.optionVar( q='jsonMayaToolsSchema')),'mesh')
    check = None
    
    for ol in outputList[2]:        
        scollList = str(ol+"ScrollList1")        
        scrollListItems = cmds.textScrollList(scollList, query=True, allItems=True)
        for slItem in scrollListItems:
            slNumber = slItem.split("_")[1]
            if itemNumber == slNumber:
                cmds.frameLayout((ol+"CFrame"), edit=True, cl=False)
                cmds.textScrollList(scollList, edit=True, selectItem=slItem)
                check = 1
            else:                
                continue
    if not check:
        cmds.warning('item number %s not found!'% itemNumber)            
                
def selectionSync():

    #selectedLines = []
    cmds.select(cl=True)
    selectedLines = cmds.textScrollList('mainScrollList', query=True, si=True)
    for each in selectedLines:
        cmds.select(each, tgl=True)       

def leftToRight(list1, list2):
    import INreadJSON

    outputList = INreadJSON.readJSON((cmds.optionVar( q='jsonMayaToolsSchema')),'mesh')
    meshPath = outputList[4]
    #selectedLines = []
    charType = getCharType()
    selectedLines = cmds.textScrollList(list1, query=True, si=True)
    selectedIndex = cmds.textScrollList(list1, query=True, sii=True)
    folder = list1[:(len(list1)- 11)]
    for each in selectedLines:
        cmds.textScrollList(list1, edit=True, ri=each)
        cmds.namespace(set=":")
        pathName = (meshPath + charType + "/" + 'mesh' + "/" + folder + "/") 
        itemName = (namespace_CONSTANT + each)        
        cmds.file((meshPath + charType + "/" + 'mesh' + "/" + folder + "/" + namespace_CONSTANT + each + ".ma"), i=True, type="mayaAscii")           
        keyFrameState = 0
        if cmds.autoKeyframe(query=True, state=True) == True:
            keyFrameState = 1
            cmds.autoKeyframe(state=False)        
        attachWgtFile(itemName, pathName)
        cmds.textScrollList(list2, edit=True, a=each)
        cmds.textScrollList('mainScrollList', edit=True, a=(namespace_CONSTANT+each))
        if keyFrameState == 1:
            cmds.autoKeyframe(state=True)     

    alphabetize = sorted(cmds.textScrollList(list2, query=True, ai=True))
    cmds.textScrollList(list2, edit=True, ra=True)
    for alpha in alphabetize:
        cmds.textScrollList(list2, edit=True, a=alpha)
    alphabetizeMain = sorted(cmds.textScrollList('mainScrollList', query=True, ai=True))
    cmds.textScrollList('mainScrollList', edit=True, ra=True)
    for alpha in alphabetizeMain:
        cmds.textScrollList('mainScrollList', edit=True, a=alpha)      
    #select next item
    cmds.textScrollList(list1, edit=True, sii=(selectedIndex[0])+1)
    cmds.textScrollList(list1, edit=True, dii=(selectedIndex[0])+1)

def convertToToonShader():
    import alpineRamp
    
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
            cmds.error('Object has no shader!')
            
def convertToPhong():
    objects = cmds.ls(sl=True, fl=True)    
    existingMaterial = (objects[0]+"_mayaMAT")
    if cmds.objExists(existingMaterial):
        cmds.delete(objects[0]+"_mayaMAT")
    
    penguinPhong = cmds.shadingNode('phong', asShader=True, name=(objects[0]+"_mayaMAT"))
    cmds.connectAttr((objects[0]+"_col_FILE")+'.outColor', penguinPhong+'.color')
    cmds.select(objects[0])
    cmds.hyperShade(assign=penguinPhong) 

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
        
def rightToLeft(list1, list2):

    selectedLines = cmds.textScrollList(list2, query=True, si=True)
    if selectedLines:
        for each in selectedLines:
            deleteItemShader(namespace_CONSTANT+each)
            cmds.delete(namespace_CONSTANT+each)        
            cmds.textScrollList('mainScrollList', edit=True, ri=(namespace_CONSTANT+each))
            cmds.textScrollList(list2, edit=True, ri=each)
            cmds.textScrollList(list1, edit=True, a=each)
        alphabetize = sorted(cmds.textScrollList(list1, query=True, ai=True))
        cmds.textScrollList(list1, edit=True, ra=True)
        for alpha in alphabetize:
            cmds.textScrollList(list1, edit=True, a=alpha)
        
def selectAll(list2):
        
    items = cmds.textScrollList(list2, query=True, ai=True)
    if items:
        for each in items:
            cmds.textScrollList(list2, edit=True, si=each)
    
def removeSelectItemsFromMainScrollList():
    
    selectedItems = cmds.textScrollList('mainScrollList', query=True, si=True)
    
    for each in selectedItems:
        if each == 'anim:Penguin_Avatar':
            cmds.textScrollList('mainScrollList', edit=True, ri=each) 
        else:       
            cmds.textScrollList('mainScrollList', edit=True, ri=each)
            cmds.delete(each)
            trnctdItem = each.split(namespace_CONSTANT)[1]
            listed = trnctdItem.split('_')[0]
            cmds.textScrollList(listed+'ScrollList2', edit=True, ri=trnctdItem)
            cmds.textScrollList(listed+'ScrollList1', edit=True, a=trnctdItem)

def refreshList_progressBar(maxA, maxB):
    progressWindow = cmds.window('itemProgressBarz', h=25, w=300, title='Checking Penguin Items')
    #cmds.windowPref(remove=progressWindow)
    cmds.columnLayout()
    cmds.text('TprogressBar', w=200, label = 'Checking all:', align='left')
    cmds.setParent('..')
    cmds.columnLayout()
    cmds.progressBar('itemTypeProgress',maxValue=maxA, width = 300)
    cmds.progressBar('itemProgress',maxValue=maxB, width = 300)
    cmds.setParent('..')
    cmds.showWindow(progressWindow) 

def refreshLists():
    import INreadJSON
    reload(INreadJSON)   
    
    #itemNumber = cmds.textField('TF_search', query=True, text=True)           
    outputList = INreadJSON.readJSON((cmds.optionVar( q='jsonMayaToolsSchema')),'mesh')    
    latestItems = []
    i=0
    
    for ol in outputList[2]:        
        stepSize = (10*i/len(outputList[2]))       
        scollList = str(ol+"ScrollList1")        
        scrollListItems = cmds.textScrollList(scollList, query=True, allItems=True)
        refreshList_progressBar(len(outputList[2]), len(scrollListItems))
        cmds.text('TprogressBar', edit=True, label = ('Checking all %s items...'%ol))
        cmds.progressBar('itemTypeProgress', e=True, progress=stepSize)          
        
        for slItem in scrollListItems:           
            subFolder = slItem.split("_")[0]        
            directory = (penguinParentFolder_CONSTANT + '/' + subFolder + '/' + namespace_CONSTANT + slItem + '.ma')
            cmds.progressBar('itemProgress', e=True, step=1, status=slItem)
            #**removed from Alienbrain
            #if AlienbrainMaya.fileCompare(directory) == False:              
            latestItems.append(slItem)
            AlienbrainMaya.getLatest(directory)
               
        cmds.deleteUI('itemProgressBarz', window=True)
        i+=1 
     
def populateMain():
    #import maya.cmds as cmds
    import INreadJSON
    
    #charType = getCharType()
    outputList = INreadJSON.readJSON((cmds.optionVar( q='jsonMayaToolsSchema')),'mesh')
    baseMeshes = outputList[3]
    cmds.textScrollList('mainScrollList', edit=True, ra=True)
    for mesh in baseMeshes:        
        cmds.textScrollList('mainScrollList', edit=True, a=mesh)   
        
def populateLists():

    import INreadJSON
    
    #charType = getCharType()
    outputList = INreadJSON.readJSON((cmds.optionVar( q='jsonMayaToolsSchema')),'mesh')
    piecesParts = outputList[2]
    meshPath = outputList[4]
    for chunk in piecesParts:
        cmds.textScrollList((chunk + 'ScrollList1'), edit=True, ra=True)
        cmds.textScrollList((chunk + 'ScrollList2'), edit=True, ra=True)
        
        partsMa = cmds.getFileList(folder=(meshPath + "/" + 'penguin' + "/" + 'mesh' + "/" + chunk + "/"), filespec="*.ma")

        if partsMa != None:
            for piece in partsMa:
                piece = piece[:-3]
                truncPiece = piece.split("_")
                if not truncPiece[len(truncPiece)-1] == 'rig':
                    fullName = (truncPiece[len(truncPiece)-3] +'_' + truncPiece[len(truncPiece)-2] + '_' + truncPiece[len(truncPiece)-1])
                    cmds.textScrollList((chunk+"ScrollList1"), edit=True, a=fullName)                
        else:
            continue    

def addPenguinMeshToTheList():
    if cmds.objExists('anim:Penguin_Avatar'):
        cmds.textScrollList('mainScrollList', edit=True, a=('anim:Penguin_Avatar'))     
    else:
        cmds.error('anim:Penguin_Avatar does not exist in scene!')

def importPenguinRig():
    
    if os.path.exists(penguinRig_CONSTANT):
        AlienbrainMaya.getLatest(penguinRig_CONSTANT, showDialog=1)
    else:
        try:
            AlienbrainMaya.getLatest(penguinRig_CONSTANT, showDialog=1)   
        except:
            cmds.error('%s does not exist on AlienBrain'%penguinRig_CONSTANT)
                        
    cmds.file(penguinRig_CONSTANT, r=True, namespace='anim')
                
def avatarTool():

    #import maya.mel as mel
    #import maya.cmds as cmds
    import INreadJSON
    reload(INreadJSON)
    
    jsonFileCheck()
    #mel.eval('performNewScene 0')
    if (cmds.window('iavWindow', query=True, exists=True)):
        cmds.deleteUI('iavWindow', window=True)
        
    cmds.window('iavWindow', title='Avatar Tool', mb=True)
    
    cmds.menu('iavWindowFileMenu', label='File', tearOff=False, parent='iavWindow')    
    cmds.menuItem(label='Refresh Tool', parent='iavWindowFileMenu', command='avatarTool.avatarTool()' )
    cmds.menuItem(divider=True)
    cmds.menuItem( label='Get Latest Items', parent='iavWindowFileMenu', command='avatarTool.refreshLists()' )
    cmds.menuItem( divider=True)
    cmds.menuItem( label='Export MMF', parent='iavWindowFileMenu', command='avatarTool.batchExportMMF()' )
    cmds.menuItem( label='Export MMA', parent='iavWindowFileMenu', command='avatarTool.batchExportMMA()' )
    cmds.menuItem( label='Export WGT', parent='iavWindowFileMenu', command='avatarTool.exportWgtFile()' )
    
    cmds.menu('iavWindowAvatarMenu', label='Avatar', tearOff=False, parent='iavWindow')    
    #cmds.menuItem( label='Import Penguin Rig', c='import maya.cmds as cmds; cmds.file("Z:/pim/Maya/rig/penguin/Penguin_Rig_a.mb", open=True, force=True)', parent='iavWindowAvatarMenu' )
    cmds.menuItem( label='Import Penguin Rig', c='avatarTool.importPenguinRig()', parent='iavWindowAvatarMenu' )
    cmds.menuItem( label='Import Puffle Rig', c='', enable=False, parent='iavWindowAvatarMenu' )
    
    cmds.menu('iavWindowRenderMenu', label='Render', tearOff=False, parent='iavWindow')    
    cmds.menuItem( label='Make Icon', enable=False, parent='iavWindowRenderMenu' )
    cmds.menuItem( label='Convert shader to Toon Ramp', parent='iavWindowRenderMenu', command='avatarTool.convertToToonShader()')
    cmds.menuItem( label='Convert shader to Phong', enable=True, parent='iavWindowRenderMenu', command='avatarTool.convertToPhong()' )
    cmds.menuItem( label='', parent='iavWindowRenderMenu' )
    
    cmds.menu('iavWindowHelpMenu', label='Help', tearOff=False, parent='iavWindow')    
    cmds.menuItem( label='Avatar Tool Help', enable=False, parent='iavWindowHelpMenu' )
    cmds.menuItem( label='About Avatar Tool', enable=False, parent='iavWindowHelpMenu' )
    
    cmds.columnLayout('topColumn')
    cmds.rowLayout(numberOfColumns=2)
    cmds.setParent('topColumn')
    cmds.rowColumnLayout(nc=2, cw=[(1,315),(2,105)])
    cmds.textScrollList('mainScrollList', h=120, ams=True, sc='avatarTool.selectionSync()')
    cmds.rowColumnLayout(nr=10)
    cmds.button(label='Add Avatar', command='avatarTool.addPenguinMeshToTheList()')
    cmds.button(label='Hide All', w=104, c='avatarTool.showAndHide("hideAll")')
    cmds.button(label='Hide Selected', w=104, c='avatarTool.showAndHide("hideSelected")')
    cmds.button(label='Show All', w=104, c='avatarTool.showAndHide("showAll")')
    cmds.button(label='Show Selected', w=104, c='avatarTool.showAndHide("showSelected")')
    cmds.button(label='Remove Selected', w=104, c='avatarTool.removeSelectItemsFromMainScrollList()')
    cmds.setParent('topColumn')
    
    outputList = INreadJSON.readJSON((cmds.optionVar( q='jsonMayaToolsSchema')),'mesh')
    weightedList = outputList[0]
    #parentedList = outputList[1]
    
    cmds.rowColumnLayout(nc=2,cw=[(1,225),(2,85)])
    cmds.textField('TF_search', w=200, ec='avatarTool.searchItemList()')
    cmds.button(label='Search', command='avatarTool.searchItemList()')
    cmds.setParent('..')
    
    cmds.formLayout('mainMeshForm')
    tabsVar = cmds.tabLayout('mainMeshTabs', imw=5, imh=5)
    cmds.formLayout('mainMeshForm', edit=True, af=[(tabsVar, 'top', 0),(tabsVar, 'left', 0),(tabsVar, 'bottom', 0),(tabsVar, 'right', 0)])
        
    cmds.rowColumnLayout('Penguin_Items', parent='mainMeshTabs')
    cmds.rowColumnLayout(nc=5, cw=[(1,60), (2,60), (3,180), (4,60), (5,60)])
    cmds.text(label='')
    cmds.text(label='AVAILABLE:')
    cmds.text(label='')
    cmds.text(label='LOADED:')
    cmds.text(label='')
    cmds.setParent('Penguin_Items')
    for eachPart in weightedList:        
        scrollList1 = (eachPart + "ScrollList1")
        scrollList2 = (eachPart + "ScrollList2")
        cmds.frameLayout((eachPart + "CFrame"), label=eachPart, cll=1, cl=1, w=420, cc= "import maya.cmds as cmds; cmds.window('iavWindow', edit=True, h=334)")
        cmds.rowColumnLayout(("rc" + eachPart), nc=5, cw=[(1,180),(2,10),(3,40),(4,10),(5,180)])
        cmds.textScrollList((eachPart + "ScrollList1"), h=100, ams=True)
        cmds.text(label='')
        cmds.rowColumnLayout(nr=5, rh=[(1,10),(2,30),(3,20),(4,30),(5,10)])
        cmds.text(label='')
        cmds.button(('add' + eachPart), label='-->', w=39, c=("list1 = (\"" + scrollList1 + "\"); list2 = (\"" + scrollList2 + "\"); avatarTool.leftToRight(list1, list2);"))
        cmds.text(label='')
        cmds.button(('remove' + eachPart), label='<--', w=39, c=("list1 = (\"" + scrollList1 + "\"); list2 = (\"" + scrollList2 + "\"); avatarTool.rightToLeft(list1, list2);"))        
        cmds.text(label='')
        cmds.setParent('rc' + eachPart)
        cmds.text(label='')
        cmds.textScrollList((eachPart+"ScrollList2"), h=100, ams=True)
        cmds.setParent(eachPart + 'CFrame')
        cmds.rowColumnLayout(nc=5, cw=[(1,60),(2,60),(3,180),(4,60),(5,60)])
        cmds.text(label='')    
        cmds.button(label="Select All", c=("list2 = (\"" + scrollList1 + "\"); avatarTool.selectAll(list2);"))
        cmds.text(label='')    
        cmds.button(label="Remove All", c=("list1 = (\"" + scrollList1 + "\"); list2 = (\"" + scrollList2 + "\"); avatarTool.selectAll(list2); avatarTool.rightToLeft(list1, list2);"))        
        cmds.text(label='')            
        cmds.setParent(eachPart + 'CFrame')        
        cmds.text(label='')    
        cmds.setParent('Penguin_Items')

    cmds.showWindow('iavWindow')
    #cmds.window('iavWindow', edit=True, topLeftCorner=(100,0))
    cmds.window('iavWindow', edit=True, w=420, h=334)
    cmds.windowPref('iavWindow', exists=True )
    cmds.windowPref('iavWindow', query=True, topLeftCorner=True )
    cmds.windowPref('iavWindow', query=True, widthHeight=True )
    populateMain()
    populateLists()  
    cmds.windowPref( 'iavWindow', remove=True )
#avatarTool()  