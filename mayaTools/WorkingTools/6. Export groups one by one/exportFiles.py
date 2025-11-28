from maya.OpenMayaAnim import MAnimControl
import maya.OpenMaya as OpenMaya
import maya.cmds as cmds
import maya.mel as mel
import os,sys,pdb


def rootObjects():
    objects = []
    mIt = OpenMaya.MItDag(OpenMaya.MItDag.kBreadthFirst)
    while(not mIt.isDone()):
        objectName = OpenMaya.MFnDependencyNode(mIt.currentItem()).name()
        # ignore default objects of the scene
        if (objectName != 'world') and (objectName != 'groundPlane_transform') and (objectName != 'Manipulator1') and (objectName != 'UniversalManip') and (objectName != 'CubeCompass') and (objectName != 'persp') and (objectName != 'top') and (objectName != 'front') and (objectName !='groundPlane') and (objectName != 'side'):
            fullPathName = OpenMaya.MFnDagNode(mIt.currentItem()).fullPathName()
            objects.append(fullPathName)
        if mIt.depth()>1:
            break
        mIt.next()
    return objects

def exportObjects(objects):
    exportObjects = []
    for i in xrange(len(objects)):
        # uppercase F
        if "_F" in objects[i]:    
            exportObjects.append(objects[i])
    return exportObjects
    

def deleteAllBesides(exportObjects,groupName):
    mObject = OpenMaya.MObject()
    mSelectionList = OpenMaya.MSelectionList()
    for i in xrange(len(exportObjects)):
        if exportObjects[i] != groupName:
            mSelectionList.add(exportObjects[i])
    mIter = OpenMaya.MItSelectionList(mSelectionList)
    mDagMod = OpenMaya.MDagModifier()
    while( not mIter.isDone() ):
        mObject = OpenMaya.MObject()
        mIter.getDependNode(mObject)
        mDagMod.deleteNode(mObject)
        mIter.next()
    mDagMod.doIt()

    
def exportObjectsToMMA(filePath=None):  
    print "Export MMA : " + filePath    
    #create path if one doesn't exist    
    dir = filePath.replace("\\","/").rsplit("/",1)[0]
    if not os.path.exists(dir):
        os.makedirs(dir)   
    alpineOptions = "-exportSkeleton=true;-exportSkinningData=true;-jointPrefix=def_;-hardpointPrefix=hpj_;-skeletonSegment=;-exportLODs=true;-exportBlendShapes=true;"
    alpineOptions += "-onlySkinnedGeometry=false;-mergeMeshes=false;-export2DOrder=true;-genBumpSpec=false;-useDebugTextures=false;-mergeBlendShapeTargets=false;"
    alpineOptions += "-exportNormals=true;-exportTangents=true;-exportBinormals=false;-exportColors=true;-encodeNormals=2;-encodeTangents=2;-encodeBinormals=2;"
    alpineOptions += "-encodeUVs=2;-encodeColors=2;-encodeWeights=2;-tolerance=0.001;-tempDirectory=C:/Temp/;-png2atfPath=Z:/Art_Tools/bin/png2atf.exe;-frameSkip=0;"
    alpineOptions += "-startFrame=-1;-endFrame=-1;-fileCompression=1;-exportingScale=4;-textureCompression=3;-atfBlockCompression=false;-atfQuantization=30;-atfFlex=0;"
    alpineOptions += "-pvrBPP=1;-pvrQuality=4;-pvrDoDither=false;-etcQuality=1;-etcDoDither=false;-dxtDoDither=false;-animationTransform=1;-generateMipmaps=false;"
    cmds.file(filePath,force=True,typ="Alpine Animation",pr=True,ea=True,options=alpineOptions)
    
    
def exportObjectsToMMF(filePath):
    print "Export MMF : " + filePath   
    #create path if one doesn't exist    
    dir = filePath.replace("\\","/").rsplit("/",1)[0]
    if not os.path.exists(dir):
        os.makedirs(dir)    
    
    alpineOptions ="-exportSkeleton=true;-exportSkinningData=true;-jointPrefix=def_;-hardpointPrefix=hpj_;-skeletonSegment=;-exportLODs=true;"
    alpineOptions +="-exportBlendShapes=true;-onlySkinnedGeometry=false;-mergeMeshes=false;-export2DOrder=true;-genBumpSpec=false;-useDebugTextures=false;"
    alpineOptions +="-mergeBlendShapeTargets=false;-exportNormals=true;-exportTangents=true;-exportBinormals=false;-exportColors=true;-encodeNormals=2;"
    alpineOptions +="-encodeTangents=2;-encodeBinormals=2;-encodeUVs=2;-encodeColors=2;-encodeWeights=2;-tolerance=0.001;"
    alpineOptions +="-tempDirectory=C:/Temp/;-png2atfPath=Z:/Art_Tools/bin/png2atf.exe;-frameSkip=0;-startFrame=-1;-endFrame=-1;"
    alpineOptions +="-fileCompression=1;-exportingScale=4;-textureCompression=3;-atfBlockCompression=false;-atfQuantization=30;"
    alpineOptions +="-atfFlex=0;-pvrBPP=1;-pvrQuality=4;-pvrDoDither=false;-etcQuality=1;-etcDoDither=false;-dxtDoDither=false;-animationTransform=1;-generateMipmaps=false;"
    cmds.file(filePath, force=True, options=alpineOptions, typ="Alpine Model", pr=True, ea=True)



def setAnimationTimeline(startFrame,endFrame):   
    startFrame = int(startFrame)
    endFrame = int(endFrame)
    MAnimControl.setAnimationStartTime(OpenMaya.MTime(startFrame))
    MAnimControl.setAnimationEndTime(OpenMaya.MTime(endFrame))
    MAnimControl.setMinMaxTime(OpenMaya.MTime(startFrame),OpenMaya.MTime(endFrame))   


def generateReportFile(filePath):
    dir = filePath.replace("\\","/").rsplit("/",1)[0]
    if not os.path.exists(dir):
        os.makedirs(dir)
    fileHandle = open(filePath,"w")
    return fileHandle


def organizeMmtFiles(dir):
    ipadFolder = dir + "\\ipad"
    webLarge = dir + "\\webLarge"
    if not os.path.exists(ipadFolder):
        os.makedirs(ipadFolder)
    if not os.path.exists(webLarge):
        os.makedirs(webLarge)
    for (path, dirs, files) in os.walk(dir):
        for i in xrange(len(files)):
            if ".pvr.mmt" in files[i]:
                srcPath = path + "\\" + files[i]
                if (srcPath != ipadFolder + "\\"+files[i]):
                    shutil.move(srcPath, ipadFolder+"\\"+files[i])
            if ".atf.mmt" in files[i]:
                srcPath = path + "\\" + files[i]
                print files[i]
                if (srcPath != webLarge+ "\\"+files[i]):
                    shutil.move(srcPath, webLarge+ "\\"+files[i])


    

def exportOnebyOne():    
    scenePath = cmds.file(sn=True,q=True)
    sceneName = scenePath.rsplit("/",1)[-1].split(".")[0]
    baseDir = scenePath.rsplit("/",1)[0]
    exportDir = baseDir + "/" + sceneName
    exportObj = exportObjects(rootObjects())
    os.environ['MAYA_TESTING_CLEANUP'] = '0'
    reportfile = exportDir + "/" + sceneName + ".txt"
    fileHandle = generateReportFile(reportfile)
    fileHandle.close()
    for i in xrange(len(exportObj)):
        fileHandle = open(reportfile,"a")
        fileHandle.write(exportObj[i] + " exporting -----" + "\r\n")
        try:
            assetName,frame = exportObj[i].split("_F")
            assetName = assetName.split("|")[-1]
            mmfFilePath = exportDir + "/" + assetName +"/" + assetName + ".mmf"
            mmaFilePath = exportDir + "/" + assetName +"/" + assetName + ".mma"
            #print("MMF : " +mmfFilePath )
            #print("MMA : " +mmaFilePath )
            deleteAllBesides(rootObjects(),exportObj[i])
            setAnimationTimeline(0,frame)
            #mel.eval("cleanUpScene 1;")
            mel.eval("MLdeleteUnused();")
            cmds.confirmDialog(message= "exporting: "+assetName, button="ok")
            exportObjectsToMMF(mmfFilePath)
            exportObjectsToMMA(mmaFilePath)
            print exportObj[i] + " exported"
            fileHandle.write(exportObj[i] + " exported" + "\r\n")
            fileHandle.close()
            cmds.file(scenePath,open=True,force=True)
        except:
            print exportObj[i] + " not exported"
            fileHandle.write(exportObj[i] + " not exported"+ "\r\n")
            fileHandle.close()
            
exportOnebyOne()
