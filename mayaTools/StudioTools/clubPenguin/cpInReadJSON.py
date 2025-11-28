def readJSON(filePath, mode):

    import json
        
    slots = []
    partsList = []
    outputList = []
    jointedList = []
    weightedList = []
    jointList = []
    hideList = []
    parentedList = []
    totalList = []
    characterList = []
    
    json_data=open(filePath)
    data = json.load(json_data)
    json_data.close()
    meshPath = data["srcMeshFolder"]
    texturePath = data["srcTextureFolder"]
    textureSheets = data["textures"]
    outputList.append(texturePath)
    for each in data["characters"]:
        character = each["name"]
        characterList.append(character)
    for each in textureSheets:
        folderList = []
        layerXlist = []
        layerYlist = []
        layerXmaxList = []
        layerYmaxList = []
        folder = 'start'
        dimensions = ((textureSheets[0]["width"]), (textureSheets[0]["height"]))
        slots = each['slots']
        if mode == 'texture': 
            for slot in slots:
                partsList.append('0')
                folder = slot['textureFolder']
                folder = folder[1:-1]
                layerIndex = slot['index']
                minX = slot['x']
                minY = slot['y']
                maxX = slot['maxX']
                maxY = slot['maxY']
                slotName = slot['slotName']
                partsList[layerIndex] = ( slotName, folder, (minX, minY, maxX, maxY))
            outputList.append(partsList)
            outputList.append(characterList)
            outputList.append(dimensions)
        if mode == 'mesh':
            for slot in slots:
                if 'meshesToHide' in slot:
                    hideMeshesList = slot['meshesToHide']
                    for each in hideMeshesList:
                        hideList.append(each)
                if 'meshFolder' in slot:
                    folder = slot['textureFolder']
                    folder = folder[1:-1]
                    if 'attachJoint' in slot:
                        jointedList.append(folder)
                        joint = slot['attachJoint']
                        jointList.append(joint)
                        totalList.append(folder)
                    else:
                        weightedList.append(folder)
                        totalList.append(folder)

            wholeList = set(totalList)
            weightedSetList = set(weightedList)
            baseList = set(hideList)
            parentedList = dict(zip(jointedList, jointList))
            print "this is parentedList: "%parentedList
            outputList = [ weightedSetList, parentedList, wholeList, baseList, meshPath, texturePath ]
    
    return outputList