"""
 Script : This script is used to optimize AR-studio project file 

 Function : 
 OptimizeArProjectFile : Removes any un-used textures, materials and fbx's from the scene file
                         and creates another AR-project file with "optim" prefix in the name.

 OptimizeArProjectFile : Re-sizes images inside Un-compressed builds based on the "max size" property in
                         AR-studio project. eg: source texture is 1024x1024 and max size setting for Etc
                         and Pvr is 512x512, Un-compressed texture that will go inside Un-compressed build
                         will be 256x256 which is 50% of 512 (because half size uncompressed textures are 
                         better than double sized compressed textures).


 Contact : Chayan@instagram.com (Chayan Goswami)
"""

import json
import os
import sys
import subprocess
import shutil
import glob
import zipfile
import json
import getopt
import re
from PIL import Image
import PySide

# Main Json structure
MAINJSON_FILENAME = "main.json"
#JSON_FILENAME_NAME = "fileName"
JSON_ASSETLOCATOR_NAME = "assetLocator"

JSON_SCENEOBJ_NAME = "sceneObject"
JSON_MODEL_NAME = "modelName"
JSON_OBJMODEL_NAME = "objects_model"
JSON_CHILDREN_NAME = "children"

JSON_IDENTIFIER_NAME = "identifier"
JSON_NAME_NAME = "name"
JSON_MATS_NAME = "materials"
JSON_MESH_NAME = "mesh"
JSON_FILE_NAME = "fileName"

JSON_MATERIAL_IDENTIFIER_NAME = "materialIdentifier"
JSON_SOURCE_IDENTIFIER_NAME = "sourceIdentifier"
JSON_PREFAB_INDENTIFIER_NAME = "prefabIdentifier"

JSON_COLORTEX_NAME = "colorTexture"
JSON_TEXGRP_NAME = "textureGroup"
JSON_TEX_NAME = "texture"
JSON_TEXSEQ_NAME = "sequenceTexture"
JSON_DIFFTEX_NAME = "diffuseTextureName"
JSON_REFLECTIVETEX_NAME = "reflectiveTextureName"
JSON_SEQFRAMETEXIDEN_NAME = "sequenceFramesTextureIdentifiers"


JSON_POSTPROCESSOR_NAME = "postprocessor"
JSON_PREPROCESSOR_NAME = "preprocessor"
JSON_TEXTURES_NAME = "textures"
JSON_MATERIALS_NAME = "materials"
JSON_PREFABS_NAME = "prefabs"
JSON_OBJ_MODELS_NAME = "objects_model"
JSON_EXPCONFIGS_NAME = "exportconfig"
JSON_SCENE_NAME = "scene"

COLORLUT_KEYWORD = "colorlut"
ARPROJ_EXT = ".fbfxproj"
BUILD_EXT = ".arfx"
PNG_EXT = ".png"
JPG_EXT = ".jpg"
MAX_IMAGE_SIZE = 1024

Proj_name = ""
Proj_ext = ""

TextureDataList = []
MextureDataList = []
PrefabDataList = []
SceneRootList = []
ObjectsmodelList = []
TextureList = []
TexSequenceList = []
TexGrpList = []
CompressionDataList = []
PreProcessorDataList = []
PostProcessorDataList = []
MainJsonDict = {}


def ExtractARProject(projFilePath):
    global Proj_name
    global Proj_ext

    outParentFolderPath, projNameExt = projFilePath.rsplit("/", 1)
    Proj_name, Proj_ext = projNameExt.rsplit(".", 1)
    outFolderPath = os.path.join(outParentFolderPath, Proj_name)
    extractedARProjFol = outFolderPath

    zipFilePath = os.path.join(outParentFolderPath, Proj_name + ".zip")
    shutil.copy2(projFilePath, zipFilePath)

    ExtractedARProjFol = os.path.join(outParentFolderPath, Proj_name)
    zip_ref = zipfile.ZipFile(projFilePath, 'r')
    zip_ref.extractall(ExtractedARProjFol)
    zip_ref.close()

    return extractedARProjFol


def usage():
    print('Usage: ' + sys.argv[0] +
          ' -p <project> -f <folder> [-i <installID> --repack]')
    sys.exit(2)


def renameARProjFiles(jsonObj, sourceDir, destDir, prefix, repack, installId):
    if type(jsonObj) is not dict:
        return

    if jsonObj.get(JSON_MODEL_NAME) == JSON_TEXGRP_NAME:
        # Recurse on sequence textures
        name = jsonObj[JSON_NAME_NAME]
        if JSON_CHILDREN_NAME in jsonObj:
            for val in jsonObj[JSON_CHILDREN_NAME]:
                renameARProjFiles(val, sourceDir, destDir,
                                  prefix + name + '/', repack, installId)
    elif JSON_FILE_NAME in jsonObj and JSON_NAME_NAME in jsonObj:
        # Texture
        fileName = jsonObj[JSON_FILE_NAME]
        name = jsonObj[JSON_NAME_NAME] + '.' + fileName.split('.')[-1]
        sourcePath = sourceDir + "/" + fileName
        destPath = destDir + "/" + prefix + name
        copyResource(sourcePath, destPath, repack)
        if installId != None:
            jsonObj['installID'] = installId
        jsonObj['sourcePath'] = os.path.abspath(destPath)
    elif JSON_CHILDREN_NAME in jsonObj:
        # Recurse on other stuff
        for val in jsonObj[JSON_CHILDREN_NAME]:
            renameARProjFiles(val, sourceDir, destDir,
                              prefix, repack, installId)


def copyResource(source, dest, repack):
    if not repack:
        if not os.path.exists(os.path.dirname(dest)):
            os.mkdir(os.path.dirname(dest))
        shutil.copy(source, dest)
    else:
        if not os.path.isfile(dest):
            print("File not found! " + dest)
        shutil.copy(dest, source)


def ReadDataFromMainJson(extractedProjFol):
    global TextureDataList
    global MextureDataList
    global PrefabDataList
    global SceneRootList
    global ObjectsmodelList
    global TextureList
    global TexSequenceList
    global TexGrpList
    global CompressionDataList
    global PreProcessorDataList
    global PostProcessorDataList
    global MainJsonDict

    mainJsonPath = os.path.join(extractedProjFol, MAINJSON_FILENAME)
    fileHandle = open(mainJsonPath, 'r')
    mainJsonContent = fileHandle.read()
    fileHandle.close()
    log = ""

    MainJsonDict = json.loads(mainJsonContent)

    for i in xrange(len(MainJsonDict[JSON_CHILDREN_NAME])):
        modelName = MainJsonDict[JSON_CHILDREN_NAME][i][JSON_MODEL_NAME].lower(
        )

        if modelName == JSON_POSTPROCESSOR_NAME:
            PostProcessorDataList = MainJsonDict[JSON_CHILDREN_NAME][i]
        elif modelName == JSON_PREPROCESSOR_NAME:
            PreProcessorDataList = MainJsonDict[JSON_CHILDREN_NAME][i]

        elif JSON_CHILDREN_NAME in MainJsonDict[JSON_CHILDREN_NAME][i]:
            if modelName == JSON_TEXTURES_NAME:
                TextureDataList = MainJsonDict[JSON_CHILDREN_NAME][i][JSON_CHILDREN_NAME]
            elif modelName == JSON_MATERIALS_NAME:
                MextureDataList = MainJsonDict[JSON_CHILDREN_NAME][i][JSON_CHILDREN_NAME]
            elif modelName == JSON_PREFABS_NAME:
                PrefabDataList = MainJsonDict[JSON_CHILDREN_NAME][i][JSON_CHILDREN_NAME]
            elif modelName == JSON_OBJ_MODELS_NAME:
                ObjectsmodelList = MainJsonDict[JSON_CHILDREN_NAME][i][JSON_CHILDREN_NAME]
            elif modelName == JSON_EXPCONFIGS_NAME:
                CompressionDataList = MainJsonDict[JSON_CHILDREN_NAME][i][JSON_CHILDREN_NAME]
            elif modelName == JSON_SCENE_NAME:
                SceneRootList = MainJsonDict[JSON_CHILDREN_NAME][i][JSON_CHILDREN_NAME][0]

    # 1.  Collect Data From JSON

    # --- 1. a Read TEXTURE Data From JSON
    TextureList = []
    TexSequenceList = []
    TexGrpList = []

    for textureData in TextureDataList:
        if JSON_MODEL_NAME in textureData and (not textureData[JSON_MODEL_NAME] == ""):
            # A SequenceTexture has two entries in Json file, 1. As 'texture' and 2. as 'sequenceTexture
            # we want to avoid 'texture' entry of SequenceTextures to go in textureData[]
            if textureData[JSON_MODEL_NAME] == JSON_TEX_NAME:
                if not JSON_SEQFRAMETEXIDEN_NAME in textureData:
                    TextureList.append(textureData)
                elif len(textureData[JSON_SEQFRAMETEXIDEN_NAME]) == 0:
                    TextureList.append(textureData)
            elif textureData[JSON_MODEL_NAME] == JSON_TEXSEQ_NAME:
                TexSequenceList.append(textureData)
            elif textureData[JSON_MODEL_NAME] == JSON_TEXGRP_NAME:
                TexGrpList.append(textureData)
        else:
            print textureData[JSON_MODEL_NAME] + " : " + textureData[JSON_NAME_NAME]


def FindUnusedFilesInARProj(extractedProjFol, optimize_materials=True, optimize_textures=True, optimize_fbxs=True, optimize_prefabs=True):
    ReadDataFromMainJson(extractedProjFol)

    # --- 1. Read Deiiferent Components of the Scene from JSON
    #        and identifiy which once are not used.
    #        Start with Scene Object -> Material -> Textures -> Fbx Files
    #        so that once Unused-materials are removed, it easier to find Unused-textures

    # --- 1. Read SCENE OBJECT Data From JSON
    sceneObjectList = []
    sceneObjectMatList = []
    sceneObjectMeshList = []
    gltfPrefabIdentifierList = []
    tempList = [SceneRootList]

    log = ""
    # Traverse scene hierarchy
    while(len(tempList) > 0):
        node = tempList[0]
        # 'materialIdentifier'
        if JSON_MATERIAL_IDENTIFIER_NAME in node:
            sceneObjectList.append(node)
            sceneObjectMatList.append(node[JSON_MATERIAL_IDENTIFIER_NAME])
        # 'sourceIdentifier'
        if JSON_SOURCE_IDENTIFIER_NAME in node:
            sceneObjectMeshList.append(node[JSON_SOURCE_IDENTIFIER_NAME])
        # 'prefabIdentifier'
        if JSON_PREFAB_INDENTIFIER_NAME in node:
            gltfPrefabIdentifierList.append(node[JSON_PREFAB_INDENTIFIER_NAME])
        if JSON_CHILDREN_NAME in node:
            childrenList = node[JSON_CHILDREN_NAME]
            for item in childrenList:
                tempList.append(item)
        tempList.remove(node)

    # --- 1. a Read Fbx/objects_model DATA From JSON

    fbxList = []
    meshNodeList = []
    meshParentChildList = []

    # ----1. a a: Traverse all object-model node
    for fbxData in ObjectsmodelList:
        parentNode = fbxData

        childNodeMeshList = []
        tempList = [fbxData]
        # ----1. a b: Keep traversing children until end of tree is reached
        while(len(tempList) > 0):
            node = tempList[0]
            if JSON_CHILDREN_NAME in node:
                for child in node[JSON_CHILDREN_NAME]:
                    if JSON_MODEL_NAME in child and not child in tempList:
                        tempList.append(child)
                        if child[JSON_MODEL_NAME] == JSON_MESH_NAME:
                            meshNodeList.append(child)
                            childNodeMeshList.append(child)
            tempList.remove(node)

        # ----1. a c: Create parent and all children group
        meshParentChildList.append([parentNode, childNodeMeshList])

    # --- 1. b Read MATERIAL Data From JSON
    materialList = []
    materialTexList = []
    unusedMaterial = []
    for materialData in MextureDataList:
        materialList.append(materialData)
        if JSON_DIFFTEX_NAME in materialData and (not materialData[JSON_DIFFTEX_NAME] == ""):
            materialTexList.append(materialData[JSON_DIFFTEX_NAME])

        if JSON_REFLECTIVETEX_NAME in materialData and (not materialData[JSON_REFLECTIVETEX_NAME] == ""):
            materialTexList.append(materialData[JSON_REFLECTIVETEX_NAME])

    # --- 1. c Find un-used Material/Materials not used by Object and Remove them
    if optimize_materials:
        for materialData in materialList:
            if not materialData[JSON_IDENTIFIER_NAME] in sceneObjectMatList:
                unusedMaterial.append(materialData)
                MextureDataList.remove(materialData)
                print "Material Data : \n\n"
                print materialData
                log += "Un-used Material : " + \
                    materialData[JSON_NAME_NAME] + "\n"


# --- 2. a Find un-used Textures /Texture not used by Material
    unusedTexture = []
    textureUsedInPreProcessor = []
    textureUsedInPostProcessor = []

    if not PreProcessorDataList == []:
        for key, value in PreProcessorDataList.items():
            if re.match(JSON_TEX_NAME + '[0-9]+', key):
                textureUsedInPreProcessor.append(value)

    if not PostProcessorDataList == []:
        for key, value in PostProcessorDataList.items():
            if re.match(JSON_TEX_NAME + '[0-9]+', key):
                textureUsedInPostProcessor.append(value)

    for textureData in TextureList:
        if not textureData[JSON_IDENTIFIER_NAME] in materialTexList and \
                not textureData[JSON_IDENTIFIER_NAME] in textureUsedInPostProcessor and \
                not textureData[JSON_IDENTIFIER_NAME] in textureUsedInPreProcessor:
            if not (COLORLUT_KEYWORD in textureData[JSON_NAME_NAME].lower()):
                unusedTexture.append(textureData)

    # 4. Remove UN-USED FILE INFO FROM JSON FILE
    if optimize_textures:
        for item in unusedTexture:
            TextureDataList.remove(item)
            filePath = os.path.join(
                extractedProjFol, item[JSON_ASSETLOCATOR_NAME])
            if os.path.exists(filePath):
                os.remove(filePath)
                log += "Unused texture Removed : " + \
                    textureData[JSON_NAME_NAME] + "\n"
            else:
                log += "Could not delete : " + \
                    item[JSON_NAME_NAME] + " : " + filePath

    # --- 2. c Find un-used FBX files/ Fbx files not used by Object

    unUsedFbxFiles = []
    usedFbxInfo = []
    usedGLBFiles = []
    for item in meshParentChildList:
        # log = item[0][JSON_NAME_NAME] + " :: "
        # for i in item[1]:
        #     log += i[JSON_NAME_NAME] + " , "

        for i in item[1]:
            notUsed = "Not Used"
            if i['identifier'] in sceneObjectMeshList:
                notUsed = "Used"
                usedFbxInfo.append(item[0])

        #log+= "\n"
    if optimize_fbxs:
        for item in meshParentChildList:
            if not (item[0] in usedFbxInfo):
                unUsedFbxFiles.append(item[0])
                ObjectsmodelList.remove(item[0])
                filePath = os.path.join(
                    extractedProjFol, item[0][JSON_ASSETLOCATOR_NAME])
                if os.path.exists(filePath):
                    log += "Unused glb Removed :" + \
                        item[0][JSON_ASSETLOCATOR_NAME] + "\n"
                    os.remove(filePath)

        log += "Total Glft : " + str(len(PrefabDataList)) + "\n"
        log += "Used Glft : " + str(len(gltfPrefabIdentifierList)) + "\n"

    if optimize_prefabs:
        usedPrefabDataList = []
        for item in PrefabDataList:
            if item[JSON_IDENTIFIER_NAME] in gltfPrefabIdentifierList:
                usedPrefabDataList.append(item)
            else:
                # PrefabDataList.remove(item)
                filePath = os.path.join(
                    extractedProjFol, item[JSON_ASSETLOCATOR_NAME])
                if os.path.exists(filePath):
                    os.remove(filePath)
                    log += "Unused prefab Removed :" + \
                        item[JSON_ASSETLOCATOR_NAME] + "\n"
    log += "After Optimization Glft : " + str(len(usedPrefabDataList)) + "\n"

    print log
    print "\n\n\n"

    # ----- 3. Update JSON File / Remove unused nodes and re-write the file

    # TODO :  These four lines might not be needed (LHS and RHS points to the same memory location)
    # MainJsonDict[JSON_CHILDREN_NAME][1][JSON_CHILDREN_NAME] = TextureDataList
    # MainJsonDict[JSON_CHILDREN_NAME][2][JSON_CHILDREN_NAME] = MextureDataList
    # MainJsonDict[JSON_CHILDREN_NAME][3][JSON_CHILDREN_NAME] = usedPrefabDataList
    # MainJsonDict[JSON_CHILDREN_NAME][7][JSON_CHILDREN_NAME] = ObjectsmodelList

    mainJsonPath = os.path.join(extractedProjFol, MAINJSON_FILENAME)
    fileHandle = open(mainJsonPath, 'w')
    fileHandle.write(json.dumps(MainJsonDict))
    fileHandle.close()


def ConstrainMaxImageSize(extractedProjFol):
    allFiles = os.listdir(extractedProjFol)
    pngFiles = []
    jpgFiles = []
    for fileName in allFiles:
        if PNG_EXT in fileName:
            pngFiles.append(fileName)
        elif JPG_EXT in fileName:
            jpgFiles.append(fileName)

    allImageFiles = pngFiles + jpgFiles
    for fileName in allImageFiles:
        filePath = os.path.join(extractedProjFol, fileName)
        image = Image.open(filePath)
        oldSize = image.size

        w, h = image.size
        if w > MAX_IMAGE_SIZE or h > MAX_IMAGE_SIZE:
            new_width = w - (w - MAX_IMAGE_SIZE)
            new_height = h - (h - MAX_IMAGE_SIZE)
            image = image.resize((new_width, new_height), Image.ANTIALIAS)
            image.save(filePath)
            print "Max Size Constraint" + " -> " + fileName + " : " + str(image.size) + " old : " + str(oldSize)


def PackFolderToARProject(extractedProjFol, extension=None):
    parentDirPath, folderName = extractedProjFol.rsplit("/", 1)
    if extension == None:
        extension = ARPROJ_EXT
    OptimProjectFilePath = os.path.join(
        parentDirPath, "optim" + folderName + extension)

    zf = zipfile.ZipFile(OptimProjectFilePath, mode='w')
    try:
        for root, dirs, files in os.walk(extractedProjFol):
            for file in files:
                #print(os.path.join(root, file))
                zf.write(os.path.join(root, file), arcname=file)
    finally:
        zf.close()


def readTexturePackerJson(jsonFilePath):
    fileHandle = open(jsonFilePath, 'r')
    jsonContent = fileHandle.read()
    fileHandle.close()

    jsonDict = json.loads(json_data)
    print jsonDict

# Function NOT USED


def RemoveUnusedFiles(origProjFol, optimizedProjFol, fileType):
    fileList = []
    files = os.listdir(dirPath)
    for filePath in files:
        if fileType in filePath:
            fileList.append(filePath)

    fileList2 = []
    files = os.listdir(optimizedProjFol)
    for filePath in files:
        if fileType in filePath:
            fileList2.append(filePath)

    notNeeded = []
    for filePath in fileList:
        if not filePath in fileList2:
            notNeeded.append(filePath)

    for filePath in notNeeded:
        os.remove(os.path.join(origProjFol, filePath))
        print "File Removed : " + filePath


def ResizeImageFilesBasedOnProjSettings(extractedARProjFol, extractedBuildFolPath):
    log = ''
    if TextureList == [] or CompressionDataList == []:
        ReadDataFromMainJson(extractedARProjFol)

    buildMainJsonPath = os.path.join(extractedBuildFolPath, MAINJSON_FILENAME)
    fileHandle = open(buildMainJsonPath, 'r')
    buildMainJsonContent = fileHandle.read()
    fileHandle.close()

    buildMainJsonDict = json.loads(buildMainJsonContent)

    buildTextureDataList = buildMainJsonDict[JSON_CHILDREN_NAME][7][JSON_CHILDREN_NAME]

    # Read Build JSON file to read texture data because
    # fileName is build's main Json and ARProj's main Json do not match

    buildTextureList = []
    for item in buildTextureDataList:
        if item['modelName'] == JSON_TEX_NAME:
            buildTextureList.append(item)

    # Find 'fileName' of an image in mainJson of ARProj and Build
    matchInfoDict = {}
    for i in xrange(len(TextureList)):
        name = TextureList[i][JSON_NAME_NAME]
        mainFileName = TextureList[i]['assetLocator']
        buildFileName = ""
        for j in xrange(len(buildTextureList)):
            if buildTextureList[j][JSON_NAME_NAME] == name:
                buildFileName = buildTextureList[j][JSON_FILE_NAME]
                break

        matchInfoDict[mainFileName] = buildFileName

    # Read Max Size settings for all textures in ARProj's main Json
    # Resize image files in Uncompressed Build to half of the size set as max Size in AR studio project.
    #     (Because this image file is uncompressed we want to set it as half of
    #      minimum size ( mix(ios, android)) defined in Json file/AR-proj)

    # 0 = 1024x1024
    # 1 = 512x512
    # 2 = 256x256
    # 3 = 128x128
    # 4 = 64x64
    # 5 = 32x32

    texSizes = []
    for itemTex in TextureList:
        texIdentifier = itemTex[JSON_IDENTIFIER_NAME]
        imagePath = os.path.join(extractedARProjFol, itemTex['assetLocator'])
        itemTexMaxSize = -1
        if not ('LUT' in itemTex[JSON_NAME_NAME]):
            itemTexMaxSize = FindImageSizePresetNum(imagePath)
            for itemCompression in CompressionDataList:
                if 'textureName' in itemCompression:
                    if texIdentifier in itemCompression['textureName']:
                        if itemTexMaxSize < itemCompression['maxResolution']:
                            itemTexMaxSize = itemCompression['maxResolution']

        texSizes.append(itemTexMaxSize)

    size = [1024, 512, 256, 128, 64, 32, 16]
    print "\n\n\nUncompressed Image Files : \n\n"
    for i in xrange(len(TextureList)):
        buildFileName = matchInfoDict[TextureList[i][JSON_ASSETLOCATOR_NAME]]
        filePath = os.path.join(extractedBuildFolPath, buildFileName)

        if not os.path.isfile(filePath):
            print "Image file not found : " + filePath
            continue
        else:
            # Leave LUT files as it is
            #  If texSizes[i] = -1 then it LUT and dont resize it
            if texSizes[i] >= 0:
                # If no compression setting is applied on texture i.e texSizes[i] = 0
                # in that case texture might not be a square texture.
                #    - If texture is square then resize it to half
                if texSizes[i] == 0:
                    imageSize = FindImageSize(filePath)
                    ResizeImageFile(filePath, imageSize[0] / 2, imageSize[1] / 2)

                halfOfCompressedFileSize = size[texSizes[i]] / 2
                if size[texSizes[i]] < 32:
                    halfOfCompressedFileSize = size[texSizes[i]]

                log += "File Resized : " + filePath + \
                    " : " + str(size[texSizes[i]]) + "\n"
                
                ResizeImageFile(filePath, halfOfCompressedFileSize,
                                halfOfCompressedFileSize)

    print log


def FindImageSize(imagePath):
    image = Image.open(imagePath)
    return image.size


def FindImageSizePresetNum(imagePath):
    # 0 = 1024x1024
    # 1 = 512x512
    # 2 = 256x256
    # 3 = 128x128
    # 4 = 64x64
    # 5 = 32x32
    size = FindImageSize(imagePath)
    maxDimension = size[1]
    if size[0] > size[1]:
        maxDimension = size[0]
    if maxDimension == 1024:
        return 0
    elif maxDimension == 512:
        return 1
    elif maxDimension == 256:
        return 2
    elif maxDimension == 128:
        return 3
    elif maxDimension == 64:
        return 4
    elif maxDimension == 32:
        return 5
    # this size does not exist in AR-studio project
    # this is just to differentiate the value to know
    # the size
    elif maxDimension == 16:
        return 6


def ResizeImageFile(filePath, width, height):
    image = Image.open(filePath)
    image = image.resize((width, height), Image.ANTIALIAS)
    image.save(filePath)


def OptimizeArProjectFile(projectFilePath, optimize_materials=False, optimize_textures=True, optimize_fbxs=True, optimize_prefabs=True):
    if not os.path.isfile(projectFilePath):
        print "Project file not found : " + projectFilePath
        return
        
    extractedARProjFol = ExtractARProject(projectFilePath)
    FindUnusedFilesInARProj(extractedARProjFol, optimize_materials=optimize_materials,
                            optimize_textures=optimize_textures, optimize_fbxs=optimize_fbxs, optimize_prefabs=optimize_prefabs)
    ConstrainMaxImageSize(extractedARProjFol)
    PackFolderToARProject(extractedARProjFol)


def OptimizeCompressedBuild(arprojectFilePath, uncompressedBuildPath):
    """ This function is used to optimize Uncompressed-build size.
        Pre-requisite and : Set texture setting in AR-studio to bring build sizes under 2mb
        Export all the builds then you are ready to run this step
    """
    if not os.path.isfile(arprojectFilePath):
        print "Project file not found : " + arprojectFilePath
        return
    if not os.path.isfile(uncompressedBuildPath):
        print "Uncompressed build file not found : " + uncompressedBuildPath
        return
    
    extractedARProjFol = ExtractARProject(arprojectFilePath)
    extractedUncompressedBuildFol = ExtractARProject(uncompressedBuildPath)
    ResizeImageFilesBasedOnProjSettings(
        extractedARProjFol, extractedUncompressedBuildFol)
    PackFolderToARProject(extractedUncompressedBuildFol, BUILD_EXT)


# Step 1 : Optimize AR-Project File
# ProjectFilePath = "/Users/chayan/Dropbox (Facebook)/Instagram Designs/0000 - Creative Lab/Design/FaceFilters/Mermaid/MK_Mermaid_R20_v08-WIP-with-segmentation.fbfxproj"
# OptimizeArProjectFile(ProjectFilePath, optimize_materials=False, optimize_textures=True,
#                       optimize_fbxs=True, optimize_prefabs=True)


# Step 2 : Optimize Un-compressed Build File
# OptimProjectFilePath = "/Users/chayan/AR_Studio/TestFiles/LocationGlasses/under_2mb.fbfxproj"
# UncompressedBuildPath = "/Users/chayan/AR_Studio/TestFiles/LocationGlasses/build/under_2mb@uncompressed.arfx"
# OptimizeCompressedBuild(OptimProjectFilePath, UncompressedBuildPath)


PackFolderToARProject("/Users/chayan/Dropbox (Facebook)/Instagram Designs/0000 - Creative Lab/Design/FaceFilters/Bunny/build/bunny_v24 copy")