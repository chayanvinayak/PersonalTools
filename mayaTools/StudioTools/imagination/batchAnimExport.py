##batchAnimExport.py, works with VRP_batchAnimationExport
##Written by Kristin Weeks 2-12

def batchAnimExport():

  import maya.cmds as cmds
  
  finishedList = []
  missingFiles =[]
  sceneList = []
  sceneList = selectedExports()
  for scene in sceneList:
      a,b,c,d,e,g,h = scene
      sceneName = cmds.file(query = True, sn = True)
      infield = cmds.textFieldButtonGrp("inField", query = True, text = True)
      outfield = cmds.textFieldButtonGrp("outField", query = True, text = True)
      if sceneName != (infield + '/' + b):
          if cmds.file((infield + '/' + b), query=True, exists=True):
              print b + " exists."
              cmds.file( (infield + '/' + b), force = True, open = True )
          else:
              print b + " does not exist"
              missingFiles.append(b)
              continue
      cmds.playbackOptions(min=e, max=g)
      exportScale = cmds.checkBox ("scaleCheck", query = True, value =True)
      if exportScale:
        exportingScale = "2"
      else:
        exportingScale = "4"
      cmds.file ( (outfield + '/' + a), force = True, type = "Alpine Animation", pr = True, ea = True, options = ("-exportSkeleton=false;-exportSkinningData=false;-jointPrefix=" + c + ";-hardpointPrefix=;-skeletonSegment=;-exportLODs=false;-exportBlendShapes=true;-onlySkinnedGeometry=false;-mergeMeshes=false;-genBumpSpec=false;-useDebugTextures=false;-mergeBlendShapeTargets=true;-exportNormals=true;-exportTangents=true;-exportBinormals=false;-exportColors=false;-encodeNormals=2;-encodeTangents=2;-encodeBinormals=2;-encodeUVs=2;-encodeColors=2;-encodeWeights=2;-tolerance=0.001;-tempDirectory=C:/Temp/;-png2atfPath=C:/Workspaces/Flash3D/atf/bin/Win/png2atf.exe;-frameSkip=" + d + ";-startFrame=0;-endFrame=" + str(int(g) - int(e)) + ";-exportingScale=" + exportingScale + ";-textureCompression=1;"))
      finishedList.append(a)  
          
  print "The following files:"
  for each in finishedList:
      print each + ".mma"
  print "Were successfully saved to " + outfield 
  if len(missingFiles) > 0:
        for missing in missingFiles:
          print missing
        print ("Not found in " + infield)

def batchCameraCreate():

  import maya.cmds as cmds
  import os  
  
  finishedList = []
  missingFiles =[]
  notCheckedOut = []
  sceneList = []
  sceneList = selectedExports()
  for scene in sceneList:
      a,b,c,d,e,g,h = scene
      sceneName = cmds.file(query = True, sn = True)
      infield = cmds.textFieldButtonGrp("inField", query = True, text = True)
      if sceneName != (infield + '/' + b):
          if cmds.file((infield + '/' + b), query=True, exists=True):
            if not os.access((infield + '/' + b), os.W_OK ):
                notCheckedOut.append(b)
                continue
            else:
                cmds.file( (infield + '/' + b), force = True, open = True )
                makeMovieCamera()
                cmds.file( force = True, save = True )
                finishedList.append(b) 
                print "saved with camera"
          else:
              missingFiles.append(b)
              continue          
  print "shotCam was added to the following files:"
  for each in finishedList:
      print each
  print "These files need to be checked out before adding shotCam:"
  for each in notCheckedOut:
      print each
  if len(missingFiles) > 0:
        print ("Not found in " + infield)
        for missing in missingFiles:
          print missing
       
                
def makeMovieCamera():
    import maya.cmds as cmds
    import maya.mel as mel
    cmds.currentUnit( linear='m' )
    cam = 'shotCam'
    if cmds.objExists(cam) == 1:
        cmds.select(cam, replace = True)
    else:
        cams = cmds.camera(hfa = 1, vfa = 0.75, fl = 35, displayResolution = 1)
        cam = cmds.rename(cams[0], cam)
        cmds.xform(cam, ws=True, t=(0.762, 2.134, 3.962), ro=(-14.5, 11, 0))
        cmds.camera(cam, e=True, displayFilmGate=False, displayResolution=False, overscan=1.0)
        panels = ['modelPanel4', 'modelPanel3', 'modelPanel2', 'modelPanel1']
        check = 0
        for eachPanel in panels:
                if cmds.modelPanel(eachPanel, exists=True) and check == 0:
                    mel.eval('modelEditor -e -allObjects 0 ' + eachPanel + ';')
                    mel.eval('modelEditor -e -polymeshes true ' + eachPanel + ';')
                    mel.eval('modelEditor -e -hud true ' + eachPanel + ';')
                    print ('lookThroughModelPanelClipped ' + cam + ' ' + eachPanel + ' 0.001 1000;')
                    mel.eval('lookThroughModelPanelClipped ' + cam + ' ' + eachPanel + ' 0.001 1000;')
                    print "camera looking at " + eachPanel
                    check += 1
                else:
                    continue
                    
def makeMpCamera():
    import maya.cmds as cmds
    import maya.mel as mel
    cmds.currentUnit(linear='meter')
    cam = ['MPCam', 'MPCamShape']
    if cmds.objExists(cam[0]) == 1:
        cmds.select(cam[0], replace = True)    
    else:
        cam = cmds.camera(name='MPCam')
        cam[0] = cmds.rename(cam[0], 'MPCam')
        cam[1] = cmds.listRelatives(cam[0], s=True)[0]
        cmds.xform(cam[0], ws=True, ro=(-30,0,0))
        cmds.setAttr(cam[1] + '.orthographic', 1)
        cmds.setAttr(cam[1] + '.orthographicWidth', 3.72)        
        cmds.setAttr(cam[0]+'.tx', -0.006)
        cmds.setAttr(cam[0]+'.ty', 0.86)
        cmds.setAttr(cam[0]+'.tz', 0.831)
        cmds.setAttr(cam[0]+'.nearClipPlane', 0.001)
        cmds.camera(cam[0], e=True, displayFilmGate=True, displayResolution=False, overscan=1.0)                
        panels = ['modelPanel4', 'modelPanel3', 'modelPanel2', 'modelPanel1']
        check = 0
        mel.eval('lookThroughModelPanelClipped MPCam modelPanel2 0.001 1000;')        
        mel.eval('modelEditor -e -allObjects 0 modelPanel2;')
        mel.eval('modelEditor -e -polymeshes true modelPanel2;')
        mel.eval('modelEditor -e -hud true modelPanel2;')

def batchMovieMaker():

  import maya.cmds as cmds
  import os
  import maya.mel as mel
  
  finishedList = []
  missingFiles =[]
  sceneList = []
  sceneList = selectedExports()
  for scene in sceneList:
      a,b,c,d,e,g,h = scene
      sceneName = cmds.file(query = True, sn = True)
      infield = cmds.textFieldButtonGrp("inField", query = True, text = True)
      outfield = cmds.textFieldButtonGrp("outField", query = True, text = True)
      if sceneName != (infield + '/' + b):
          if cmds.file((infield + '/' + b), query=True, exists=True):
              print b + " exists."
              cmds.file( (infield + '/' + b), force = True, open = True )
          else:
              print b + " does not exist"
              missingFiles.append(b)
              continue
      movie = infield + '/movies/' + a
      #print movie
      cmds.playbackOptions( min = int(e), max = int(g) )
      cameraCheck = cmds.checkBox("mpCamCheck", query = True, value = True)
      if cameraCheck:
        makeMpCamera()
        mel.eval("lookThroughModelPanelClipped MPCam modelPanel2 0.001 1000;")
      else:
        makeMovieCamera()
        mel.eval("lookThroughModelPanelClipped shotCam modelPanel2 0.001 1000;")
      cmds.playblast(format ='avi', filename = movie, sequenceTime = 0, clearCache = 1, viewer = 0, showOrnaments = 0, fp = 4, percent = 100, compression = 'none', quality = 100, widthHeight = (480, 360))
      #compression = int((cmds.intSliderGrp('vrbae_compressionSlider', query=True, value=True) /100.0) * 20000000)
      command = 'Z:/Art_Tools/imaging/ffmpeg/bin/ffmpeg -i "' + movie + '.avi" -y'
      #if compression < 100:
      command += ' -vcodec mpeg4 -b:v 1200k -flags +aic+mv4 -trellis 2 -cmp 2 -subcmp 2 -g 300' #+ str(compression + 1)
      command += ' "' + movie + '.mp4"'
      os.system(command)
      # os.remove(movie + '.avi')
      # cmds.file ( (outfield + '/' + a), force = True, type = "Alpine Animation", pr = True, ea = True, options = ("-exportSkeleton=true;-exportSkinningData=false;-jointPrefix=" + c + ";-hardpointPrefix=hpj_;-skeletonSegment=;-exportLODs=false;-exportBlendShapes=true;-onlySkinnedGeometry=false;-mergeMeshes=false;-compressTextures=false;-genBumpSpec=false;-compressBumpSpec=true;-useDebugTextures=false;-mergeBlendShapeTargets=true;-exportNormals=true;-exportTangents=false;-exportBinormals=false;-exportColors=false;-encodeNormals=2;-encodeTangents=2;-encodeBinormals=2;-encodeUVs=2;-encodeColors=2;-encodeWeights=2;-tolerance=0.001;-tempDirectory=C:/Temp/;-png2atfPath=C:/Workspaces/Flash3D/atf/bin/Win/png2atf.exe;-frameSkip=" + d + ";-startFrame=" + e + ";-endFrame=" + g + ";-exportingScale=2;-checkParentForAnimation=" + h + ";"))
      
      finishedList.append(a)  
          
  print "The following files:"
  for each in finishedList:
      print each + ".avi"
  print "Were successfully saved to " + infield + '/movies' 
  if len(missingFiles) > 0:
        for missing in missingFiles:
          print missing
        print ("Not found in " + infield)

def readTxtFile():

  import maya.cmds as cmds

  txtFile = cmds.textFieldButtonGrp("txtField", query = True, text = True)
  with open(txtFile, 'r') as f:
      lines = f.readlines()
  outputFiles = []
  inputFiles = []
  jointPrefixes = []
  skipValues = []
  startFrames = []
  endFrames = []
  parentAnim = []
  scrollListFiles = []
  for line in lines:  
      rangeData = line.split(':')
      if len(rangeData) != 7:
          continue
      outputFiles.append(rangeData[0])
      inputFiles.append(rangeData[1])
      jointPrefixes.append(rangeData[2])
      skipValues.append(rangeData[3])
      startFrames.append(rangeData[4])
      endFrames.append(rangeData[5])
      parentAnim.append(rangeData[6])
      sceneList = zip(outputFiles, inputFiles, jointPrefixes, skipValues, startFrames, endFrames, parentAnim)
  return sceneList        
        
def readTxtFilePopulate():

  import maya.cmds as cmds

  txtFile = cmds.textFieldButtonGrp("txtField", query = True, text = True)
  with open(txtFile, 'r') as f:
      lines = f.readlines()
  outputFiles = []
  startFrames = []
  endFrames = []
  scrollListFiles = {}
  for line in lines:  
    if line.startswith('<<'):
        category = line[2:-2]
        outputFiles = []
        startFrames = []
        endFrames = []
    else:
          rangeData = line.split(':')
          if len(rangeData) != 7:
              continue
          outputFiles.append(rangeData[0])
          startFrames.append(rangeData[4])
          endFrames.append(rangeData[5])
          scrollListFiles[category] = tuple(zip(outputFiles, startFrames, endFrames))
  return scrollListFiles

def populateCatField():
  
  import maya.cmds as cmds
  
  scrollListFiles = readTxtFilePopulate()
  cmds.textScrollList("categories", edit=True, ra=True)
  for eachKey in scrollListFiles:
      cmds.textScrollList("categories", edit=True, append = eachKey)   
      
def populateTxtField():
  
  import maya.cmds as cmds
  
  scrollListFiles = readTxtFilePopulate()
  category = cmds.textScrollList("categories", query=True, si=True)
  cmds.textScrollList("inputList", edit=True, ra=True)
  for eachTuple in scrollListFiles[category[0]]:
      output, startFrame, endFrame = eachTuple
      listLine = (output + ' | ' + startFrame + ':' + endFrame)
      cmds.textScrollList("inputList", edit=True, append = listLine)     
      
def selectedExports():
      
  import maya.cmds as cmds
  
  queryList = []
  batchList = []
  listLine = []
  queryList = cmds.textScrollList("inputList", query = True, si = True)
  checkList = readTxtFile()
  for eachLine in queryList:
      listLine = eachLine.split(' | ')
      eachFile = listLine[0]    
      for check in checkList:
          if eachFile in check:
              batchList.append(check)
  return batchList