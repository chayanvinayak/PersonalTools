## cpAnimationExport written by Kristin Weeks 9-12
## exports Penguin and Puffle animations and maintains animation JSON files

import json
import os
import sys
import maya.mel as mel
import maya.cmds as cmds
import AlienbrainMaya

def editAnimJSON(characterType):    

    sceneName = cmds.file(query = True, sn = True)     
    nameKey = str(cmds.textField('animNameField', query=True, text=True))
    startFrame = str(cmds.intField('animStart', query = True, value=True))
    endFrame = str(cmds.intField('animEnd', query = True, value=True)) 
    frameSkip = str(cmds.intField('frameSkip', query = True, value=True))
    looping = cmds.checkBox('loopCheck', query=True, value=True)
    faceCamera = cmds.checkBox('facingCheck', query=True, value=True)
    if looping == 1:
        looping = "1"
    else:
        looping = "0"
    if faceCamera:
        faceCamera = "90"
    else:
        faceCamera = "0"
    animURL = cmds.textFieldButtonGrp('URLField', query=True, text=True)
    animFileName=animURL.split('/')[-1]# LB :modify "animationURL" json value to be filename not path.
    duration = durationMath()
    filePath = "Z:/pim/build/3d/data/"
    
    if characterType == "Penguin":
        characterData = "animDataPenguin.json"
    elif characterType == "Puffle":
        characterData = "animDataPuffle.json"
    else:
        print "This tool is currently only for Penguin and Puffle animation export."
        sys.exit()    
    if not os.path.exists((filePath + characterData)):
        print "FILE DOESNT EXIST"
        data ={ nameKey : {"animationURL": animFileName,"duration": duration ,"faceDegreesAtStart": faceCamera ,"animationMode": looping ,"sceneName": sceneName ,"startFrame": startFrame,"endFrame": endFrame,"frameSkip": frameSkip}}
        with open((filePath + characterData), mode='w') as f:
            json.dump(data, f)
            f.close()    
    else:
        print "FILE EXISTS"
        AlienbrainMaya.checkOutFile((filePath + characterData), comment= "Automated check-out from PIM Animation Export Tool")
        with open((filePath + characterData), mode='r') as f:
            data = json.load(f)
            f.close()        
        data[nameKey] = {"animationURL": animFileName,"duration": duration ,"faceDegreesAtStart": str(faceCamera) ,"animationMode": looping ,"sceneName": sceneName ,"startFrame": startFrame,"endFrame": endFrame,"frameSkip": frameSkip}
        with open((filePath + characterData), mode='w') as f:
            json.dump(data, f)
            f.close()
    AlienbrainMaya.checkInFile((filePath + characterData), comment= "Automated check-in from PIM Animation Export Tool") 
    
def durationMath():
    ##work out the anim length in milliseconds  
    startFrame = cmds.intField('animStart', query = True, value=True)
    endFrame = cmds.intField('animEnd', query = True, value=True) 
    frameRange = (endFrame - startFrame)
    fps = cmds.currentUnit(query=True, time=True)
    if fps == 'ntsc':
        duration = (frameRange * 33.3)
    elif fps == 'film':
        duration = (frameRange * 41.708)
    else:
        print "Frame rate must be 24 or 30fps."
        sys.exit()
    return str(duration)
    
def defaultNameKey():
    ##build a default NameKey from the Scene Name  
    pathName = cmds.file(query=True, sn=True)
    if pathName == '':
        return    
    sceneName = (os.path.basename(pathName).split('.')[0])
    nameSplit = sceneName.split('_')
    if len(nameSplit)== 5:
        nameKey = nameSplit[1] + nameSplit[2] + nameSplit[4]
    elif len(nameSplit)== 6:
        nameKey = nameSplit[1] + nameSplit[2] + nameSplit[4] + nameSplit[5]
    else:
        print "This scene file is not named correctly."
        sys.exit()
    cmds.textField('animNameField', edit=True, text=nameKey)
          
def defaultExportLocation():
    ##figure out from scene name if it's a Puffle or a Penguin
    pathName = cmds.file(query=True, sn=True)
    if pathName == '':
        return   
    sceneName = (os.path.basename(pathName).split('.')[0])
    character = sceneName.split('_')[0]
    exportPath = ("3d/avatars/" + character.lower() + "/animation/" + sceneName + ".mma")
    cmds.textFieldButtonGrp('URLField', edit=True, text = exportPath)
    
def animURLbrowse():
    inputDir = cmds.fileDialog2(dir="Z:/pim/build/3d/", fm=2)
    pathDir = str(inputDir[0])
    pathName = cmds.file(query=True, sn=True)
    if pathName == '':
        return    
    shortSceneName = (os.path.basename(pathName).split('.')[0])
    cmds.textFieldButtonGrp('URLField', edit=True, text=(shortSceneName + ".mma")) 
 
def animMayaBrowse():
    animMaya = cmds.fileDialog2(dir="Z:/pim/Maya/avatars", fm=4)
    cmds.file(animMaya, open=True, force=True)
    defaultNameKey()
    defaultFrameRange()
    defaultExportLocation()
    
def removeAnimJSON():
    ## loop through them and remove them from the JSON
    characterCheck = cmds.radioButtonGrp('aeRadio', query=True, sl=True)
    if characterCheck == 1:
        characterData = "Z:/pim/build/3d/data/animDataPenguin.json"
    else:
        characterData = "Z:/pim/build/3d/data/animDataPuffle.json" 
    selectedAnims = cmds.textScrollList('animJSONlist', query=True, si=True)
    if selectedAnims == None:
        print "Select Animations from the Scroll List"
        sys.exit()
    removeList = []
    for each in selectedAnims:
        sceneName = (each.split('.')[0])
        nameSplit = sceneName.split('_')
        if len(nameSplit)== 5:
            nameKey = nameSplit[1] + nameSplit[2] + nameSplit[4]
        else:
            nameKey = nameSplit[1] + nameSplit[2] + nameSplit[4] + nameSplit[5]
        removeList.append(nameKey)
        cmds.textScrollList('animJSONlist', edit=True, ri= each)      
    AlienbrainMaya.checkOutFile(characterData, comment= "Automated check-out from PIM Animation Export Tool")
    with open(characterData, mode='r') as f:
        data = json.load(f)
        f.close()
    for eachKey in removeList:
        del data[eachKey]
    with open(characterData, mode='w') as f:
        json.dump(data, f)
        f.close() 
    AlienbrainMaya.checkInFile(characterData, comment= "Automated check-in from PIM Animation Export Tool")        
            
def removeSingleAnim(characterType):
    if characterType == "Penguin":
        characterData = "Z:/pim/build/3d/data/animDataPenguin.json"
    else:
        characterData = "Z:/pim/build/3d/data/animDataPuffle.json" 
    animURL = cmds.textFieldButtonGrp('URLField', query=True, text=True)
    with open(characterData, mode='r') as f:
        data = json.load(f)
        f.close()  
    for eachKeyName in data.keys():
        if data[eachKeyName]["animationURL"] == animURL:         
            AlienbrainMaya.checkOutFile(characterData, comment= "Automated check-out from PIM Animation Export Tool")
            del data[eachKeyName]
            with open(characterData, mode='w') as f:
                json.dump(data, f)
                f.close() 
            AlienbrainMaya.checkInFile(characterData, comment= "Automated check-in from PIM Animation Export Tool")    
            
def exportSingleCheck():
    nameKey = cmds.textField('animNameField', query=True, text=True)
    animURL = cmds.textFieldButtonGrp('URLField', query=True, text=True)
    sceneName = os.path.basename(cmds.file(query = True, sn = True)) 
    splitName = sceneName.split('_')
    if splitName[0] == "Penguin":
        characterData = "Z:/pim/build/3d/data/animDataPenguin.json"
        characterType = splitName[0]
    elif splitName[0] == "Puffle":
        characterData = "Z:/pim/build/3d/data/animDataPuffle.json"
        characterType = splitName[0]
    else:
        print "This tool is currently only for Penguin and Puffle animation export."
        sys.exit()
    if cmds.checkBox('publishCheck', query=True, value=True) == 0:
        exportSingleAnim(characterType)
        return
    if nameKey == '':
        print "This animation cannot be exported without a name."
    else: 
        if os.path.exists(characterData):
            with open(characterData, mode='r') as f:
                data = json.load(f)
                f.close()
            if nameKey in data:
                print "found " + nameKey
                mel.eval('nameKeyWarningWindow(("' + characterType + '"), "nameKey");')
            else:
                URLfound = 0
                for eachKeyName in data.keys():
                    if data[eachKeyName]["animationURL"] == animURL:
                        mel.eval('nameKeyWarningWindow(("' + characterType + '"), "animationURL");')
                        URLfound = 1
                    else:
                        continue
                if URLfound == 1:
                    return
                else:
                    exportSingleAnim(characterType)
        else:
            exportSingleAnim(characterType)
       
def changePublishValue():
    checkValue = cmds.checkBox('publishCheck', query=True, value=True)
    if checkValue == 0:
        cmds.textFieldButtonGrp('URLField', edit=True, text='', editable=1, enable=1)
    else:
        cmds.textFieldButtonGrp('URLField', edit=True, text='', editable=0, enable=0)
        defaultExportLocation()
            
def exportSingleAnim(characterType):
    nameKey = cmds.textField('animNameField', query=True, text=True)
    animURL = cmds.textFieldButtonGrp('URLField', query=True, text=True)
    startFrame = str(cmds.intField('animStart', query = True, value=True))
    endFrame = str(cmds.intField('animEnd', query = True, value=True)) 
    frameSkip = str(cmds.intField('frameSkip', query = True, value=True))    
       
    if cmds.checkBox('publishCheck', query=True, value=True) == 1: 
        AlienbrainMaya.checkOutFile(("Z:/pim/build/" + animURL), comment= "Automated check-out from PIM Animation Export Tool")    
        cmds.file (("Z:/pim/build/" + animURL), force = True, type = "Alpine Animation", pr = True, ea = True, options = ("-exportSkeleton=false;-exportSkinningData=false;-jointPrefix=def_;-hardpointPrefix=hpj_;-skeletonSegment=;-exportLODs=false;-exportBlendShapes=true;-onlySkinnedGeometry=false;-mergeMeshes=false;-genBumpSpec=false;-useDebugTextures=false;-mergeBlendShapeTargets=true;-exportNormals=true;-exportTangents=true;-exportBinormals=false;-exportColors=false;-encodeNormals=2;-encodeTangents=2;-encodeBinormals=2;-encodeUVs=2;-encodeColors=2;-encodeWeights=2;-tolerance=0.001;-tempDirectory=C:/Temp/;-png2atfPath=Z:/Art_Tools/bin/png2atf.exe;-frameSkip=" + frameSkip + ";-startFrame=" + startFrame + ";-endFrame=" + endFrame + ";-exportingScale=2;-textureCompression=1;")) 
        AlienbrainMaya.checkInFile(("Z:/pim/build/" + animURL), comment= "Automated check-in from PIM Animation Export Tool")  
        editAnimJSON(characterType)
        populateAnimList()
    else:
        cmds.file ((animURL), force = True, type = "Alpine Animation", pr = True, ea = True, options = ("-exportSkeleton=false;-exportSkinningData=false;-jointPrefix=def_;-hardpointPrefix=hpj_;-skeletonSegment=;-exportLODs=false;-exportBlendShapes=true;-onlySkinnedGeometry=false;-mergeMeshes=false;-genBumpSpec=false;-useDebugTextures=false;-mergeBlendShapeTargets=true;-exportNormals=true;-exportTangents=true;-exportBinormals=false;-exportColors=false;-encodeNormals=2;-encodeTangents=2;-encodeBinormals=2;-encodeUVs=2;-encodeColors=2;-encodeWeights=2;-tolerance=0.001;-tempDirectory=C:/Temp/;-png2atfPath=Z:/Art_Tools/bin/png2atf.exe;-frameSkip=" + frameSkip + ";-startFrame=" + startFrame + ";-endFrame=" + endFrame + ";-exportingScale=2;-textureCompression=1;")) 
 
def batchExportFromJSON():
    selectedAnims = cmds.textScrollList('animJSONlist', query=True, si=True)
    if selectedAnims == None:
        print "Select Animations from the Scroll List"
        sys.exit()
    characterCheck = cmds.radioButtonGrp('aeRadio', query=True, sl=True)
    if characterCheck == 1:
        characterData = "Z:/pim/build/3d/data/animDataPenguin.json"
    else:
        characterData = "Z:/pim/build/3d/data/animDataPuffle.json"     
    with open(characterData, mode='r') as f:
        data = json.load(f)
        f.close()  
    animsToBatch = []
    for eachAnim in selectedAnims:
        animName = eachAnim.split('.')[0]
        nameSplit = animName.split('_')
        if len(nameSplit)== 5:
            nameKey = nameSplit[1] + nameSplit[2] + nameSplit[4]
        else:
            nameKey = nameSplit[1] + nameSplit[2] + nameSplit[4] + nameSplit[5]
        startFrame = data[nameKey]['startFrame']
        endFrame = data[nameKey]['endFrame'] 
        frameSkip = data[nameKey]['frameSkip']
        sceneName = data[nameKey]['sceneName']
        exportLoc = data[nameKey]['animationURL']       
        openFileName = cmds.file(query = True, sn = True)       
        if openFileName != sceneName:
            if cmds.file(sceneName, query=True, exists=True):
                cmds.file(sceneName, force = True, open = True)
            else:
                print sceneName + " does not exist."
                continue
        cmds.playbackOptions( min = 1, max = ( int(endFrame) + 5) )
        AlienbrainMaya.checkOutFile(("Z:/pim/build/" + exportLoc), comment= "Automated check-out from PIM Animation Export Tool")
        cmds.file (("Z:/pim/build/" + exportLoc), force = True, type = "Alpine Animation", pr = True, ea = True, options = ("-exportSkeleton=false;-exportSkinningData=false;-jointPrefix=def_;-hardpointPrefix=hpj_;-skeletonSegment=;-exportLODs=false;-exportBlendShapes=true;-onlySkinnedGeometry=false;-mergeMeshes=false;-genBumpSpec=false;-useDebugTextures=false;-mergeBlendShapeTargets=true;-exportNormals=true;-exportTangents=true;-exportBinormals=false;-exportColors=false;-encodeNormals=2;-encodeTangents=2;-encodeBinormals=2;-encodeUVs=2;-encodeColors=2;-encodeWeights=2;-tolerance=0.001;-tempDirectory=C:/Temp/;-png2atfPath=Z:/Art_Tools/bin/png2atf.exe;-frameSkip=" + frameSkip + ";-startFrame=" + startFrame + ";-endFrame=" + endFrame + ";-exportingScale=2;-textureCompression=1;")) 
        AlienbrainMaya.checkInFile(("Z:/pim/build/" + exportLoc), comment= "Automated check-in from PIM Animation Export Tool") 
 
def getLatestJSON():
    import AlienbrainMaya
    reload(AlienbrainMaya)
    AlienbrainMaya.getLatest('Z:/pim/build/3d/data/animDataPenguin.json')
    AlienbrainMaya.getLatest('Z:/pim/build/3d/data/animDataPuffle.json')
 
def populateAnimList():
    animListPop = []
    cmds.textScrollList('animJSONlist', edit=True, ra=True)
    characterCheck = cmds.radioButtonGrp('aeRadio', query=True, sl=True)
    if characterCheck == 1:
        characterData = "Z:/pim/build/3d/data/animDataPenguin.json"
        if not os.path.exists(characterData):
            print "No JSON file is written for Penguins, yet."
            sys.exit()
    else:
        characterData = "Z:/pim/build/3d/data/animDataPuffle.json"  
        if not os.path.exists(characterData):
            print "No JSON file is written for Puffles, yet."
            sys.exit()        
    with open(characterData, mode='r') as f:
        data = json.load(f)
        f.close()
    for eachKey in data:
        scenePath = data[eachKey]["animationURL"]
        mmaName = scenePath.split('/')[-1]
        animListPop.append(mmaName)
    cmds.textScrollList('animJSONlist', edit=True, append = animListPop)
    
def defaultFrameRange():
    startFrame = cmds.playbackOptions(query= True, min=True)
    endFrame = cmds.playbackOptions(query=True, max=True)
    cmds.intField('animStart', edit = True, value=startFrame)   
    cmds.intField('animEnd', edit = True, value=endFrame)  
    
def batchEditValues():
    selectedAnims = cmds.textScrollList('animJSONlist', query=True, si=True)
    if selectedAnims == None:
        print "Select Animations from the Scroll List"
        sys.exit()
    characterCheck = cmds.radioButtonGrp('aeRadio', query=True, sl=True)
    if characterCheck == 1:
        characterData = "Z:/pim/build/3d/data/animDataPenguin.json"
    else:
        characterData = "Z:/pim/build/3d/data/animDataPuffle.json"  
    AlienbrainMaya.checkOutFile((characterData), comment= "Automated check-out from PIM Animation Export Tool")        
    with open(characterData, mode='r') as f:
        data = json.load(f)
        f.close()  
    for eachAnim in selectedAnims:
        animName = eachAnim.split('.')[0]
        nameSplit = animName.split('_')
        if len(nameSplit)== 5:
            nameKey = nameSplit[1] + nameSplit[2] + nameSplit[4]
        else:
            nameKey = nameSplit[1] + nameSplit[2] + nameSplit[4] + nameSplit[5]
        looping = cmds.checkBox('loopCheck', query=True, value=True)
        faceCamera = cmds.checkBox('facingCheck', query=True, value=True)
        frameSkip = str(cmds.intField('frameSkip', query = True, value=True))
        if looping == 1:
            looping = "1"
        else:
            looping = "0"
        if faceCamera:
            faceCamera = "90"
        else:
            faceCamera = "0"               
        data[nameKey]["animationMode"] = looping
        data[nameKey]["faceDegreesAtStart"] = faceCamera 
        data[nameKey]["frameSkip"] = frameSkip
        
    with open((characterData), mode='w') as f:
        json.dump(data, f)
        f.close()
    AlienbrainMaya.checkInFile((characterData), comment= "Automated check-in from PIM Animation Export Tool")            
                
def selectAllAnims():
    allAnims = (cmds.textScrollList('animJSONlist', query=True, ai=True))
    if allAnims != None:
        for each in allAnims:
            cmds.textScrollList('animJSONlist', edit=True, si=each)
    else:
        print "There are no animations to select."