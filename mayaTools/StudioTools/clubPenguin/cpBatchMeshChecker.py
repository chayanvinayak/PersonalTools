# Batch mesh checker
import os, skin, stat, cpGetAS3Folder
import maya.cmds as cmds
import maya.mel as mel
import ficus as fig
import AlienbrainMaya as abm

mmfDirectory_CONSTANT = 'Z:/pim/build/3d/avatars/penguin/mesh/'

class MeshCheck():
    
    def __init__(self):
        
        self.basePath = 'Z:/pim/Maya/avatars/penguin/mesh/'
        self.animPath = 'current'
        self.treePath = 'Z:/Art_Tools/maya/data/goodBadTree.json'
        self.bodyTemplatePath = 'Z:/Art_Tools/maya/data/fullBodyTemplate.wgt'
        self.headTemplatePath = 'Z:/Art_Tools/maya/data/headTemplate.wgt'
        self.mmfPath = 'C:/Users/%s/Desktop/' % os.getenv('USERNAME')
        self.animFolderPath = 'Z:/pim/Maya/avatars/penguin/animation/Penguin_Default/'
        self.attrTreePath = 'Z:/Art_Tools/maya/data/penguinAttrTree.json'
        
        self.gBList = fig.Tree(self.treePath)
        
        self.unit = 'meter'
        self.playMode = 'pause'
        self.viewing = 'unsorted'
        self.fileDict = fig.Tree()
        self.currVal = None
        self.currMesh = None
        self.jntList = ['anim:def_l_hand_prop', 'anim:def_r_hand_prop', 'anim:def_neck', 'anim:def_beak', 'anim:def_l_wrist', 'anim:def_r_wrist', 'anim:def_armBase', 'anim:def_backbone02', 'anim:def_prop_hand_a', 'backboneHier']
        self.skinAll = self.jntList[0]
        self.weightCopy = None
        self.folder = None
        self.origFrame = True

        cmds.currentUnit(l = self.unit)
        
        self.buildWindow()
    
    def buildWindow(self):
        """ Builds the window """
        if cmds.window('cpBatchMeshChecker', ex = True):
            cmds.deleteUI('cpBatchMeshChecker')
        cmds.window('cpBatchMeshChecker', title = 'CP Batch Mesh Checker', menuBar = True)
        cmds.menu(label = 'File')
        cmds.menuItem(label = 'Open Folder', c = self.openFolder)
        cmds.menuItem(label = 'Save Sorting', c = self.saveSorting)
        cmds.menuItem(divider = True)
        cmds.menuItem(label = 'Show Good', c = self.showGood)
        cmds.menuItem(label = 'Show Bad', c = self.showBad)
        cmds.menuItem(label = 'Show Unsorted', c = self.showUnsorted)
        cmds.columnLayout(bgc = [.62,.74,.92])
        self.animationDropdown = cmds.optionMenu(label = 'Animations', changeCommand = self.changeAnimation, bgc = [.90,.91,.74])
        self.animationPopulate()
        cmds.button(label = 'Other', c = self.loadCustomAnim, bgc = [.75, .76, .61])
        cmds.text(label = '')
        cmds.rowLayout(nc = 2)
        cmds.button(label = '<', c = self.contract, bgc = [.75, .76, .61])
        cmds.button(label = '>', c = self.expand, bgc = [.75, .76, .61])
        cmds.setParent('..')
        self.scrollList = cmds.textScrollList(bgc = [.90, .91, .74], height = 250)
        cmds.textScrollList(self.scrollList, e=True, selectCommand = self.selected)
        cmds.rowLayout(nc = 3)
        self.searchBox = cmds.textField(aie = True, ec = self.searchList)
        cmds.button(label = 'Search', c = self.searchList, bgc = [.90, .91, .74])
        cmds.setParent('..')
        cmds.rowLayout(nc = 2)
        self.autoPlayCB = cmds.checkBox(label = 'Auto-play', v = False, bgc = [.90, .91, .74])
        self.origFrameCB = cmds.checkBox(label = 'Return Frame After BP', v = self.checkOrigFrame(), cc = self.changeOrigFrame, bgc = [.90, .91, .74])
        cmds.setParent('..')
        cmds.button(label = 'Transparency Sorting', c = self.toggleTransparencySorting, bgc = [.75, .76, .61])
        cmds.rowLayout(nc = 4)
        cmds.button(label='Good', c=self.good, bgc = [.75, .76, .61])
        cmds.button(label='Bad', c=self.bad, bgc = [.75, .76, .61])
        cmds.button(label='Unsort', c=self.unsort, bgc = [.75, .76, .61])
        cmds.button(label='Save Sorting', c=self.saveSorting, bgc = [.75, .76, .61])
        cmds.setParent('..')
        self.reasonField = cmds.textField(tx = 'Reason (optional)', bgc = [.90, .91, .74])
        cmds.rowLayout(nc = 3)
        cmds.button(label = '||<', c = 'cmds.currentTime(1)', bgc = [.75, .76, .61])
        self.backwardButton = cmds.button(label = ' <]', c = self.playBackward, bgc = [.75, .76, .61])
        self.forwardButton = cmds.button(label = ' [>', c = self.playForward, bgc = [.75, .76, .61])
        cmds.setParent('..')
        cmds.rowLayout(nc = 3)
        self.skinAllMenu = cmds.optionMenu(label = 'Skin All To:', cc = self.getSkinMenu, bgc = [.90, .91, .74])
        for item in self.jntList:
            cmds.menuItem(item)
        cmds.button(label = 'Do It', c = self.skinToJoint, bgc = [.75, .76, .61])
        cmds.button(label = 'Just Verts', c = self.skinVerts, bgc = [.75, .76, .61])
        cmds.setParent('..')
        cmds.button(label = 'Select Def Joints', c = self.selDef, bgc = [.75, .76, .61])
        cmds.rowLayout(nc = 3)
        cmds.button(label = 'Body Template', c = self.wgtTemplate, bgc = [.75, .76, .61])
        cmds.button(label = 'Head Template', c = self.headWgtTemplate, bgc = [.75, .76, .61])
        cmds.button(label = 'Bind Pose', c = self.bindPose, bgc = [.75, .76, .61])
        cmds.setParent('..')
        cmds.rowLayout(nc = 2)
        cmds.button(label = 'Write WGT', c = self.writeWgt, bgc = [.75, .76, .61])
        cmds.button(label = 'Write MMF', c = self.writeMmf, bgc = [.75, .76, .61])
        cmds.setParent('..')
        cmds.text(label = '')
        # Copy Buffer UI
        self.copyBufferFrame = cmds.frameLayout(label = 'Copy Buffer', collapsable = True, collapse = True, w = 350, bgc = [.90, .91, .74])
        self.copyBufferTSL = cmds.textScrollList()
        cmds.button(label = 'Paste Weights', c = self.wgtPaste, bgc = [.75, .76, .61])
        cmds.button(label = 'Add Selected', c = self.addSelectedToBuffer, bgc = [.75, .76, .61])
        cmds.button(label = 'Add From Dropdown', c = self.addDropdownToBuffer, bgc = [.75, .76, .61])
        self.copyBufferDropdown = cmds.optionMenu(bgc = [.90, .91, .74])
        self.populateCopyBufferDropdown()
        cmds.setParent('..')
        cmds.showWindow()

    def expand(self, junk = None):
        """ Expands the text scroll list """

        oldHeight = cmds.textScrollList(self.scrollList, q=True, height = True)
        cmds.textScrollList(self.scrollList, e=True, height = oldHeight + 20)
        
    def contract(self, junk = None):
        """ Contracts the text scroll list """

        oldHeight = cmds.textScrollList(self.scrollList, q=True, height = True)
        cmds.textScrollList(self.scrollList, e=True, height = oldHeight - 20)
        
    def toggleTransparencySorting(self, junk = None):
        """ Toggles transparency sorting """
        
        views = [p for p in cmds.lsUI(panels = True) if cmds.modelPanel(p, exists = True)]
        for view in views:
            mel.eval('togglePrimTransparencySorting true %s' % view)

    def searchList(self, junk = None):
        """ Searches the list """

        items = self.newList
        items.sort()
        cmds.textScrollList(self.scrollList, e = True, ra = True)
        search = cmds.textField(self.searchBox, q = True, tx = True)
        for item in items:
            if search.lower() in item.lower():
                cmds.textScrollList(self.scrollList, e = True, append = item)

    def checkOrigFrame(self):
        """ Checks for if original frame is saved """
        origRead = fig.Tree('Z:/Art_Tools/Maya/Data/cpBatchPref.json')
        try:
            a = origRead.origFrame
        except:
            print 'trying to plant'
            origRead.origFrame = True
            origRead.plant('Z:/Art_Tools/Maya/Data/cpBatchPref.json')
            return True
        return False

    def changeOrigFrame(self, junk = None):
        """ Called when the orig frame option changes and saves the json accordingly """
        prefs = fig.Tree('Z:/Art_Tools/Maya/Data/cpBatchPref.json')
        prefs.origFrame = cmds.checkBox(self.origFrameCB, q = True, v = True)
        prefs.plant('Z:/Art_Tools/Maya/Data/cpBatchPref.json')

    def populateCopyBufferDropdown(self, change = None):
        """ Populates the copy buffer optionMenu """

        items = cmds.textScrollList(self.scrollList, q = True, ai = True)
        if not change:
            if items:
                for item in items:
                    cmds.menuItem(label = item)
        else:
            print 'deleting ui'
            cmds.deleteUI(self.copyBufferDropdown)
            self.copyBufferDropdown = cmds.optionMenu(bgc = [.90, .91, .74], parent = self.copyBufferFrame)
            if items:
                for item in items:
                    cmds.menuItem(label = item)

    def addSelectedToBuffer(self, junk = None):
        """ Adds the current mesh wgt to the buffer textScrollList """

        # Get the current mesh
        curr = cmds.textScrollList(self.scrollList, q = True, si = True)[0]
        cmds.textScrollList(self.copyBufferTSL, e = True, append = curr)

    def addDropdownToBuffer(self, junk = None):
        """ Adds the wgt file from the dropdown to the buffer textScrollList """

        # Get dropdown value
        drop = cmds.optionMenu(self.copyBufferDropdown, q = True, v = True)
        cmds.textScrollList(self.copyBufferTSL, e = True, append = drop)

    def animationPopulate(self):
        """ Searches the animation directory for all the animations """
        print 'populating animation dropdown...'
        files = os.listdir(self.animFolderPath) 
        # Add 'current' option to list
        cmds.menuItem('Current file')
        for item in files:
            splitFile = item.split('.')[-1]
            print 'splitFile:', splitFile
            if splitFile == 'ma' or splitFile == 'mb':
                cmds.menuItem(item)

    def bindPose(self, junk = None):
        """ Sets the bind pose temporarily """
        frame = cmds.currentTime(q = True)
        if junk:
            cmds.currentTime(1)
        cmds.currentUnit(l = self.unit)

        # Check if autokey is on and store the info
        autokey = cmds.autoKeyframe(q = True, state = True)
        
        cmds.autoKeyframe(state = False)

        # Load the ficus tree with info about controls
        attrTree = fig.Tree(self.attrTreePath)

        # Check option for bringing it back to the original frame
        if not cmds.checkBox(self.origFrameCB, q = True, v = True):
            frame = 1.0
            # TODO: This is a stupid way to do this
            if not junk:
                cmds.currentTime(1.0)

        # Loop through and reset all attrs
        # TODO Adding the namespace manually here seems stupid
        for obj in attrTree:
            if cmds.objExists('anim:' + obj):
                for attr in attrTree[obj]:
                    try:
                        cmds.setAttr('anim:' + obj + '.' + attr, attrTree[obj][attr])
                    except:
                        print 'Could not set ' + obj + '.' + attr + '!!!!!!'
        
        cmds.refresh(f = True)

        cmds.autoKeyframe(state = autokey)

        return frame

    def bindPoseConfirm(self):
        """ Kind of hack method to see if the bind pose has been set """

        # Load the ficus tree
        attrTree = fig.Tree(self.attrTreePath)
        
        count = 0
        attrCount = 0

        # Loop through and check if the pieces are in bind pose
        print 'number of objects:'
        print len(attrTree)
        for obj in attrTree:
            if cmds.objExists('anim:' + obj):
                for attr in attrTree[obj]:
                    curr = cmds.getAttr('anim:' + obj + '.' + attr)
                    attrCount += 1
                    if curr == attrTree[obj][attr]:
                        count += 1
                    
        return count, attrCount

    def changeAnimation(self, animFile = None):
        if animFile != 'Current_file':
            self.animPath = self.animFolderPath + animFile.replace('_ma', '.ma').replace('_mb', '.mb')
        else:
            self.animPath = self.getCurrentFilename()

    def getCurrentFilename(self):
        """ Returns the current filename """

        f = cmds.file(q = True, sn = True)
        if f:
            return f
        else:
            cmds.confirmDialog(title = 'Warning!', message = 'Your file is not saved. Uh oh!')

    def bad(self, junk):
        """ Function run when an object is bad - saves the bad object to the tree """
        val = self.getScrollList()
        if val:
            print '%s is fubar!' % val
            self.gBList['bad'][val] = 'reason'
            
        if val in self.gBList['good'].keys():
            del self.gBList['good'][val]
            
        print 'self.viewing:', self.viewing
        
        if self.viewing == 'unsorted' or self.viewing == 'good':
            if cmds.textScrollList(self.scrollList, q = True, ai = True):
                if val:
                    cmds.textScrollList(self.scrollList, e = True, ri = val)
        
    def good(self, junk):
        """ Function run when an object is good - saves the bad object to the tree """
        val = self.getScrollList()
        if val:
            print '%s seems to be working well!' % val
            self.gBList['good'][val] = 'reason'
            
        if val in self.gBList['bad'].keys():
            del self.gBList['bad'][val]
            
        print 'self.viewing:', self.viewing
            
        if self.viewing == 'unsorted' or self.viewing == 'bad':
            if cmds.textScrollList(self.scrollList, q = True, ai = True):
                if val:
                    cmds.textScrollList(self.scrollList, e = True, ri = val)
                
    def getSkinMenu(self, junk = None):
        """ Returns the value of the option menu """
        
        self.skinAll = cmds.optionMenu(self.skinAllMenu, q = True, v = True)
        
    def loadCustomAnim(self, junk = None):
        """ Loads a custom animation """
        self.animPath = cmds.fileDialog2(dir = self.animFolderPath, fm = 1, cap = 'Open File', ds = True)[0]
        
    def loadIn(self, val, play = True):
        """ Loads in the file and animates it """
        
        go = False
        self.currVal = val
        
        cmds.file(new = True, force = True)
        print 'loading:', val
        # Open the animation file
        cmds.file(self.animPath, open=True, force = True)
        # Set frame to 1
        frame = self.bindPose(True)

        # Get list of all items to compare to
        allItems = cmds.ls()
        
        # Import the mesh
        print 'self.fileDict[val]:', self.fileDict[val]
        print 'trying to import mesh:', self.currFolder + '\\' + self.fileDict[val]['ma']
        cmds.file(self.currFolder + '\\' + self.fileDict[val]['ma'], i=True, options = "v=0", pr = True, loadReferenceDepth = 'all', ra = True)
        
        # See what's new in the file
        newMeshes = self.getImportedObjects(allItems)
        print 'newMeshes:', newMeshes
        
        # Store the imported mesh
        self.currMesh = newMeshes[0]
        
        # Import the wgt
        try: 
            self.currFolder + '\\' + self.fileDict[val]['wgt']
            go = True
        except:
            go = False

        if go == True:
            weightFile = self.currFolder + '\\' + self.fileDict[val]['wgt']
        
        # A more better way of assigning the weights - thanks Kristin
        for mesh in newMeshes:
            try:
                skin.skinMeshFromWeightFile(mesh, weightFile)
            except:
                pass

        # Set shaded mode
        try:
            cmds.modelEditor('modelPanel2', edit = True, displayAppearance = 'smoothShaded')
        except:
            pass
        
        # Play
        cmds.currentTime(frame)
        if play:
            cmds.play(f = True)
            self.playMode = 'forward'
            cmds.button(self.forwardButton, e = True, label = ' || ')

    def getImportedObjects(self, oldList, ret = 'poly'):
        """ Returns a list of objects """
        newList = []
        allItems = cmds.ls()
        for item in allItems:
            if item not in oldList:
                newList.append(item)
        
        if ret == 'poly':
            return self.getPolyNodes(newList)
        else:
            return newList
            
    def getPolyNodes(self, list):
        """ Returns all the polygon mesh transform nodes from the passed in list """
        pList = []
        mList = cmds.ls(list, typ = 'mesh')
        for item in mList:
            pList.append(cmds.listRelatives(item, p = True)[0])
        return pList
    
    def getScrollList(self):
        """ Gets the scroll list value """
        try:
            return cmds.textScrollList(self.scrollList, q=True, si = True)[0]
        except:
            return None
        
    def openFolder(self, junk):
        """ Opens a folder of skin items """
        
        # Create a file dialog box to select folder
        self.currFolder = cmds.fileDialog2(dir = self.basePath, fm = 3, cap = 'Open Directory', ds = True)[0]
        print 'Opening Folder:', self.currFolder
        
        self.folder = self.currFolder.split('\\')[-1]
        print 'Setting self.folder:', self.folder
        
        # Populate the text scroll list with this folder's items
        files = os.listdir(self.currFolder)
        wgtFile = None
        meshFile = None
        self.fileDict = fig.Tree()
        
        # For each file, make sure it is a wgt or ma file and that it doesn't start with '.'
        for f in files:
            if '.bak' not in f:
                if '.wgt' in f or '.ma' in f:
                    if f[0] != '.':
                        fName, ext = f.split('.')
                        if fName not in self.fileDict.keys():
                            self.fileDict[fName] = {}
                        self.fileDict[fName][ext] = f
                
        self.showUnsorted()
        
    def playBackward(self, junk):
        """ Play backward """
        
        if self.playMode == 'pause' or self.playMode == 'forward':
            self.playMode = 'backward'
            cmds.play(f = False)
            cmds.button(self.backwardButton, e = True, label = ' || ')
            cmds.button(self.forwardButton, e = True, label = ' [>')
        else:
            self.playMode = 'pause'
            cmds.play(st = False)
            cmds.button(self.backwardButton, e = True, label = '<] ')
        
    def playForward(self, junk):
        """ Play forward """
        
        if self.playMode == 'pause' or self.playMode == 'backward':
            self.playMode = 'forward'
            cmds.play(f = True)
            cmds.button(self.forwardButton, e = True, label = ' || ')
            cmds.button(self.backwardButton, e = True, label = '<] ')
        else:
            self.playMode = 'pause'
            cmds.play(st = False)
            cmds.button(self.forwardButton, e = True, label = ' [>')
            
    def saveSorting(self, junk):
        """ Saves out the gBList to a json file """
        
        self.gBList.plant(self.treePath)
        
    def selDef(self, junk = None, ret = False):
        """ Selects all the def joints in the scene """
        
        jnts = cmds.ls('*anim:def_*', type = 'joint')
        if ret:
            return jnts
        else:
            cmds.select(cl = True)
            cmds.select(jnts)
            
    def showBad(self, junk):
        """ Populate the text scroll list with only the bad items """
        print 'showing bad'
        
        newList = []
        
        # Get bad items
        for item in self.fileDict.keys():
            if item in self.gBList['bad'].keys():
                newList.append(item)
        
        # Remove all values and append the new list
        cmds.textScrollList(self.scrollList, e = True, removeAll = True)
        cmds.textScrollList(self.scrollList, e = True, append = newList)
        
        self.viewing = 'bad'
        
    def showGood(self, junk):
        """ Populate the text scroll list with only the good items """
        print 'showing good'
        
        newList = []
        
        # Get bad items
        for item in self.fileDict.keys():
            if item in self.gBList['good'].keys():
                newList.append(item)
        
        # Remove all values and append the new list
        cmds.textScrollList(self.scrollList, e = True, removeAll = True)
        cmds.textScrollList(self.scrollList, e = True, append = newList)
        
        self.viewing = 'good'
        
    def showUnsorted(self, junk = None):
        """ Shows the unsorted objects """
        
        self.newList = []
        for item in self.fileDict.keys():
            if item not in self.gBList['good'].keys() and item not in self.gBList['bad'].keys():
                self.newList.append(item)
                
        self.newList.sort()
        
        # Remove all values and append the new list
        cmds.textScrollList(self.scrollList, e = True, removeAll = True)
        cmds.textScrollList(self.scrollList, e = True, append = self.newList)
        
        self.populateCopyBufferDropdown()
        self.viewing = 'unsorted'
        
    def selected(self):
        """ Funtion run when an item is selected - loads the file """
        val = self.getScrollList()

        if self.animPath == 'current':
            self.animPath = self.getCurrentFilename()
        
        if cmds.checkBox(self.autoPlayCB, q = True, v = True):
            self.updateInfo()
            self.loadIn(val, True)
        else:
            self.updateInfo()
            self.loadIn(val, False)
            
    def skinToJoint(self, junk = None):
        """ Skins the imported object to one joint """

        frame = self.bindPose(True)
        hasSkin = skin.findRelatedSkinCluster(self.currMesh)
        print 'hasSkin:', hasSkin
        print 'self.skinAll:', self.skinAll
        if hasSkin:
            if self.skinAll == 'backboneHier':
                self.skinAll = ['anim:def_backbone02', 'anim:def_armBase', 'anim:def_neck', 'anim:def_beak', 'anim:def_l_shoulder', 'anim:def_r_shoulder', 'anim:def_l_elbow', 'anim:def_r_elbow', 'anim:def_l_wrist', 'anim:def_r_wrist', 'anim:def_belly']
            print 'has skin!'
            cmds.delete(hasSkin)
            cmds.skinCluster(self.skinAll, self.currMesh, tsb = True, mi = 3)
        else:
            cmds.skinCluster(self.skinAll, self.currMesh, tsb = True, mi = 3)

        cmds.currentTime(frame)
            
    def skinVerts(self, junk = None):
        """ Skins the selected verts to the joint """
        
        frame = self.bindPose(True)
        hasSkin = skin.findRelatedSkinCluster(self.currMesh)
        sel = cmds.ls(sl = True, fl = True)
        if hasSkin:
            for vert in sel:
                cmds.skinPercent(hasSkin, vert, transformValue = [(self.skinAll, 1)])

        cmds.currentTime(frame)
            
    def targetList(self, junk = None):
        """ Retargets the name currently selected in scroll list """
        
        val = self.getScrollList()
        
        self.currVal = val
        
            
    def unsort(self, junk = None):
        """ Removes the item from both the good and bad list """
        
        val = self.getScrollList()
        
        if val:
            print 'Unsorting %s!' % val
            if val in self.gBList['good'].keys():
                del self.gBList['good'][val]
            elif val in self.gBList['bad'].keys():
                del self.gBList['bad'][val]
        
        if self.viewing == 'good' or self.viewing == 'bad':
            if cmds.textScrollList(self.scrollList, q = True, ai = True):
                if val:
                    cmds.textScrollList(self.scrollList, e = True, ri = val)
            
    def updateInfo(self):
        """ Updates all info when an item is selected """
        
        print 'updating info'
        
    def wgtCopy(self, junk = None):
        """ Copies the weights of the imported object """
        
        frame = self.bindPose(True)
        self.weightCopy = skin.Skin(self.currMesh)
        cmds.currentTime(frame)
        
    def wgtPaste(self, junk = None):
        """ Pastes the copied weights to the imported object """
        
        try:
            sel = cmds.textScrollList(self.copyBufferTSL, q = True, si = True)[0]
        except:
            return 0
        self.weightCopy = skin.Skin()
        self.weightCopy.readWeightsFromFile(self.currFolder + '\\' + sel + '.wgt')

        if self.weightCopy:
            frame = self.bindPose(True)
            hasSkin = skin.findRelatedSkinCluster(self.currMesh)
            infs = self.weightCopy.infs
            if hasSkin:
                cmds.delete(hasSkin)
            cmds.skinCluster(infs, self.currMesh, tsb = True, mi = 3)
            oldSkin = skin.Skin(self.currMesh)
            self.weightCopy.applySkinWeightsByPositionToTargetSkinInfluence(oldSkin, 1)
            self.weightCopy.applySkinWeightsByPositionToTargetSkinInfluence(oldSkin, 1)
            cmds.currentTime(frame)
        else:
            print 'No copied weights to paste from!'

    def wgtTemplate(self, junk = None):
        """ Pastes the default wgt file to the selected item """

        frame = self.bindPose(True)
        hasSkin = skin.findRelatedSkinCluster(self.currMesh)
        if hasSkin:
            cmds.delete(hasSkin)
        templateSkin = skin.Skin()
        templateSkin.readWeightsFromFile(self.bodyTemplatePath)
        infs = templateSkin.infs
        cmds.skinCluster(infs, self.currMesh, tsb = True, mi = 3)
        oldSkin = skin.Skin(self.currMesh)
        templateSkin.applySkinWeightsByPositionToTargetSkinInfluence(oldSkin, 1)
        templateSkin.applySkinWeightsByPositionToTargetSkinInfluence(oldSkin, 1)
        cmds.currentUnit(l = self.unit)
        cmds.currentTime(frame)

    def headWgtTemplate(self, junk = None):
        """ Pastes the default wgt file to the selected item """

        frame = self.bindPose(True)
        hasSkin = skin.findRelatedSkinCluster(self.currMesh)
        if hasSkin:
            cmds.delete(hasSkin)
        templateSkin = skin.Skin()
        templateSkin.readWeightsFromFile(self.headTemplatePath)
        infs = templateSkin.infs
        cmds.skinCluster(infs, self.currMesh, tsb = True, mi = 3)
        oldSkin = skin.Skin(self.currMesh)
        templateSkin.applySkinWeightsByPositionToTargetSkinInfluence(oldSkin, 1)
        templateSkin.applySkinWeightsByPositionToTargetSkinInfluence(oldSkin, 1)
        cmds.currentUnit(l = self.unit)
        cmds.currentTime(frame)

    def writeMmf(self, junk):
        """ Writes out the mmf file for the imported object """
        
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
            "-exportTangents=true;"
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
            
        mmfDirectory = mmfDirectory_CONSTANT
        
        filePath = mmfDirectory_CONSTANT + self.folder + '/' + self.currMesh + '.mmf'
        print filePath
        
        # Go to first frame
        frame = self.bindPose(True)
        
        cmds.select(cl = True)
        cmds.select(self.currMesh)
        
        # Stole code from Matt!
        if not os.path.exists(filePath):
            cmds.file(filePath, force=True, options=alpineOptions, typ="Alpine Model", pr=True, es=True)
            abm.importNew(filePath)
        else:                       
            abUser = abm.getCurrentUserLock(filePath)
            print 'abUser:', abUser
            if not abUser:
                try:
                    abm.checkOutFile(filePath)
                except:
                    cmds.error('Unable to check out %s'%filePath)
                cmds.file(filePath, force=True, options=alpineOptions, typ="Alpine Model", pr=True, es=True)
                try:
                    abm.flush(mmfDirectory) #remove once Andy commits his change
                    abm.flush(filePath) #remove once Andy commits his change
                    abm.checkInFile(filePath)
                except:
                    cmds.error('Unable to check in %s'%filePath)
            else:
                cmds.error('%s is checked out by %s. Please have them check the file back in'%(filePath,abUser))

        #export file to ware-AS3-build
        wareDirectory = cpGetAS3Folder.getMeshFolder(self.folder)
        wareFilePath = (wareDirectory + self.currMesh + '.mmf')
        if os.path.exists(wareFilePath):
            os.chmod(wareFilePath, stat.S_IWRITE)     
        cmds.file(wareFilePath, force=True, options=alpineOptions, typ="Alpine Model", pr=True, es=True)

        cmds.currentTime(frame)
            
    def writeWgt(self, junk):
        """ Writes out the weight file for the imported object """
        
        val = self.currVal
        
        # Go to bind pose
        frame = self.bindPose(True)
        
        currSkin = skin.Skin(self.currMesh)
        
        wgtPath = self.currFolder + '\\' + str(val) + '.wgt'
        
        if abm.isServerFile(wgtPath):
            currUser = abm.getCurrentUserLock(wgtPath)
            if currUser:
                cmds.confirmDialog(title = "File checked out", message = '%s has this file checked out.' % currUser, button = "Ok")
                return None
            else:
                print 'checking in'
                abm.checkOutFile(wgtPath, comment = 'Quick Skin Tool Checkout')
                currSkin.writeWeightsToFile(wgtPath)
                abm.checkInFile(wgtPath, comment = 'Quick Skin Tool Checkout')
        else:
            print 'importing'
            print wgtPath
            currSkin.writeWeightsToFile(wgtPath)
            abm.importNew(wgtPath, 'Initial Import')

        cmds.currentTime(frame)
