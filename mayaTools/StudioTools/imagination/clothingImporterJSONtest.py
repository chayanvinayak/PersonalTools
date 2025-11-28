import maya.cmds as cmds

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
    import maya.cmds as cmds
    
    if cmds.optionVar( exists='jsonMayaToolsSchema'):
        jsonSchemaToRead = cmds.optionVar( q='jsonMayaToolsSchema')
    else:
        jsonSchemaList = cmds.fileDialog2( fm=4, cap= "JSON Schema to Read", okc="Use this file")
        jsonSchemaToRead = jsonSchemaList[0]
        cmds.optionVar( sv=('jsonMayaToolsSchema', jsonSchemaToRead))
    return jsonSchemaToRead

def getCharType():

    import maya.cmds as cmds
    
    charQuery = cmds.textFieldButtonGrp('rigField', query=True, text=True)
    if not charQuery:
        charType = 'female'
    else:
        charPath = charQuery.split('/')
        charFile = charPath[(len(charPath) -1)]
        fileSplit = charFile.split('_')
        charType = fileSplit[0]
    return charType
        
def showAndHide(mode):

    import maya.mel as mel
    everything = []
    everything = cmds.textScrollList('mainScrollList', query=True, ai=True)
    selectedLines = []
    selectedLines = cmds.textScrollList('mainScrollList', query=True, si=True)
    if mode == "hideAll":
        for each in everything:
            if each.endswith("<"):
                each = each[:-1]
            cmds.select(each, r=True)
            mel.eval("HideSelectedObjects")
    if mode == "showAll":
        for each in everything:
            if each.endswith("<"):
                each = each[:-1]
            cmds.select(each, r=True)
            mel.eval("ShowSelectedObjects")
    if mode == "hideSelected":
        for each in selectedLines:
            if each.endswith("<"):
                each = each[:-1]
            cmds.select(each, r=True)
            mel.eval("HideSelectedObjects")
    if mode == "showSelected":
        for each in selectedLines:
            if each.endswith("<"):
                each = each[:-1]
            cmds.select(each, r=True)
            mel.eval("ShowSelectedObjects")
        
def selectionSync():

    selectedLines = []
    cmds.select(cl=True)
    selectedLines = cmds.textScrollList('mainScrollList', query=True, si=True)
    for each in selectedLines:
        if each.endswith("<"):
            each = each[:-1]
        cmds.select(each, tgl=True)
        
def leftToRight(list1, list2):
    import INreadJSON
    
    low =0
    outputList = INreadJSON.readJSON((cmds.optionVar( q='jsonMayaToolsSchema')),'mesh')
    meshPath = outputList[4]
    selectedLines = []
    charType = getCharType()
    selectedLines = cmds.textScrollList(list1, query=True, si=True)
    folder = list1[:(len(list1)- 11)]
    for each in selectedLines:
        cmds.textScrollList(list1, edit=True, ri=each)
        if each.endswith("<"):
            each = each[:-1]
            low = 1
            cmds.namespace(set=":")
            cmds.file((meshPath +"/" + charType + "/model/low/" + folder + "/" + each + ".ma"), i=True, type="mayaAscii")
        else:
            cmds.namespace(set=":")
            cmds.file((meshPath +"/" + charType + "/model/" + folder + "/" + each + ".ma"), i=True, type="mayaAscii")
        if low == 1:
            each = ( each + "<")
        cmds.textScrollList(list2, edit=True, a=each)
        cmds.textScrollList('mainScrollList', edit=True, a=each)
        low = 0
    alphabetize = sorted(cmds.textScrollList(list2, query=True, ai=True))
    cmds.textScrollList(list2, edit=True, ra=True)
    for alpha in alphabetize:
        cmds.textScrollList(list2, edit=True, a=alpha)
    alphabetizeMain = sorted(cmds.textScrollList('mainScrollList', query=True, ai=True))
    cmds.textScrollList('mainScrollList', edit=True, ra=True)
    for alpha in alphabetizeMain:
        cmds.textScrollList('mainScrollList', edit=True, a=alpha)    
        
def rightToLeft(list1, list2):

    selectedLines = []
    selectedLines = cmds.textScrollList(list2, query=True, si=True)
    for each in selectedLines:
        if each.endswith("<"):
            eachObj = each[:-1]
            cmds.delete(eachObj)
        else:
            cmds.delete(each)
        cmds.textScrollList('mainScrollList', edit=True, ri=each)
        cmds.textScrollList(list2, edit=True, ri=each)
        cmds.textScrollList(list1, edit=True, a=each)
    alphabetize = sorted(cmds.textScrollList(list1, query=True, ai=True))
    cmds.textScrollList(list1, edit=True, ra=True)
    for alpha in alphabetize:
        cmds.textScrollList(list1, edit=True, a=alpha)
        
def selectAll(list2):

    items = cmds.textScrollList(list2, query=True, ai=True)
    for each in items:
        cmds.textScrollList(list2, edit=True, si=each)

def populateMain():

    import maya.cmds as cmds
    import INreadJSON
    
    charType = getCharType()
    outputList = INreadJSON.readJSON((cmds.optionVar( q='jsonMayaToolsSchema')),'mesh')
    baseMeshes = outputList[3]
    cmds.textScrollList('mainScrollList', edit=True, ra=True)
    for mesh in baseMeshes:
        cmds.textScrollList('mainScrollList', edit=True, a=mesh)
        
def populateLists():

    import INreadJSON
    
    charType = getCharType()
    outputList = INreadJSON.readJSON((cmds.optionVar( q='jsonMayaToolsSchema')),'mesh')
    piecesParts = outputList[2]
    meshPath = outputList[4]
    for chunk in piecesParts:
        cmds.textScrollList((chunk + 'ScrollList1'), edit=True, ra=True)
        cmds.textScrollList((chunk + 'ScrollList2'), edit=True, ra=True)
        partsMa = cmds.getFileList(folder=(meshPath +"/" + charType + "/model/" + chunk + "/"), filespec="*.ma")
        partsLowMa = cmds.getFileList(folder=(meshPath +"/" + charType + "/model/low/" + chunk + "/"), filespec="*.ma")
        if partsMa != None:
            for piece in partsMa:
                piece = piece[:-3]
                cmds.textScrollList((chunk+"ScrollList1"), edit=True, a=piece)
        if partsLowMa != None:
            for lowPiece in partsLowMa:
                lowPiece = lowPiece[:-3]
                cmds.textScrollList((chunk+"ScrollList1"), edit=True, a=(lowPiece + "<"))
        else:
            continue

def animatorAttach():

    import INreadJSON
    import maya.cmds as cmds
    import os
    import sys
    
    charType = getCharType()
    outputList = INreadJSON.readJSON((cmds.optionVar( q='jsonMayaToolsSchema')),'mesh')
    parentedList = outputList[1]
    baseMeshes = outputList[3]
    meshPath = outputList[4]

    meshesToAttach = (cmds.textScrollList('mainScrollList', query=True, ai=True))
    for each in baseMeshes:
        if each in meshesToAttach:
            meshesToAttach.remove(each)
    for mesh in meshesToAttach:
        meshSplit = mesh.split('_')
        part = meshSplit[1]
        if part in parentedList:
            if (cmds.objExists(mesh+'_ParentConstraint')):    
                print (mesh,"is already attached.")
                sys.exit()
            partJoint = parentedList[part]
            cmds.select(partJoint, r=True)
            cmds.select(mesh, tgl=True)
            cmds.parentConstraint(mo=True, weight=1, name=(mesh + "_ParentConstraint"))
        else:
            wgtFile = (mesh + ".wgt")
            wgtpath = (meshPath + "/" + charType + "/model/" + part + "/" + wgtFile);
            if os.path.exists(wgtpath):
                import skin
                reload(skin)
                skin.skinMeshFromWeightFile(mesh, wgtpath)
            else:
                print "There is no .wgt file associated with %s mesh." % mesh        


def missingTextureFiller(texturePath):

    for fileTxt in (cmds.ls(type='file')):
        filePath = cmds.getAttr((fileTxt+".fileTextureName"))
        if not(cmds.file(filePath, query=True, exists=True)):
            cmds.setAttr((fileTxt + ".fileTextureName"), (texturePath + "/unisex/defaultExportRec_col.png"), type= 'string')
        
def assignExportTextures(object, texturePath):

    if not (cmds.objExists('defaultExportRecPhong')):
        cmds.shadingNode('phong', asShader=True, name='defaultExportRecPhong')
        cmds.shadingNode('file', asTexture=True, name='defaultExportRecColor')
        cmds.shadingNode('file', asTexture=True, name='defaultExportRecNormal')
        cmds.shadingNode('file', asTexture=True, name='defaultExportRecSpecular')
        cmds.shadingNode('place2dTexture', asUtility=True, name='defaultExportRecPlace2d')
        cmds.connectAttr('defaultExportRecPlace2d.outUV', 'defaultExportRecColor.uv')
        cmds.connectAttr('defaultExportRecPlace2d.outUV', 'defaultExportRecNormal.uv')
        cmds.connectAttr ('defaultExportRecPlace2d.outUV', 'defaultExportRecSpecular.uv')  
        cmds.connectAttr ('defaultExportRecPlace2d.outUvFilterSize', 'defaultExportRecColor.uvFilterSize') 
        cmds.connectAttr ('defaultExportRecPlace2d.outUvFilterSize', 'defaultExportRecNormal.uvFilterSize')
        cmds.connectAttr ('defaultExportRecPlace2d.outUvFilterSize', 'defaultExportRecSpecular.uvFilterSize')         
        cmds.setAttr ("defaultExportRecColor.fileTextureName", (texturePath + "/unisex/defaultExportRec_col.png"), type="string")
        cmds.setAttr ("defaultExportRecNormal.fileTextureName", (texturePath + "/unisex/defaultExportRec_nml.png"), type="string")
        cmds.setAttr ("defaultExportRecSpecular.fileTextureName", (texturePath + "/unisex/defaultExportRec_spc.png"), type="string")
        cmds.connectAttr ('defaultExportRecColor.outColor', 'defaultExportRecPhong.color')
        cmds.connectAttr ('defaultExportRecSpecular.outColor', 'defaultExportRecPhong.specularColor')
        cmds.shadingNode('bump2d', asUtility=True, name="defaultBump2d")
        cmds.setAttr('defaultExportRecNormal.alphaIsLuminance', 1)
        cmds.connectAttr('defaultExportRecNormal.outAlpha', 'defaultBump2d.bumpValue', f=True)
        cmds.connectAttr('defaultBump2d.outNormal', 'defaultExportRecPhong.normalCamera', f=True)
        cmds.setAttr('defaultBump2d.bumpInterp', 1)
        attrList = cmds.listAttr('defaultExportRecPhong')
        if 'toonRamp' not in attrList:
            if not (cmds.objExists('toonShaderRamp')):
                cmds.shadingNode('file', asTexture=True, name='toonShaderRamp')
                cmds.shadingNode('place2dTexture', asUtility=True, name='toonShaderRampPlace2d')
                cmds.connectAttr('toonShaderRampPlace2d.outUV', 'toonShaderRamp.uv')
                cmds.connectAttr ('toonShaderRampPlace2d.outUvFilterSize', 'toonShaderRamp.uvFilterSize')
                cmds.setAttr("toonShaderRamp.fileTextureName", (texturePath + "/toonRamp.png"), type="string")  
            cmds.addAttr("defaultExportRecPhong", longName='toonRamp', usedAsColor=True, at='float3')
            cmds.addAttr("defaultExportRecPhong", longName='toonRampR', attributeType="float", parent='toonRamp') 
            cmds.addAttr("defaultExportRecPhong", longName='toonRampG', attributeType="float", parent='toonRamp')
            cmds.addAttr("defaultExportRecPhong", longName='toonRampB', attributeType="float", parent='toonRamp')   
            cmds.connectAttr('toonShaderRamp.outColor', 'defaultExportRecPhong.toonRamp') 
    if not (cmds.objExists('defaultExportRecLowPhong')):
        cmds.shadingNode('phong', asShader=True, name='defaultExportRecLowPhong')
        cmds.shadingNode('file', asTexture=True, name='defaultExportRecLowColor')
        cmds.shadingNode('place2dTexture', asUtility=True, name='defaultExportRecLowPlace2d')
        cmds.connectAttr('defaultExportRecLowPlace2d.outUV', 'defaultExportRecLowColor.uv')
        cmds.connectAttr ('defaultExportRecLowPlace2d.outUvFilterSize', 'defaultExportRecLowColor.uvFilterSize')     
        cmds.setAttr ("defaultExportRecLowColor.fileTextureName", (texturePath + "/unisex/defaultExportRecLow_col.png"), type="string")
        cmds.connectAttr ('defaultExportRecLowColor.outColor', 'defaultExportRecLowPhong.color')
        attrList = cmds.listAttr('defaultExportRecLowPhong')        
        if 'toonRamp' not in attrList:
            if not (cmds.objExists('toonShaderRamp')):
                cmds.shadingNode('file', asTexture=True, name='toonShaderRamp')
                cmds.shadingNode('place2dTexture', asUtility=True, name='toonShaderRampPlace2d')
                cmds.connectAttr('toonShaderRampPlace2d.outUV', 'toonShaderRamp.uv')
                cmds.connectAttr ('toonShaderRampPlace2d.outUvFilterSize', 'toonShaderRamp.uvFilterSize')
                cmds.setAttr("toonShaderRamp.fileTextureName", (texturePath + "/toonRamp.png"), type="string")  
            cmds.addAttr("defaultExportRecLowPhong", longName='toonRamp', usedAsColor=True, at='float3')
            cmds.addAttr("defaultExportRecLowPhong", longName='toonRampR', attributeType="float", parent='toonRamp') 
            cmds.addAttr("defaultExportRecLowPhong", longName='toonRampG', attributeType="float", parent='toonRamp')
            cmds.addAttr("defaultExportRecLowPhong", longName='toonRampB', attributeType="float", parent='toonRamp')   
            cmds.connectAttr('toonShaderRamp.outColor', 'defaultExportRecLowPhong.toonRamp') 
    if object.endswith("<"):
        object = object[:-1]
        cmds.select(object)
        cmds.hyperShade(assign='defaultExportRecLowPhong')
    else:
        cmds.select(object)
        cmds.hyperShade(assign='defaultExportRecPhong')
    
def squishUVs(objName):    
    if objName.endswith("<"):
        objName = objName[:-1]
    bodypart = objName.split('_')[1] 
    print bodypart
    leftList = ['hands','torso','head','legs','feet','eye','costume','outfit']        
    uvCount = cmds.polyEvaluate(objName, uv=True)
    print uvCount
    cmds.select((objName + ".map[0:" + str(uvCount - 1) +"]"), r=True)
    cmds.polyEditUVShell(scaleU=.5)
    if bodypart not in leftList:
        cmds.polyEditUV(r=1,u=.5)
    print "UVs squished"

def batchExport(): ##fix pathing for export... probably built folders?

    import shutil
    import INreadJSON
    import maya.cmds as cmds
    import os
    import json
    import stat
    import AlienbrainMaya
    
    charType = getCharType()
    outputList = INreadJSON.readJSON((cmds.optionVar( q='jsonMayaToolsSchema')),'mesh')
    parentedList = outputList[1]
    baseMeshes = outputList[3]
    meshPath = outputList[4]
    texturePath = outputList[5]
    
    textureSplit =texturePath.split('/')
    textureBuilt = [textureSplit[0],textureSplit[1],'deploy',textureSplit[4],textureSplit[5]]
    ybuild = ['Y:','inMicroWorlds','deploy',textureSplit[4],textureSplit[5]]
    builtPath = '/'.join(textureBuilt)
    yPath = '/'.join(ybuild)
    print "yPath= " + yPath
    low= 0
    meshesForExport = (cmds.textScrollList('mainScrollList', query=True, si=True))
    for each in baseMeshes:
        if each in meshesForExport:
            meshesForExport.remove(each)
    for objName in meshesForExport:
        squishUVs(objName)
    for mesh in meshesForExport:
        assignExportTextures(mesh, texturePath)
        meshSplit = mesh.split('_')
        part = meshSplit[1]
        print "part"
        if part in parentedList:
            if mesh.endswith("<"):
                meshX = mesh[:-1]
                if (cmds.objExists(meshX+'_ParentConstraint')):    
                    cmds.delete(meshX+'_ParentConstraint')
                partJoint = parentedList[part]
                cmds.parent(meshX, partJoint)
                cmds.select(meshX, r=True)
                cmds.makeIdentity(apply=True, t=1, r=1, s=1, n=0)
                cmds.makeIdentity(apply=False, t=1, r=1, s=1)
                cmds.parent(meshX, w=True)
                cmds.setAttr((meshX + ".translate"), 0, 0, 0, type='double3')
                cmds.setAttr((meshX + ".rotate"), 0, 0, 0, type='double3')    
                missingTextureFiller(texturePath)
            else:
                if (cmds.objExists(mesh+'_ParentConstraint')):    
                    cmds.delete(mesh+'_ParentConstraint')
                partJoint = parentedList[part]
                cmds.parent(mesh, partJoint)
                cmds.select(mesh, r=True)
                cmds.makeIdentity(apply=True, t=1, r=1, s=1, n=0)
                cmds.makeIdentity(apply=False, t=1, r=1, s=1)
                cmds.parent(mesh, w=True)
                cmds.setAttr((mesh + ".translate"), 0, 0, 0, type='double3')
                cmds.setAttr((mesh + ".rotate"), 0, 0, 0, type='double3')    
                missingTextureFiller(texturePath)
            if mesh.endswith("<"):
                meshBase = mesh[:-1]
                AlienbrainMaya.checkOutFile(( builtPath + "/" + charType + "/low/" + part + "/" + meshBase + ".mmf"), "Automatic checkout from Clothing Importer")
                cmds.file(( builtPath + "/" + charType + "/low/" + part + "/" + meshBase + ".mmf"), force=True, options= "-exportSkeleton=false;-exportSkinningData=false;-jointPrefix=def_;-hardpointPrefix=hpj_;-skeletonSegment=;-exportLODs=true;-exportBlendShapes=false;-onlySkinnedGeometry=false;-mergeMeshes=true;-genBumpSpec=false;-useDebugTextures=false;-mergeBlendShapeTargets=false;-exportNormals=true;-exportTangents=true;-exportBinormals=false;-exportColors=false;-encodeNormals=2;-encodeTangents=2;-encodeBinormals=2;-encodeUVs=2;-encodeColors=2;-encodeWeights=2;-tolerance=0.001;-tempDirectory=C:/Temp/;-png2atfPath=Z:/Art_Tools/bin/png2atf.exe;-frameSkip=6;-startFrame=-1;-endFrame=-1;-exportingScale=4;-textureCompression=1;-animationTransform=1;", typ="Alpine Model", pr=True, es=True )        
                AlienbrainMaya.checkInFile(( builtPath + "/" + charType + "/low/" + part + "/" + meshBase + ".mmf"), "Automatic check-in from Clothing Importer")
                ##shutil.copy(( builtPath + "/" + charType + "/low/" + part + "/" + meshBase + ".mmf"), ( yPath + "/" + charType + "/low/" + part + "/" + meshBase + ".mmf"))
            else:
                dnhdevsPath = ( yPath + "/" + charType + "/high/" + part)
                if not(cmds.file(dnhdevsPath, query=True, exists=True)):
                    cmds.sysFile(dnhdevsPath, makeDir=True)
                AlienbrainMaya.checkOutFile(( builtPath + "/" + charType + "/high/" + part + "/" + mesh + ".mmf"), "Automatic checkout from Clothing Importer")
                cmds.file(( builtPath + "/" + charType + "/high/" + part + "/" + mesh + ".mmf"), force=True, options= "-exportSkeleton=false;-exportSkinningData=false;-jointPrefix=def_;-hardpointPrefix=hpj_;-skeletonSegment=;-exportLODs=true;-exportBlendShapes=false;-onlySkinnedGeometry=false;-mergeMeshes=true;-genBumpSpec=false;-useDebugTextures=false;-mergeBlendShapeTargets=false;-exportNormals=true;-exportTangents=true;-exportBinormals=false;-exportColors=false;-encodeNormals=2;-encodeTangents=2;-encodeBinormals=2;-encodeUVs=2;-encodeColors=2;-encodeWeights=2;-tolerance=0.001;-tempDirectory=C:/Temp/;-png2atfPath=Z:/Art_Tools/bin/png2atf.exe;-frameSkip=6;-startFrame=-1;-endFrame=-1;-exportingScale=4;-textureCompression=1;-animationTransform=1;", typ="Alpine Model", pr=True, es=True )                    
                AlienbrainMaya.checkInFile(( builtPath + "/" + charType + "/high/" + part + "/" + mesh + ".mmf"), "Automatic check-in from Clothing Importer")
                if os.path.exists(( dnhdevsPath + "/" + mesh + ".mmf")):
                    if not os.access(( dnhdevsPath + "/" + mesh + ".mmf"), os.W_OK ): 
                        os.chmod(( dnhdevsPath + "/" + mesh + ".mmf"), stat.S_IWRITE)
                shutil.copy(( builtPath + "/" + charType + "/high/" + part + "/" + mesh + ".mmf"),( dnhdevsPath + "/" + mesh + ".mmf"))
        else:
            print "weighting"
            missingTextureFiller(texturePath)
            if mesh.endswith("<"):
                mesh = mesh[:-1]
                wgtFile = (mesh + ".wgt")
                wgtpath = (meshPath + "/" + charType + "/model/low/" + part + "/" + wgtFile)
                low = 1
            else:
                wgtFile = (mesh + ".wgt")
                wgtpath = (meshPath + "/" + charType + "/model/" + part + "/" + wgtFile)
            print wgtpath
            if os.path.exists(wgtpath):
                import skin
                reload(skin)
                skin.skinMeshFromWeightFile(mesh, wgtpath)
                if low == 1:
                    ##filePath = (builtPath + "/" + charType + "/model/low/" + part)
                    ##if not (cmds.file(filePath, query=True, exists=True)):
                        ##cmds.sysFile(filePath, makeDir=True)
                    AlienbrainMaya.checkOutFile(( builtPath + "/" + charType + "/low/" + part + "/" + mesh + ".mmf"), "Automatic checkout from Clothing Importer")
                    cmds.file(( builtPath + "/" + charType + "/low/" + part + "/" + mesh + ".mmf"), force=True, options= "-exportSkeleton=false;-exportSkinningData=true;-jointPrefix=def_;-hardpointPrefix=hpj_;-skeletonSegment=;-exportLODs=true;-exportBlendShapes=false;-onlySkinnedGeometry=true;-mergeMeshes=true;-genBumpSpec=false;-useDebugTextures=false;-mergeBlendShapeTargets=false;-exportNormals=true;-exportTangents=true;-exportBinormals=false;-exportColors=false;-encodeNormals=2;-encodeTangents=2;-encodeBinormals=2;-encodeUVs=2;-encodeColors=2;-encodeWeights=2;-tolerance=0.001;-tempDirectory=C:/Temp/;-png2atfPath=Z:/Art_Tools/bin/png2atf.exe;-frameSkip=6;-startFrame=-1;-endFrame=-1;-exportingScale=4;-textureCompression=1;-animationTransform=1;", typ="Alpine Model", pr=True, es=True )        
                    AlienbrainMaya.checkInFile(( builtPath + "/" + charType + "/low/" + part + "/" + mesh + ".mmf"), "Automatic check-in from Clothing Importer")
                    ##shutil.copy(( builtPath + "/" + charType + "/low/" + part + "/" + mesh + ".mmf"), ( yPath + "/" + charType + "/low/" + part + "/" + mesh + ".mmf"))
                else:
                    dnhdevsPath = ( yPath + "/" + charType + "/high/" + part)
                    if not(cmds.file(dnhdevsPath, query=True, exists=True)):
                        cmds.sysFile(dnhdevsPath, makeDir=True)
                    AlienbrainMaya.checkOutFile(( builtPath + "/" + charType + "/high/" + part + "/" + mesh + ".mmf"), "Automatic checkout from Clothing Importer")
                    cmds.file(( builtPath + "/" + charType + "/high/" + part + "/" + mesh + ".mmf"), force=True, options= "-exportSkeleton=false;-exportSkinningData=true;-jointPrefix=def_;-hardpointPrefix=hpj_;-skeletonSegment=;-exportLODs=true;-exportBlendShapes=false;-onlySkinnedGeometry=true;-mergeMeshes=true;-genBumpSpec=false;-useDebugTextures=false;-mergeBlendShapeTargets=false;-exportNormals=true;-exportTangents=true;-exportBinormals=false;-exportColors=false;-encodeNormals=2;-encodeTangents=2;-encodeBinormals=2;-encodeUVs=2;-encodeColors=2;-encodeWeights=2;-tolerance=0.001;-tempDirectory=C:/Temp/;-png2atfPath=Z:/Art_Tools/bin/png2atf.exe;-frameSkip=6;-startFrame=-1;-endFrame=-1;-exportingScale=4;-textureCompression=1;-animationTransform=1;", typ="Alpine Model", pr=True, es=True )                    
                    AlienbrainMaya.checkInFile(( builtPath + "/" + charType + "/high/" + part + "/" + mesh + ".mmf"), "Automatic check-in from Clothing Importer")
                    if os.path.exists(( dnhdevsPath + "/" + mesh + ".mmf")):
                        if not os.access(( dnhdevsPath + "/" + mesh + ".mmf"), os.W_OK ): 
                            os.chmod(( dnhdevsPath + "/" + mesh + ".mmf"), stat.S_IWRITE)
                    shutil.copy(( builtPath + "/" + charType + "/high/" + part + "/" + mesh + ".mmf"),( dnhdevsPath + "/" + mesh + ".mmf"))
            else:
                print "There is no .wgt file associated with %s mesh, it was not exported." % mesh    
            low = 0
                
def clothingImporter():

    import maya.mel as mel
    import maya.cmds as cmds
    import INreadJSON
    reload(INreadJSON)
    
    jsonFileCheck()
    mel.eval('performNewScene 0')
    if (cmds.window('iavWindow', query=True, exists=True)):
        cmds.deleteUI('iavWindow', window=True)
    cmds.window('iavWindow', title='ImagiNation Clothing Importer')
    cmds.columnLayout('topColumn')
    cmds.rowLayout(numberOfColumns=2)
    cmds.textFieldButtonGrp('rigField', label="Rig to Import:", bl="Browse", bc='clothingImporterJSONtest.loadRig()')
    cmds.setParent('topColumn')
    cmds.rowColumnLayout(nc=2, cw=[(1,315),(2,105)])
    cmds.textScrollList('mainScrollList', h=200, ams=True, sc='clothingImporterJSONtest.selectionSync()')
    cmds.rowColumnLayout(nr=8)
    cmds.button(label='Hide All', w=104, c='clothingImporterJSONtest.showAndHide("hideAll")')
    cmds.button(label='Hide Selected', w=104, c='clothingImporterJSONtest.showAndHide("hideSelected")')
    cmds.button(label='Show All', w=104, c='clothingImporterJSONtest.showAndHide("showAll")')
    cmds.button(label='Show Selected', w=104, c='clothingImporterJSONtest.showAndHide("showSelected")')
    cmds.text(label='')
    cmds.button(label='Export Models', w=104, c='clothingImporterJSONtest.batchExport()')
    cmds.text(label='')
    cmds.button(label='Animator Attach', w=104, c='clothingImporterJSONtest.animatorAttach()')
    cmds.setParent('topColumn')
    
    outputList = INreadJSON.readJSON((cmds.optionVar( q='jsonMayaToolsSchema')),'mesh')
    weightedList = outputList[0]
    parentedList = outputList[1]
    
    cmds.formLayout('mainMeshForm')
    tabsVar = cmds.tabLayout('mainMeshTabs', imw=5, imh=5)
    cmds.formLayout('mainMeshForm', edit=True, af=[(tabsVar, 'top', 0),(tabsVar, 'left', 0),(tabsVar, 'bottom', 0),(tabsVar, 'right', 0)])

    cmds.rowColumnLayout('weightedColumn', parent='mainMeshTabs')
    cmds.rowColumnLayout(nc=5, cw=[(1,60), (2,60), (3,180), (4,60), (5,60)])
    cmds.text(label='')
    cmds.text(label='AVAILABLE:')
    cmds.text(label='')
    cmds.text(label='LOADED:')
    cmds.text(label='')
    cmds.setParent('weightedColumn')
    for eachPart in weightedList:
        scrollList1 = (eachPart + "ScrollList1")
        scrollList2 = (eachPart + "ScrollList2")
        cmds.frameLayout((eachPart + "CFrame"), label=eachPart, cll=1, cl=1, w=420, cc= "import maya.cmds as cmds; cmds.window('iavWindow', edit=True, h=334)")
        cmds.rowColumnLayout(("rc" + eachPart), nc=5, cw=[(1,180),(2,10),(3,40),(4,10),(5,180)])
        cmds.textScrollList((eachPart + "ScrollList1"), h=100, ams=True)
        cmds.text(label='')
        cmds.rowColumnLayout(nr=5, rh=[(1,10),(2,30),(3,20),(4,30),(5,10)])
        cmds.text(label='')
        cmds.button(('add' + eachPart), label='-->', w=39, c=("list1 = (\"" + scrollList1 + "\"); list2 = (\"" + scrollList2 + "\"); clothingImporterJSONtest.leftToRight(list1, list2);"))
        cmds.text(label='')
        cmds.button(('remove' + eachPart), label='<--', w=39, c=("list1 = (\"" + scrollList1 + "\"); list2 = (\"" + scrollList2 + "\"); clothingImporterJSONtest.rightToLeft(list1, list2);"))        
        cmds.text(label='')
        cmds.setParent('rc' + eachPart)
        cmds.text(label='')
        cmds.textScrollList((eachPart+"ScrollList2"), h=100, ams=True)
        cmds.setParent(eachPart + 'CFrame')
        cmds.rowColumnLayout(nc=5, cw=[(1,60),(2,60),(3,180),(4,60),(5,60)])
        cmds.text(label='')    
        cmds.button(label="Select All", c=("list2 = (\"" + scrollList1 + "\"); clothingImporterJSONtest.selectAll(list2);"))
        cmds.text(label='')    
        cmds.button(label="Remove All", c=("list1 = (\"" + scrollList1 + "\"); list2 = (\"" + scrollList2 + "\"); clothingImporterJSONtest.selectAll(list2); clothingImporterJSONtest.rightToLeft(list1, list2);"))        
        cmds.text(label='')            
        cmds.setParent(eachPart + 'CFrame')        
        cmds.text(label='')    
        cmds.setParent('weightedColumn')

    cmds.rowColumnLayout('parentedColumn', parent='mainMeshTabs')
    cmds.rowColumnLayout(nc=5, cw=[(1,60), (2,60), (3,180), (4,60), (5,60)])
    cmds.text(label='')
    cmds.text(label='AVAILABLE:')
    cmds.text(label='')
    cmds.text(label='LOADED:')
    cmds.text(label='')
    cmds.setParent('parentedColumn')
    for eachPart in parentedList:
        scrollList1 = (eachPart + "ScrollList1")
        scrollList2 = (eachPart + "ScrollList2")
        cmds.frameLayout((eachPart + "CFrame"), label=eachPart, cll=1, cl=1, w=420, cc= "import maya.cmds as cmds; cmds.window('iavWindow', edit=True, h=334)")
        cmds.rowColumnLayout(("rc" + eachPart), nc=5, cw=[(1,180),(2,10),(3,40),(4,10),(5,180)])
        cmds.textScrollList((eachPart + "ScrollList1"), h=100, ams=True)
        cmds.text(label='')
        cmds.rowColumnLayout(nr=5, rh=[(1,10),(2,30),(3,20),(4,30),(5,10)])
        cmds.text(label='')
        cmds.button(('add' + eachPart), label='-->', w=39, c=("list1 = (\"" + scrollList1 + "\"); list2 = (\"" + scrollList2 + "\"); clothingImporterJSONtest.leftToRight(list1, list2);"))
        cmds.text(label='')
        cmds.button(('remove' + eachPart), label='<--', w=39, c=("list1 = (\"" + scrollList1 + "\"); list2 = (\"" + scrollList2 + "\"); clothingImporterJSONtest.rightToLeft(list1, list2);"))        
        cmds.text(label='')
        cmds.setParent('rc' + eachPart)
        cmds.text(label='')
        cmds.textScrollList((eachPart+"ScrollList2"), h=100, ams=True)
        cmds.setParent(eachPart + 'CFrame')
        cmds.rowColumnLayout(nc=5, cw=[(1,60),(2,60),(3,180),(4,60),(5,60)])
        cmds.text(label='')    
        cmds.button(label="Select All", c=("list2 = (\"" + scrollList1 + "\"); clothingImporterJSONtest.selectAll(list2);"))
        cmds.text(label='')    
        cmds.button(label="Remove All", c=("list1 = (\"" + scrollList1 + "\"); list2 = (\"" + scrollList2 + "\"); clothingImporterJSONtest.selectAll(list2); clothingImporterJSONtest.rightToLeft(list1, list2);"))        
        cmds.text(label='')            
        cmds.setParent(eachPart + 'CFrame')        
        cmds.text(label='')    
        cmds.setParent('parentedColumn')
    cmds.tabLayout('mainMeshTabs', edit=True, tabLabel=(('weightedColumn', 'Weighted Meshes'),('parentedColumn','Parented Meshes')))
    
    cmds.showWindow('iavWindow')
    cmds.window('iavWindow', edit=True, topLeftCorner=(100,0))
    cmds.window('iavWindow', edit=True, w=420, h=334)
    populateMain()
    populateLists()    