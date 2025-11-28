######################################
# Club Penguin Hybrid Animation Tool
# matt.antoski@disney.com
#
#######################################
import maya.cmds as cmds
import os
import AlienbrainMaya
import PIL
import json
import cpCamera
import cpGetAS3Folder
import camLib
import decimal
import ficus as fig

user = os.environ.get("USERNAME")
if user == 'currk015':
    user = 'kcurry'

penguinHybridSchema_CONSTANT = 'Z:/pim/Maya/jsonData/hybridAnimationSchema.json' #made up by Matt, you need to replace this with the final one
penguinHybridSchema_CONSTANT = 'C:/Users/%s/Desktop/testAnimationJson.json' % user
penguinAnimationFolder_CONSTANT = 'Z:/pim/Maya/avatars/penguin/animation/Penguin_SpecialAction/'
penguinEffectFolder_CONSTANT = 'Z:/pim/world/effect/penguin/'
penguinMMABuild_CONSTANT = ''
penguinMeshName_CONSTANT = ''
puffleMeshName_CONSTANT = ''

class Cphat():

    def __init__(self):
        """ Creates the cphat stuff """
        self.firstFrame = 0
        self.lastFrame = 0
        self.offsetSlider = None
        self.folder = None
        self.shader = None
        self.texture = None
        self.charMode = 'penguin'

        self.cphat_UI()
        self.cphat_populatePenguinAnimationList()

    def cphat_setSceneUnits(self, timeUnit = 'film'):
        "Function sets the current scene units."
        result = cmds.currentUnit(time=timeUnit, linear='centimeter', updateAnimation = False) 
        return result

    def cphat_getPNGFiles(self):
        "Returns all the pngs in a folder and also the highest and the lowest"
        sourceFiles = []
        print 'self.folder:'
        print type(self.folder)
        print self.folder
        os.chdir(self.folder)
        print 'changed directory sucessfully!' #DELETE
        for files in os.listdir("."):
            if files.endswith(".png"):
                sourceFiles.append(files)
        #grab the first and last file in the folder to determine the frame numbers, use .split
        highest, lowest = 0, 100000
        print 'trying to split source files' #DELETE
        for f in sourceFiles:
            name = f.split('.')[-2]
            # Frame numbers are the last four digits of the filename
            num = int(name[-4:])
            if num < lowest:
                lowest = num
            elif num > highest:
                highest = num
        print 'splitting worked!' #DELETE

        sourceFiles.sort(reverse=False)

        self.firstFrame = lowest
        self.lastFrame = highest

        # Currently returning strings of the highest and lowest because the existing code seems to want that
        # I may want to change
        print 'the source files are:', sourceFiles #DELETE
        return sourceFiles

    def cphat_getImagePlaner(self):
        "creates an image plane for the effect animation sequence"
        from PIL import Image

        if cmds.objExists('effectsPlane'):
            cmds.delete('effectsPlane')

        # Set slider value to start frame
        cmds.intSliderGrp(self.offsetSlider, e = True, v = int(self.firstFrame))

        #get the image dimensions using PIL
        sourceFiles = self.cphat_getPNGFiles()[0]
        img = Image.open(sourceFiles)
        imageWidth, imageHeight = img.size
        imagePlane = cmds.polyPlane(name='effectsPlane',width=0.0078125, height=0.0078125)
        cmds.setAttr('effectsPlane.scaleX', (imageWidth*100))
        cmds.setAttr('effectsPlane.scaleZ', (imageHeight*100))
        cmds.setAttr((imagePlane[0]+".rx"), 60)
        cmds.setAttr((imagePlane[0]+".ty"), (imageHeight/2))

        # Store the texture node in an attribute 
        cmds.addAttr('effectsPlane', ln = 'textureNode', dt = 'string')
        cmds.setAttr('effectsPlane.textureNode', self.texture, type = 'string')

        # Set the pivot point to the center bottom of the plane
        # cmds.currentUnit(l = 'centimeter')
        newPiv = cmds.xform('effectsPlane.vtx[5]', q = True, t = True, ws = True)
        cmds.xform('effectsPlane', pivots = newPiv, ws = True)
        cmds.makeIdentity('effectsPlane', apply = True, t = 1, r = 1, s = 1, n = 0)

        # Set the Start Frame slider to the saved value
        newStart = self.data[self.charMode].anims[self.animsDict[self.currentFilename]].spawnedSprite.showFrame
        if newStart:
            cmds.intSliderGrp(self.offsetSlider, e = True, v = int(newStart))
            self.shiftKeyframes(val = int(newStart))

        cmds.select(imagePlane)
        cmds.hyperShade(assign=self.shader)
        cmds.select(imagePlane, d=True)

    def cphat_getShader(self):
        "creates the shader for the effect animation plane"
        sourceFiles = self.cphat_getPNGFiles()

        sourceFiles.sort(reverse=False)
        firstFile = sourceFiles[0]
        lastFile = sourceFiles[-1]
        firstFrameBuffer = firstFile.split(".")[0]
        lastFrameBuffer = lastFile.split(".")[0]

        #create a lambert shader
        shaderName = (firstFrameBuffer.replace(str(self.firstFrame),'')+"_shader")
        textureName = (firstFrameBuffer.replace(str(self.firstFrame),'')+"_texture")
        if cmds.objExists(shaderName):
            cmds.delete(shaderName)
            cmds.delete(textureName)
        self.shader = cmds.shadingNode('lambert',asShader=True,name=shaderName)
        self.texture = cmds.shadingNode('file',asTexture=True,name=textureName)
        
        # Setting up an attribute to store the length of the animation - used for
        # interactive slider functionality
        fDiff = int(self.lastFrame) - int(self.firstFrame)
        cmds.addAttr(self.texture, ln = 'frameDiff', at = 'byte')
        cmds.setAttr(self.texture + '.frameDiff', fDiff)
        cmds.setAttr(self.texture + '.fileTextureName', (self.folder+firstFile),type='string')
        #connect file to lambert shader
        cmds.connectAttr(self.texture+'.outColor',self.shader+'.color')
        cmds.connectAttr(self.texture+'.outTransparency',self.shader+'.transparency')
        #Animation setup
        # Set proper frame rate
        cmds.currentTime(int(self.firstFrame))
        cmds.setAttr(self.texture+'.frameExtension', int(self.firstFrame))
        cmds.setKeyframe(self.texture+'.frameExtension', itt = 'linear', ott = 'linear')
        cmds.keyTangent(self.texture + '.frameExtension', e = True, itt = 'linear', ott = 'linear')
        cmds.currentTime(int(self.lastFrame))
        cmds.setAttr(self.texture+'.frameExtension', int(self.lastFrame))
        cmds.setKeyframe(self.texture+'.frameExtension', itt = 'linear', ott = 'linear')
        cmds.keyTangent(self.texture + '.frameExtension', e = True, itt = 'linear', ott = 'linear')
        cmds.setAttr(self.texture+'.useFrameExtension', 1)
        cmds.playbackOptions(maxTime=self.lastFrame)

    def chpat_getJsonFileData(self):
        "returns the data within a json file"
        if not os.path.exists(penguinHybridSchema_CONSTANT):
            try:
                AlienbrainMaya.getLatest(penguinHybridSchema_CONSTANT)
            except:
                print '### ERROR: %s does not exist'%penguinHybridSchema_CONSTANT

        self.data=fig.Tree(penguinHybridSchema_CONSTANT)

    def getJsonFileData(self, junk):
        """ Currently gets the temporary json """

        # DELETE THIS

        testJson = 'C:/Users/drakc012/Desktop/testAnimationJson.json'
        if not os.path.exists(testJson):
            print 'ERROR: Fake json file does not exist!!!'

        self.fake = fig.Tree(testJson, meta = False)
        self.fake.show()

        self.populateExport()

    def cphat_populatePenguinEffectList(self):
        "populate the penguin effect text scroll list from entries in the JSON file"
        cmds.textScrollList('TS_penguinEffectItems', edit=True, removeAll=True)
        self.chpat_getJsonFileData()
        effectItemBuffer = ''
        for each in self.data.penguin.anims:
            animationFileName = self.data.penguin.anims[each]["sourceFile"]
            imagePath = self.data.penguin.anims[each].spawnedSprite["ImagePath"]

            currentAnim = cmds.textScrollList('TS_penguinAnimationItems', query=True, si=True)[0]
            print 'currentAnim:', currentAnim
            print 'animationFileName:', animationFileName
            if str(currentAnim) == animationFileName:
                #extract the name from imagePath
                effectItemBuffer = imagePath.split("/")
                effectItem = effectItemBuffer[len(effectItemBuffer)-1]
                cmds.textScrollList('TS_penguinEffectItems', edit=True, append=effectItem )
                break

    def cphat_populatePenguinAnimationList(self):
        "populate the penguin animation text scroll list from entries in the JSON file"
        self.chpat_getJsonFileData()

        self.animsDict = {}

        print self.data
        for key, each in self.data.penguin.anims.iteritems():
            print 'each:', each
            each.show()
            animationFileName = each["sourceFile"]
            self.animsDict[animationFileName] = key
            cmds.textScrollList('TS_penguinAnimationItems', edit=True, append=animationFileName)

    def cphat_setGlobalOptionVars(self, objects, filePath):
        "Create an info node for the imported object"
        cmds.optionVar(rm=('avatar_filePath','avatar_objects'))

        cmds.optionVar(stringValue=('avatar_filePath', filePath))
        for obj in objects:
            cmds.optionVar(stringValueAppend=('avatar_objects', obj))

    def cphat_getAnimationObjectsOV(self):
        "Returns the initial animation objects"
        objects = cmds.optionVar(query='avatar_objects')
        return objects

    def cphat_getFilePathOV(self):
        "Returns the file path of the animated avatar"
        filepath = cmds.optionVar(query='avatar_filePath')
        return filepath

    def cphat_getEffectFolder(self, effect):
        "Returns the effect folder"
        folder = penguinEffectFolder_CONSTANT+effect+'/PNG/FRAMES'
        print 'folder:', folder
        directory = []
        for root, dirs, files in os.walk(folder):
            if dirs:
                directory.append(dirs)
        print 'directory:', directory #DELETE
        if directory == []:
            return (folder+'/')
        if directory[0][0]:
            effectFolder = folder+'/'+directory[0][0]
        else:
            effectFolder = folder+'/'+directory[0]
        return (effectFolder +'/')

    def cphat_importSelected(self, junk):
        "main function to import the selected items in the text scroll lists"
        # New scene
        cmds.file(new=True,force=True)

        self.cphat_setSceneUnits('ntsc')
        
        selectedAnimationItemBuffer = cmds.textScrollList('TS_penguinAnimationItems', query=True, si=True)
        selectedEffectItem = cmds.textScrollList('TS_penguinEffectItems', query=True, si=True)

        self.currentFilename = selectedAnimationItemBuffer[0]
        
        selectedAnimationItem = self.currentFilename 

        if selectedAnimationItem:
            try:
                print 'trying to import:', penguinAnimationFolder_CONSTANT+selectedAnimationItem 
                # AlienbrainMaya.getLatest((penguinAnimationFolder_CONSTANT+selectedAnimationItem), showDialog=1)
                importedObjects = cmds.file((penguinAnimationFolder_CONSTANT+selectedAnimationItem),
                                            i=True,
                                            force=True,
                                            preserveReferences = True,
                                            returnNewNodes=True,
                                            loadReferenceDepth = "all")
            except:
                print '** ERROR: animation file does not exist'
                cmds.error('animation file doesnt exist on server')

            self.cphat_setGlobalOptionVars(importedObjects,(penguinAnimationFolder_CONSTANT+selectedAnimationItem))
            self.cphat_setSceneUnits('film')

            print 'selectedAnimationItem:', selectedAnimationItem
            print 'buffer:', selectedAnimationItemBuffer
            print 'from dict:', self.animsDict[selectedAnimationItem]
            self.populateExport()

        if selectedEffectItem:
            print "Hit!"
            self.folder = self.cphat_getEffectFolder(selectedEffectItem[0])
            self.cphat_getShader()
            self.cphat_getImagePlaner()
            self.positionPlane()

        #load camera
        cpCamera.getCamera()
        cmds.lookThru('MetaplaceCamera')

        # Unlock stuff
        cmds.setAttr('MetaplaceCameraShape.cameraScale', l = False)
        cmds.setAttr('MetaplaceCamera.translateX', l = False)
        cmds.setAttr('MetaplaceCamera.translateY', l = False)
        cmds.setAttr('MetaplaceCamera.translateZ', l = False)


    def positionPlane(self):
        """ Positions plane to the specified value stored in the json file """

        planePos = self.data.penguin.anims[self.animsDict[self.currentFilename]]['mayaPlanePosition']
        # cmds.xform('effectsPlane', t = planePos, ws = True)
        cmds.setAttr('effectsPlane.translateX', planePos[0] * 100)
        print planePos[0]
        cmds.setAttr('effectsPlane.translateY', planePos[1] * 100)
        print planePos[1]
        cmds.setAttr('effectsPlane.translateZ', planePos[2] * 100)
        print planePos[2]
        print 'trying to position plane at:', planePos

    def cphat_writeAnimationJSON(self):
        print 'cphat_writeAnimationJSON'

    def cphat_writeEffectJSON(self):
        print 'cphat_writeEffectJSON'

    def cphat_saveAvatarAnimation(self, filepath):

        "save the avatar animation back to its proper location"
        filePath = self.cphat_getFilePathOV()
        try:
            AlienbrainMaya.checkOutFile(filePath,showDialog=True)
        except:
            print 'ERROR: unable to checkout %s' %filepath
            cmds.error('ERROR: unable to checkout %s' %filepath)
        objects = self.cphat_getAnimationObjectsOV()
        cmds.select(objects)
        cmds.file(filePath,exportSelected=True, force=True, preserveReferences=True, type="mayaAscii")
        cmds.select(objects, d=True)
        try:
            AlienbrainMaya.checkInFile(filePath)
        except:
            print 'ERROR: unable to checkin %s' %filepath
            cmds.error('ERROR: unable to checkin %s' %filepath)

    def cphat_saveEffectAnimationJSON(self, filename):
        'function placeholder to write the effect to json file. May not be need if using FICUS'
        print ''

    def cphat_exportAvatarAnimation(self):
        "export the avatar animation to mma and place it to appropriate build folders"
        mmaPath = ()
        #check if mma exists
        #getLatest
        #checkout
        #overwrite
        #checkin
        #-------------
        #getLatestJsonFile
        #check out
        #checkForEntry
        #append if doesn't exist
        #check in
        #-------------
        #
        #
        #
        #
        #-------------


    def cphat_tabLayoutUI(self, parentTab):
        "function to create tabs for both penguin and puffle objects"
        #THIS IS INCOMPLETE. Move penguin code from cphat_UI into here.
        cmds.rowColumnLayout(nc=2, parent=parentTab)
        cmds.button(label='Export Animation')
        cmds.button(label='Import Selected', command=self.cphat_importSelected)
        cmds.setParent('..')

        cmds.columnLayout(parent=parentTab)
        cmds.text(font='boldLabelFont', label='Animation Item')
        cmds.textScrollList('TS_puffleAnimationItems', height=100, selectCommand='')
        cmds.setParent('..')

        cmds.columnLayout(parent=parentTab)
        cmds.text(font='boldLabelFont', label='2D Effect Item')
        cmds.textScrollList('TS_puffleEffectItems', height=50)
        cmds.setParent('..')


    def cphat_UI(self):
        """ Creates the ui menu """
        if (cmds.window('cphatWindow', query=True, exists=True)):
            cmds.deleteUI('cphatWindow', window=True)
        cmds.window('cphatWindow', title='Hybrid Animation Tool', mb = True)

        # New window build


        cmds.menuBarLayout()
        cmds.menu('cphatWindowFileMenu', label='File', tearOff=False) 
        cmds.menuItem(label='Save Avatar Animation', parent='cphatWindowFileMenu', command=self.saveAnimation)
        cmds.menuItem(divider=True)
        cmds.menuItem(label='Export Avatar Animation (mma)', parent='cphatWindowFileMenu', command='self.cphat_exportAvatarAnimation()')
        cmds.menuItem(label='Export Animation Json', parent='cphatWindowFileMenu', command=self.writeExport)

        cmds.menu('cphatWindowHelpMenu', label='Help', tearOff=False)
        cmds.menuItem(label='Hybrid Animation Tool Help', parent='cphatWindowHelpMenu', command='' )
        cmds.menuItem(label='About', parent='cphatWindowHelpMenu', command='' )

        cmds.setParent('..')

        cmds.scrollLayout()
        cmds.columnLayout(adj = True)

        cmds.text(font='boldLabelFont', label='Hybrid Animation Tool')

        cmds.rowColumnLayout(nc = 2, w = True)
        cmds.button(label='Import Selected', command=self.cphat_importSelected)
        cmds.text(label = '')
        cmds.setParent('..')

        tabsFrame = cmds.frameLayout(label = 'Animation Tab', collapsable = True, width = 300)
        tabs = cmds.tabLayout(innerMarginWidth=5, innerMarginHeight=5)

        penguinTab = cmds.columnLayout('CL_penguin')
        cmds.text(label='')
        cmds.setParent('..')

        puffleTab = cmds.columnLayout('CL_puffle')
        cmds.text(label='')
        cmds.setParent('..')

        cmds.setParent('..')
        cmds.setParent('..')
        
        toolsFrame = cmds.frameLayout(label = 'Tools', collapsable = True, mw = 5, mh = 5, width = 300)
        cmds.rowLayout(nc = 2)
        cmds.text(label = 'Sprite Start Frame')
        self.offsetSlider = cmds.intSliderGrp(min = -100, max = 100, value = 1, field = True, width = 200, cc = self.shiftKeyframes, dragCommand = self.shiftKeyframes)
        cmds.setParent('..')
        cmds.setParent('..')

        exportFrame = cmds.frameLayout(label = 'Export Options', collapsable = True, mw = 5, mh = 5, collapse = True, width = 300)
        self.populateExportOptions()

        #cphat_tabLayoutUI(puffleTab)

        cmds.columnLayout(parent=penguinTab)
        cmds.text(font='boldLabelFont', label='Animation Item')
        cmds.textScrollList('TS_penguinAnimationItems', height=100, selectCommand=self.cphat_populatePenguinEffectList)
        cmds.setParent('..')

        cmds.columnLayout(parent=penguinTab)
        cmds.text(font='boldLabelFont', label='2D Effect Item')
        cmds.textScrollList('TS_penguinEffectItems', height=50)
        cmds.setParent('..')

        cmds.tabLayout( tabs, edit=True, tabLabel=((penguinTab, 'Penguin'), (puffleTab, 'Puffle')) )

        cmds.showWindow('cphatWindow')
        cmds.window('cphatWindow', edit=True, topLeftCorner=(100,0))
        cmds.window('cphatWindow', edit=True, w=335, h=450)

    def populateExportOptions(self):
        """ Adds ui options to the export frame """

        cmds.rowLayout(nc = 3)
        cmds.text(label = 'Animfile')
        self.animFileField = cmds.textField()
        self.guessPenguinAnimfileButton = cmds.button(label = 'Guess', command = self.guessPenguinAnimfile)
        cmds.setParent('..')

        self.broadcastCB = cmds.checkBox(label = 'Broadcast')

        self.faceCameraCB = cmds.checkBox(label = 'Face Camera')

        self.faceMouseCB = cmds.checkBox(label = 'Face Mouse')

        self.rotatableCB = cmds.checkBox(label = 'Rotatable')

        self.loopCB = cmds.checkBox(label = 'Loop')

        cmds.rowLayout(nc = 2)
        cmds.text(label = 'Start Frame')
        self.startFrameField = cmds.textField()
        cmds.setParent('..')

        cmds.rowLayout(nc = 2)
        cmds.text(label = 'End Frame')
        self.endFrameField = cmds.textField()
        cmds.setParent('..')

        cmds.rowLayout(nc = 2)
        cmds.text(label = 'Anim Icon')
        self.animIconField = cmds.textField()
        cmds.setParent('..')

        cmds.rowLayout(nc = 2)
        cmds.text(label = 'Source File')
        self.sourceFileField = cmds.textField()
        cmds.setParent('..')

        cmds.rowLayout(nc = 3)
        cmds.text(label = 'Source Size')
        self.sourceSizeX = cmds.textField()
        self.sourceSizeY = cmds.textField()
        cmds.setParent('..')

        cmds.rowLayout(nc = 2)
        cmds.text(label = 'Total Sprite Frames')
        self.totalSpriteFrames = cmds.textField()
        cmds.setParent('..')

        cmds.frameLayout(label = 'Required Items', collapsable = True, collapse = True, mw = 5, mh = 5)
        cmds.rowLayout(nc = 3)
        self.reqItemsAdd = cmds.textField(enterCommand = self.addPenguinRequiredItem)
        cmds.button(label = 'Add item', command = self.addPenguinRequiredItem)
        cmds.button(label = 'Remove Selected', command = self.removePenguinRequiredItem)
        cmds.setParent('..')
        self.reqItemsScroll = cmds.textScrollList()
        cmds.setParent('..')

        cmds.frameLayout(label = 'Spawned Items', collapsable = True, collapse = True, mw = 5, mh = 5)
        self.populateSpawnedItems()
        cmds.setParent('..')

        cmds.frameLayout(label = 'Slots to Hide', collapsable = True, collapse = True, mw = 5, mh = 5)
        cmds.setParent('..')

        # Spawned Sprite Options
        cmds.frameLayout(label = 'Spawned Sprite Options', collapsable = True, collapse = True, mw = 5, mh = 5)
        
        cmds.rowLayout(nc = 2)
        cmds.text(label = 'Static File')
        self.staticFileField = cmds.textField()
        cmds.setParent('..')

        cmds.rowLayout(nc = 3)
        cmds.text(label = 'Anim File')
        self.spawnedAnimFileField = cmds.textField()
        self.ssAnimFileButton = cmds.button(label = 'Guess', command = self.guessPenguinSSAnimfile)
        cmds.setParent('..')

        cmds.rowLayout(nc = 3)
        cmds.text(label = 'Anim Def')
        self.animDefField = cmds.textField()
        self.ssAnimDefButton = cmds.button(label = 'Guess', command = self.guessPenguinSSAnimDef)
        cmds.setParent('..')

        cmds.rowLayout(nc = 3)
        cmds.text(label = 'Registration')
        self.registrationXField = cmds.textField()
        self.registrationYField = cmds.textField()
        cmds.setParent('..')

        cmds.rowLayout(nc = 3)
        cmds.text(label = 'Position')
        self.positionXField = cmds.textField()
        self.positionYField = cmds.textField()
        cmds.setParent('..')

        cmds.rowLayout(nc = 1)
        cmds.button(label = 'Get Screen Position', command = self.getPlaneScreenSpace)
        cmds.setParent('..')

        cmds.rowLayout(nc = 2)
        cmds.text(label = 'Show Frame')
        self.showFrameField = cmds.textField()
        cmds.setParent('..')

        cmds.rowLayout(nc = 2)
        cmds.text(label = 'Hide Frame')
        self.hideFrameField = cmds.textField()
        cmds.setParent('..')

        self.spawnedLoopCB = cmds.checkBox(label = 'Loop')
        
        cmds.setParent('..')

        # World Sprite Options
        cmds.frameLayout(label = 'World Sprite Options', collapsable = True, collapse = True, mw = 5, mh = 5)

        cmds.rowLayout(nc = 2)
        cmds.text(label = 'Static File')
        self.worldStaticFileField = cmds.textField()
        cmds.setParent('..')

        cmds.rowLayout(nc = 2)
        cmds.text(label = 'Anim File')
        self.worldAnimFileField = cmds.textField()
        cmds.setParent('..')

        cmds.rowLayout(nc = 2)
        cmds.text(label = 'Anim Def')
        self.worldAnimDefField = cmds.textField()
        cmds.setParent('..')

        cmds.rowLayout(nc = 2)
        cmds.text(label = 'Show Frame')
        self.worldShowFrameField = cmds.textField()
        cmds.setParent('..')

        cmds.rowLayout(nc = 2)
        cmds.text(label = 'Hide Frame')
        self.worldHideFrameField = cmds.textField()
        cmds.setParent('..')

        self.worldLoopCB = cmds.checkBox(label = 'Loop')

        cmds.setParent('..')

    def populateExport(self):
        """ Populates the export stuff """

        js = self.data.penguin.anims[self.animsDict[self.currentFilename]]
        
        cmds.textField(self.animFileField, e = True, tx = js.animFile)
        cmds.checkBox(self.broadcastCB, e = True, v = self.checkInt(js.broadcast))
        cmds.checkBox(self.faceCameraCB, e = True, v = self.checkInt(js.faceCamera))
        cmds.checkBox(self.faceMouseCB, e = True, v = self.checkInt(js.faceMouse))
        cmds.checkBox(self.rotatableCB, e = True, v = self.checkInt(js.rotatable))
        cmds.checkBox(self.loopCB, e = True, v = self.checkInt(js.loop))
        cmds.textField(self.startFrameField, e = True, tx = js.startFrame)
        cmds.textField(self.endFrameField, e = True, tx = js.endFrame)
        cmds.textField(self.animIconField, e = True, tx = js.animIcon)
        cmds.textField(self.sourceFileField, e = True, tx = js.sourceFile)

        cmds.textField(self.sourceSizeX, e = True, tx = js.sourceSize[0])
        cmds.textField(self.sourceSizeY, e = True, tx = js.sourceSize[1])

        cmds.textField(self.totalSpriteFrames, e = True, tx = js.totalSpriteFrames)

        # Populate REQUIRED ITEMS here
        cmds.textScrollList(self.reqItemsScroll, e = True, removeAll = True)
        cmds.textScrollList(self.reqItemsScroll, e = True, append = js.requiredItems)
        # Populate SPAWNED ITEMS here
        # Populate SLOTS TO HIDE here

        cmds.textField(self.staticFileField, e = True, tx = js.spawnedSprite.staticFile)
        cmds.textField(self.spawnedAnimFileField, e = True, tx = js.spawnedSprite.animFile)
        cmds.textField(self.animDefField, e = True, tx = js.spawnedSprite.animDef)
        cmds.textField(self.registrationXField, e = True, tx = js.spawnedSprite.registration.x)
        cmds.textField(self.registrationYField, e = True, tx = js.spawnedSprite.registration.y)
        cmds.textField(self.positionXField, e = True, tx = js.spawnedSprite.position.x)
        cmds.textField(self.positionYField, e = True, tx = js.spawnedSprite.position.y)
        # If the show frame field is different from the sprite start frame, this will overwrite it
        cmds.textField(self.showFrameField, e = True, tx = js.spawnedSprite.showFrame)
        cmds.textField(self.hideFrameField, e = True, tx = js.spawnedSprite.hideFrame)
        cmds.checkBox(self.spawnedLoopCB, e = True, v = self.checkInt(js.spawnedSprite.loop))

        cmds.textField(self.worldStaticFileField, e = True, tx = js.worldSprite.staticFile)
        cmds.textField(self.worldAnimFileField, e = True, tx = js.worldSprite.animFile)
        cmds.textField(self.worldAnimDefField, e = True, tx = js.worldSprite.animDef)
        cmds.textField(self.worldShowFrameField, e = True, tx = js.worldSprite.showFrame)
        cmds.textField(self.worldHideFrameField, e = True, tx = js.worldSprite.hideFrame)
        cmds.checkBox(self.worldLoopCB, e = True, v = self.checkInt(js.worldSprite.loop))

    def guessPenguinAnimfile(self, junk):
        """ Attempts to guess the correct Animfile value """

        currentAnim = cmds.textScrollList('TS_penguinAnimationItems', query=True, si=True)[0]
        cmds.textField(self.animFileField, e = True, tx = currentAnim.replace('.ma', '.mma'))
    
    def guessPenguinSSAnimfile(self, junk):
        """ Attempts to guess the correct Animfile value """

        currentAnim = cmds.textScrollList('TS_penguinEffectItems', query=True, si=True)[0]
        currentAnim = currentAnim.split('_')
        converted = 'effect_NUM_%s.png' % currentAnim[-1]
        cmds.textField(self.spawnedAnimFileField, e = True, tx = converted)

    def guessPenguinSSAnimDef(self, junk):
        """ Attempts to guess the correct Animfile value """

        currentAnim = cmds.textScrollList('TS_penguinEffectItems', query=True, si=True)[0]
        currentAnim = currentAnim.split('_')
        converted = 'effect_NUM_%s.json' % currentAnim[-1]
        cmds.textField(self.animDefField, e = True, tx = converted)

    def getPlaneScreenSpace(self, junk):
        """ Find the relative screen space from the penguin's origin to the plane """
        
        sp = camLib.getScreenSpaceFromPoint('effectsPlane', cam = 'MetaplaceCamera')
        pos = camLib.relativePos('effectsPlane.vtx[5]', 'anim:ctrl_base2')
        xVal = decimal.Decimal(str(pos[0]))
        xVal = decimal.Decimal.quantize(xVal, decimal.Decimal('0.0001'))
        yVal = decimal.Decimal(str(pos[1]))
        yVal = decimal.Decimal.quantize(yVal, decimal.Decimal('0.0001'))
        cmds.textField(self.positionXField, e = True, tx = str(xVal))
        cmds.textField(self.positionYField, e = True, tx = str(yVal))

    def addPenguinRequiredItem(self, junk):
        """ Adds a required item to list of required items """

        newItem = cmds.textField(self.reqItemsAdd, q = True, tx = True)
        if len(newItem) > 0:
            cmds.textScrollList(self.reqItemsScroll, e = True, append = newItem)
        # Clear text field
        cmds.textField(self.reqItemsAdd, e = True, tx = '')

    def removePenguinRequiredItem(self, junk):
        """ Removes current selection from the list of required items """

        remItem = cmds.textScrollList(self.reqItemsScroll, q = True, si = True)
        if remItem:
            cmds.textScrollList(self.reqItemsScroll, e = True, ri = remItem)

    def checkInt(self, value):
        if value == '':
            return 0
        else:
            return int(value)

    def saveAnimation(self, junk = None):
        """ Saves the animated file """

        fullPath = penguinAnimationFolder_CONSTANT + self.currentFilename
        print 'path:', fullPath
        abm.flush(fullPath)
        abUser = AlienbrainMaya.getCurrentUserLock(fullPath)
        winUser = os.environ.get('USERNAME')
        if not abUser:
            abm.checkOutFile(fullPath, comment = 'Check out for save from cpHybridAnimation tool')
            self.processSave(fullPath)
            abm.checkInFile(fullPath, comment = 'Check in for save from cpHybridAnimation tool')
        elif abUser == winUser:
            print 'hey! you have this checked out you sly dog!'
        else:
            print 'this file is checked out by %s' % abUser

    def processSave(self, fullPath):
        """ Saves out all files that include the anim namespace """

        allNodes = cmds.ls()
        nsObjs = []
        for obj in allNodes:
            if namespace in obj:
                nsObjs.append(obj)
        cmds.select(cl = True)
        cmds.select(nsObj)

    def writeExport(self, junk = None):
        """ Writes out a json file with the proper information """

        tfDict = {'True':'1', 'False':'0'}

        print '!!!!!!!!!!!!!!!self.currentFilename:', self.currentFilename
        newDict = self.data.penguin.anims[self.animsDict[self.currentFilename]]

        newDict.animFile = cmds.textField(self.animFileField, q = True, tx = True)
        newDict.broadcast = tfDict[str(cmds.checkBox(self.broadcastCB, q = True, v = True))]
        newDict.faceCamera = tfDict[str(cmds.checkBox(self.faceCameraCB, q = True, v = True))]
        newDict.faceMouse = tfDict[str(cmds.checkBox(self.faceMouseCB, q = True, v = True))]
        newDict.rotatable = tfDict[str(cmds.checkBox(self.rotatableCB, q = True, v = True))]
        newDict.loop = tfDict[str(cmds.checkBox(self.loopCB, q = True, v = True))]
        print 'newDict.loop:', newDict.loop
        newDict.startFrame = cmds.textField(self.startFrameField, q = True, tx = True)
        newDict.endFrame = cmds.textField(self.endFrameField, q = True, tx = True)
        newDict.animIcon = cmds.textField(self.animIconField, q = True, tx = True)
        newDict.sourceFile = cmds.textField(self.sourceFileField, q = True, tx = True)
        reqItemsList = cmds.textScrollList(self.reqItemsScroll, q = True, allItems = True)
        print 'reqItems:', reqItemsList
        if reqItemsList:
            newDict.requiredItems = reqItemsList
        else:
            newDict.requiredItems = []
        
        newDict.sourceSize[0] = cmds.textField(self.sourceSizeX, q = True, tx = True)
        newDict.sourceSize[1] = cmds.textField(self.sourceSizeY, q = True, tx = True)

        newDict.totalSpriteFrames = cmds.textField(self.totalSpriteFrames, q = True, tx = True)

        # Write spawned items here
        # Write slots to hide here

        newDict.spawnedSprite.staticFile = cmds.textField(self.staticFileField, q = True, tx = True)
        newDict.spawnedSprite.animFile = cmds.textField(self.spawnedAnimFileField, q = True, tx = True)
        newDict.spawnedSprite.animDef = cmds.textField(self.animDefField, q = True, tx = True)
        newDict.spawnedSprite.registration['x'] = cmds.textField(self.registrationXField, q = True, tx = True)
        newDict.spawnedSprite.registration['y'] = cmds.textField(self.registrationYField, q = True, tx = True)
        newDict.spawnedSprite.position['x'] = cmds.textField(self.positionXField, q = True, tx = True)
        newDict.spawnedSprite.position['y'] = cmds.textField(self.positionYField, q = True, tx = True)
        newDict.spawnedSprite.showFrame = cmds.textField(self.showFrameField, q = True, tx = True)
        newDict.spawnedSprite.hideFrame = cmds.textField(self.hideFrameField, q = True, tx = True)
        newDict.spawnedSprite.loop = tfDict[str(cmds.checkBox(self.spawnedLoopCB, q = True, v = True))]

        newDict.worldSprite.staticFile = cmds.textField(self.worldStaticFileField, q = True, tx = True)
        newDict.worldSprite.animFile = cmds.textField(self.worldAnimFileField, q = True, tx = True)
        newDict.worldSprite.animDef = cmds.textField(self.worldAnimDefField, q = True, tx = True)
        newDict.worldSprite.showFrame = cmds.textField(self.worldShowFrameField, q = True, tx = True)
        newDict.worldSprite.hideFrame = cmds.textField(self.worldHideFrameField, q = True, tx = True)
        newDict.worldSprite.loop = tfDict[str(cmds.checkBox(self.worldLoopCB, q = True, v = True))]

        # Get the worldspace of effectsPlane
        pos = cmds.xform('effectsPlane', q = True, ws = True, t = True)
        pos = [pos[0], pos[1], pos[2]] # The xform command returns 6 values but we need the first 3
        newDict.mayaPlanePosition = pos

        print 'showing newDict!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!'
        newDict.show()
        writeDict = self.data
        writeDict.penguin.anims[self.animsDict[self.currentFilename]] = newDict
        writeDict.plant(penguinHybridSchema_CONSTANT)

    def populateSpawnedItems(self):
        """ Dynamically creates button sets for id and start frame """
        pass
        self.spawnedItemsRows = {}

        # js = self.fake.penguin.anims.SADanceFireGlobe

        # for item in js.spawnedItems:
          #  row = cmds.rowLayout(nc = 3)

            # self.spawnedItemsRows[item] = 

    def shiftKeyframes(self, val):
        """ Shifts the keyframes of the animated texture as the slider is dragged """
        if cmds.objExists('effectsPlane'):
            tex = cmds.getAttr('effectsPlane.textureNode')
            # For keyframe in the effectsPlane animated texture:
            fExt = tex + '.frameExtension'
            key1, key2 = cmds.keyframe(fExt, q = True)
            startDiff = val - int(key1)
            cmds.keyframe(fExt, e = True, relative = True, timeChange = startDiff)
            # Change the value in the sprite show frame field
            offVal = cmds.intSliderGrp(self.offsetSlider, q = True, v = True)
            cmds.textField(self.showFrameField, e = True, tx = str(offVal))


