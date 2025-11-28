def getAllIDs(directory):
    import os
    filesInFolder = os.listdir(directory)
    fileList = []
    for each in filesInFolder:
        fileID = each.split('.')[0]
        fileList.append(fileID)
    return fileList
        

def exportWithOffsets(listofIDs, offsetProps=False):   
    import sys
    path = 'Z:/Art_Tools/python/clubPenguin/Catalog'
    cpPath = 'Z:/Art_Tools/python/clubPenguin/'
    if not path in sys.path:
        sys.path.append(path)
    if not cpPath in sys.path:
        sys.path.append(cpPath)

    import Config
    import AvatarSchema
    import ficus as fig
    import os
    import cpTextureCropper
    import maya.cmds as cmds
    import skin
    import AlienbrainMaya as ab
    
    config = Config.Config("Z:/Art_Tools/python/clubPenguin/Catalog/config.json")
    schema = AvatarSchema.AvatarSchema('penguin', config.getSchemaPath())
    
    defaultTexturePath = schema.srcMeshFolder + 'penguin/texture/' + schema.meshColorMap + ".png"
 
    ##The actual export part
    badFiles = []
    alreadyExportedMMFs = []
    for eachID in listofIDs:  
        try:
            itemFile = config.getCatalogFolder() + '/' + eachID + '.json'
            ab.checkOutFile(itemFile)
            itemInfo = fig.Tree(itemFile)
            itemInfo.show()  
            sourceSlot = itemInfo["source"].keys()[0] 
            sourceFolder = schema.getSlotTextureFolder(sourceSlot)
            pngFileToExport = schema.srcTextureFolder + schema.getSlotTextureFolder(sourceSlot).replace("en_US/deploy/texture/all_platforms", "texture")+ itemInfo["source"][sourceSlot]["texture"]
            print pngFileToExport
            buildSlots = itemInfo["slots"].keys()
            if pngFileToExport.endswith("png"):
                if os.path.exists(pngFileToExport):
                    for eachSlot in buildSlots:
                        result = cpTextureCropper.cpTextureCropper(pngFileToExport, (schema.builtTextureFolder + schema.getSlotTextureFolder(eachSlot) + itemInfo["source"][sourceSlot]["texture"]), eachSlot)
                        if result == "image":
                            itemInfo["slots"][eachSlot]["texture"] = itemInfo["source"][sourceSlot]["texture"]
                            print "Exported " + pngFileToExport + " to " + eachSlot
                        elif result == "empty":
                            itemInfo["slots"][eachSlot]["texture"] = ""
                        else:
                            badFiles.append(eachID)
                    itemInfo.plant()
                    ab.checkInFile(itemFile)
                else:
                    badFiles.append(pngFileToExport)
                if eachID in alreadyExportedMMFs:
                    continue
                itemMesh = itemInfo["source"][sourceSlot]["mesh"]
                print itemMesh
                if itemMesh != "base" and itemMesh != "":
                    maFileToExport = schema.srcMeshFolder + schema.getSlotMeshFolder(sourceSlot).replace("en_US/deploy/mesh/all_platforms", "mesh") + itemMesh
                    if os.path.exists(maFileToExport):
                        cmds.file( force=True, new=True)
                        cmds.file("Z:/pim/Maya/rig/penguin/Penguin_Rig_a.ma", i=True, ns= 'anim', type="mayaAscii")
                        cmds.namespace(set=":") 
                        cmds.file(maFileToExport, i=True, type="mayaAscii")
                        sourceArray = itemMesh.split('_')
                        shortNameExt = '_'.join(sourceArray[2:])
                        shortName = shortNameExt.split('.')[0]
                        if cmds.objExists((shortName + "_FILE.fileTextureName")):
                            cmds.setAttr ((shortName + "_FILE.fileTextureName"), (defaultTexturePath), type="string")
                            cmds.setAttr ((shortName + "_MAT.diffuse"), 1)
                            if cmds.connectionInfo((shortName + "_FILE.outTransparency"), isSource=True):
                                cmds.disconnectAttr ((shortName + "_FILE.outTransparency"), (shortName + "_MAT.transparency")) 
                        else:
                            cmds.setAttr ((shortName + "_FILE1.fileTextureName"), (defaultTexturePath), type="string") 
                            cmds.setAttr ((shortName + "_MAT1.diffuse"), 1)
                            if cmds.connectionInfo((shortName + "_FILE1.outTransparency"), isSource=True):
                                cmds.disconnectAttr ((shortName + "_FILE1.outTransparency"), (shortName + "_MAT1.transparency"))                        
                        mesh = itemMesh.split('.')[0]
                        alpineModel = (mesh + ".mmf")   
                        builtMeshFile = schema.builtMeshFolder + schema.getSlotMeshFolder(sourceSlot) + alpineModel                       
                        if "attachJoint" in itemInfo.keys() or offsetProps==True:
                            attachJoint = itemInfo["attachJoint"]
                            cmds.parent(mesh, ("anim:" + attachJoint))
                            cmds.select(mesh, r=True)
                            cmds.makeIdentity(apply=True, t=1, r=1, s=1, n=0)
                            cmds.makeIdentity(apply=False, t=1, r=1, s=1)
                            cmds.parent(mesh, w=True)
                            cmds.setAttr((mesh + ".translate"), 0, 0, 0, type='double3')
                            cmds.setAttr((mesh + ".rotate"), 0, 0, 0, type='double3') 
                            cmds.select(mesh, r=True)               
                            cmds.file(builtMeshFile, force=True, options= "-exportSkeleton=false;-exportSkinningData=false;-jointPrefix=def_;-hardpointPrefix=hpj_;-skeletonSegment=;-exportLODs=true;-exportBlendShapes=false;-onlySkinnedGeometry=false;-mergeMeshes=true;-genBumpSpec=false;-useDebugTextures=false;-mergeBlendShapeTargets=false;-exportNormals=true;-exportTangents=false;-exportBinormals=false;-exportColors=false;-encodeNormals=2;-encodeTangents=2;-encodeBinormals=2;-encodeUVs=2;-encodeColors=2;-encodeWeights=2;-tolerance=0.001;-tempDirectory=C:/Temp/;-png2atfPath=Z:/Art_Tools/bin/png2atf.exe;-frameSkip=6;-startFrame=-1;-endFrame=-1;-exportingScale=4;-textureCompression=1;-animationTransform=1;", typ="Alpine Model", pr=True, es=True )                    
                            print "Exported " + builtMeshFile
                            alreadyExportedMMFs.append(eachID)                          
                        else:
                            wgtFile = (mesh + ".wgt")
                            wgtpath = schema.srcMeshFolder + schema.getSlotMeshFolder(sourceSlot).replace("en_US/deploy/mesh/all_platforms", "mesh") + wgtFile
                            if os.path.exists(wgtpath):
                                skin.skinMeshFromWeightFile(mesh, wgtpath)
                            else:
                                badFiles.append(wgtpath)
                            cmds.select(mesh)               
                            cmds.file(builtMeshFile, force=True, options= "-exportSkeleton=false;-exportSkinningData=true;-jointPrefix=def_;-hardpointPrefix=hpj_;-skeletonSegment=;-exportLODs=true;-exportBlendShapes=false;-onlySkinnedGeometry=true;-mergeMeshes=true;-genBumpSpec=false;-useDebugTextures=false;-mergeBlendShapeTargets=false;-exportNormals=true;-exportTangents=false;-exportBinormals=false;-exportColors=false;-encodeNormals=2;-encodeTangents=2;-encodeBinormals=2;-encodeUVs=2;-encodeColors=2;-encodeWeights=2;-tolerance=0.001;-tempDirectory=C:/Temp/;-png2atfPath=Z:/Art_Tools/bin/png2atf.exe;-frameSkip=6;-startFrame=-1;-endFrame=-1;-exportingScale=4;-textureCompression=1;-animationTransform=1;", typ="Alpine Model", pr=True, es=True )                    
                            print "Exported " + builtMeshFile
                            alreadyExportedMMFs.append(eachID)
                    else:
                        badFiles.append(maFileToExport)
            else:
                badFiles.append(pngFileToExport)
        except:
            badFiles.append(eachID)
    print "These files were not found:"
    for each in badFiles:
        print each

def cpExportWholeCatalog():
    idList = getAllIDs("Z:/pim/Maya/jsonData/itemData")        
    exportWithOffsets(idList)
    
