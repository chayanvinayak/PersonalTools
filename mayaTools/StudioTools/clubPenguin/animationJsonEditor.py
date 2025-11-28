####################
# Animation json editor
####################
import maya.cmds as cmds
import AlienbrainMaya as abm
import ficus as fig
import os, cpCamera, camLib, decimal

class Viewer():
    """ A class for viewing the json """


    def __init__(self):
        """ Starts the tool """
        
        self.animationJsonPath = 'Z:/pim/build/avatar/jsonData/cpAnimationJson2.json'
        self.SAItemsJsonPath = 'Z:/pim/build/avatar/jsonData/SAItemsJson.json'
        self.animationJsonTree = fig.Tree(self.animationJsonPath)
        self.SAItemsJsonTree = fig.Tree(self.SAItemsJsonPath)
        self.schemaJsonPath = 'Z:/pim/build/avatar/jsonData/pim_avatar_schema.json'
        self.effectPNGPath = 'Z:/pim/world/effect/penguin/'
        self.currentEffectPath = ''
        self.user = os.environ.get('USERNAME')

        self.slotList = ['skin', 'in_progress', 'feetTight', 'feetLoose', 'hipsTight', 'torsoTight', 'neckTight',
                'handsTight', 'beltTight', 'hipsLoose', 'torsoLoose', 'handsLoose', 'beltLoose', 'beak', 
                'facePaint', 'headTight', 'neckLoose', 'back', 'handheld', 'faceMask', 'headLoose', 'hat',
                'other', 'costume', '']
        self.slotCheckboxes = {}
        self.slotList.sort()
        
        # More paths
        self.animFilePath = 'Z:/pim/build/avatar/penguin/en_US/deploy/animation/all_platforms/'
        self.mmfFilePath = 'Z:/pim/build/avatar/penguin/en_US/deploy/mesh/all_platforms/'
        self.animIconPath = 'Z:/'
        self.sourceFilePath = 'Z:/pim/Maya/avatars/penguin/animation/'
        self.staticFilePath = 'Z:/'
        self.spriteAnimFilePath = 'Z:/pim/build/world/effects/ANIM/'

        # Some sprite variables
        self.firstFrame = 0
        self.lastFrame = 0

        self.units = 'meter'

        self.animationJsonChanged = False

        self.getLatestJson(reloadWindow = False)
        self.getLatestSAItemsJson(reloadWindow = False)

        self.buildUI()

    def buildUI(self):
        """ Builds the user interface """

        if (cmds.window('jsonWindow', query = True, exists = True)):
            cmds.deleteUI('jsonWindow', window = True)
        cmds.window('jsonWindow', title = 'Animation Json Viewer', mb = True, height = 1000)

        cmds.menuBarLayout()
        cmds.menu('jsonWindowFileMenu', label = 'File', tearOff = False)
        cmds.menuItem(label = 'Save Anim Json', parent = 'jsonWindowFileMenu', c = self.saveAnimationJson)
        cmds.menuItem(d = True)
        cmds.menuItem(label = 'Save SAItems Json', parent = 'jsonWindowFileMenu', c = self.saveSAItemsJson)
        cmds.menuItem(d = True)
        cmds.menuItem(label = 'Check Out Anim Json', parent = 'jsonWindowFileMenu', c = self.checkOutJson)
        cmds.menuItem(label = 'Get Latest Anim Json', parent = 'jsonWindowFileMenu', c = self.getLatestJson)
        cmds.menuItem(label = 'Get Latest SAItems Json', parent = 'jsonWindowFileMenu', c = self.getLatestSAItemsJson)
        cmds.setParent('..')

        cmds.scrollLayout(bgc = [.42, .53, .41])
        cmds.columnLayout(adj = True)
        cmds.text(font='boldLabelFont', label = 'Animation Json Editor')

        tabsFrame = cmds.frameLayout(label = 'Json files', collapsable = True, width = 300)
        tabs = cmds.tabLayout(innerMarginWidth = 5, innerMarginHeight = 5, sc = self.changeTab)

        # ANIMATION JSON TAB
        segmentsTab = cmds.columnLayout('Segments')
        cmds.text(label = '')
        cmds.columnLayout()
        cmds.text(font = 'boldLabelFont', label = 'Segments')
        cmds.rowLayout(nc = 2)
        cmds.button(label = 'Duplicate Segment', c = self.duplicateSegment, bgc = [.55, .46, .46])
        cmds.button(label = 'Delete Segment', c = self.deleteSegment, bgc = [.55, .46, .46])
        cmds.setParent('..')
        cmds.button(label = 'Build Sequence From Segment', c = self.buildSequenceFromSegment, bgc = [.55, .46, .46])
        self.segmentTSL = cmds.textScrollList('animationSegments', height = 100, selectCommand = self.animationSegmentSelected)
        self.populateSegmentTSL()
        cmds.rowLayout(nc = 2)
        self.segmentSearchField = cmds.textField(cc = self.searchSegments, bgc = [.55, .46, .46])
        cmds.button(label = 'Search', c = self.searchSegments, bgc = [.55, .46, .46])
        cmds.setParent('..')

        # Create dropdown box for category
        cmds.text(label = '')
        cmds.rowLayout(nc = 2)
        cmds.text('Category')
        self.segmentCategoryOM = cmds.optionMenu('')
        self.populateCategory()
        cmds.setParent('..')

        self.segmentBroadcastCB = cmds.checkBox(label = 'Broadcast', cc = self.saveSegmentUI)
        self.segmentFaceCameraCB = cmds.checkBox(label = 'Face Camera', cc = self.saveSegmentUI)
        self.segmentFaceMouseCB = cmds.checkBox(label = 'Face Mouse', cc = self.saveSegmentUI)
        self.segmentRotatableCB = cmds.checkBox(label = 'Rotatable', cc = self.saveSegmentUI)
        self.segmentLoopCB = cmds.checkBox(label = 'Loop', cc = self.saveSegmentUI)
        self.segmentHoldCB = cmds.checkBox(label = 'Hold', cc = self.saveSegmentUI)

        cmds.rowLayout(nc = 2)
        cmds.text(label = 'Start Frame')
        self.segmentStartFrameField = cmds.textField(cc = self.saveSegmentUI, bgc = [.55, .46, .46])
        cmds.setParent('..')

        cmds.rowLayout(nc = 2)
        cmds.text(label = 'End Frame')
        self.segmentEndFrameField = cmds.textField(cc = self.saveSegmentUI, bgc = [.55, .46, .46])
        cmds.setParent('..')

        cmds.rowLayout(nc = 3)
        cmds.text(label = 'Anim File')
        self.segmentAnimFileField = cmds.textField(cc = self.saveSegmentUI, bgc = [.55, .46, .46])
        cmds.button(label = 'Browse', c = self.browseAnimFile, bgc = [.55, .46, .46])
        cmds.setParent('..')

        cmds.rowLayout(nc = 3)
        cmds.text(label = 'Anim Icon')
        self.segmentAnimIconField = cmds.textField(cc = self.saveSegmentUI, bgc = [.55, .46, .46])
        cmds.button(label = 'Browse', bgc = [.55, .46, .46])
        cmds.setParent('..')
        
        cmds.rowLayout(nc = 3)
        cmds.text(label = 'Source File')
        self.segmentSourceFileField = cmds.textField(cc = self.saveSegmentUI, bgc = [.55, .46, .46])
        cmds.button(label = 'Browse', c = self.browseSourceFile, bgc = [.55, .46, .46])
        cmds.setParent('..')

        cmds.rowLayout(nc = 2)
        cmds.text(label = 'Anim Callback Data')
        self.segmentAnimCallbackDataField = cmds.textField(cc = self.saveSegmentUI, bgc = [.55, .46, .46])
        cmds.setParent('..')
        
        cmds.text(label = 'Sound Settings')
        cmds.rowLayout(nc = 2)
        cmds.text(label = 'Name')
        self.soundNameField = cmds.textField(cc = self.saveSegmentUI, bgc = [.55, .46, .46])
        cmds.setParent('..')
        cmds.rowLayout(nc = 2)
        cmds.text(label = 'Sound Frame')
        self.soundFrameField = cmds.textField(cc = self.saveSegmentUI, bgc = [.55, .46, .46])
        cmds.setParent('..')
        cmds.rowLayout(nc = 2)
        cmds.text(label = 'Hide Frame')
        self.hideFrameField = cmds.textField(cc = self.saveSegmentUI, bgc = [.55, .46, .46])
        cmds.setParent('..')
        cmds.rowLayout(nc = 1)
        self.soundLoopCB = cmds.checkBox(label = 'Sound Loop', cc = self.saveSegmentUI)
        cmds.setParent('..')

        # Spacer
        cmds.text(label = '')

        # Slot Hide Frame
        cmds.frameLayout(label = 'Hide Slots', collapsable = True, collapse = True, width = 300)
        cmds.gridLayout(autoGrow = True, columnsResizable = False, cellWidth = 100)
        for i in self.slotList:
            self.slotCheckboxes[i] = cmds.checkBox(label = i, cc = self.saveSegmentUI)
        cmds.setParent('..')
        cmds.setParent('..')
        
        # Spacer
        cmds.text(label = '')
        
        # Spawned Items Frame
        cmds.frameLayout(label = 'Spawned Items', collapsable = True, collapse = False, width = 300)
        cmds.rowLayout(nc = 4)
        cmds.text(label = 'Item ID:')
        self.segmentSpawnedItems = cmds.textField(ec = self.segmentAddItem, aie = True, bgc = [.55, .46, .46])
        cmds.button(label = 'Add Item', c = self.segmentAddItem, bgc = [.55, .46, .46])
        cmds.button(label = 'Remove Item', c = self.segmentRemoveItem, bgc = [.55, .46, .46])
        cmds.setParent('..')

        cmds.rowLayout(nc = 4)
        cmds.text(label = 'From SAItems:')
        self.spawnedItemsSAItemsOM = cmds.optionMenu()
        self.populateSpawnedItemsSAItemsOM()
        cmds.button(label = 'Use SAItem', c = self.addSAItem, bgc = [.55, .46, .46])
        cmds.setParent('..')

        self.segmentSpawnedItemsTSL = cmds.textScrollList(sc = self.segmentSpawnedItemSelect)
        cmds.rowLayout(nc = 3)
        cmds.text(label = 'MMA:')
        self.segmentSpawnedItemsMMA = cmds.textField(cc = self.saveSegmentUI, bgc = [.55, .46, .46])
        cmds.button(label = 'Browse', c = self.browseMMA, bgc = [.55, .46, .46])
        cmds.setParent('..')
        cmds.rowLayout(nc = 2)
        cmds.text(label = 'Visibility:')
        self.segmentSpawnedItemsVisibility = cmds.textField(cc = self.saveSegmentUI, bgc = [.55, .46, .46])
        cmds.setParent('..')

        cmds.setParent('..')

        # Spacer
        cmds.text(label = '')

        # Sprite Frame
        cmds.frameLayout(label = 'Sprite', collapsable = True, collapse = False, width = 300)

        cmds.rowLayout(nc = 2)
        cmds.text(label = 'Show Frame')
        self.spriteStartFrame = cmds.textField(cc = self.saveSegmentUI, bgc = [.55, .46, .46])
        cmds.setParent('..')

        cmds.rowLayout(nc = 2)
        cmds.text(label = 'Hide Frame')
        self.spriteHideFrame = cmds.textField(cc = self.saveSegmentUI, bgc = [.55, .46, .46])
        cmds.setParent('..')

        cmds.rowLayout(nc = 3)
        cmds.text(label = 'Static File')
        self.spriteStaticFile = cmds.textField(cc = self.saveSegmentUI, bgc = [.55, .46, .46])
        cmds.button(label = 'Browse', c = self.browseStaticFile, bgc = [.55, .46, .46])
        cmds.setParent('..')

        cmds.rowLayout(nc = 3)
        cmds.text(label = 'Anim File')
        self.spriteAnimFile = cmds.textField(cc = self.saveSegmentUI, bgc = [.55, .46, .46])
        cmds.button(label = 'Browse', c = self.browseSpriteAnimFile, bgc = [.55, .46, .46])
        cmds.setParent('..')

        cmds.rowLayout(nc = 3)
        cmds.text(label = 'Anim Def')
        self.spriteAnimDef = cmds.textField(cc = self.saveSegmentUI, bgc = [.55, .46, .46])
        cmds.button(label = 'Browse', c = self.browseAnimDef, bgc = [.55, .46, .46])
        cmds.setParent('..')
        
        cmds.rowLayout(nc = 3)
        cmds.text(label = 'Registration')
        self.spriteRegistrationX = cmds.textField(cc = self.saveSegmentUI, bgc = [.55, .46, .46])
        self.spriteRegistrationY = cmds.textField(cc = self.saveSegmentUI, bgc = [.55, .46, .46])
        cmds.setParent('..')

        cmds.rowLayout(nc = 3)
        cmds.text(label = 'Position')
        self.spritePositionX = cmds.textField(cc = self.saveSegmentUI, bgc = [.55, .46, .46])
        self.spritePositionY = cmds.textField(cc = self.saveSegmentUI, bgc = [.55, .46, .46])
        cmds.setParent('..')
        
        cmds.button(label = 'Get Screen Position', c = self.getScreenPosition, bgc = [.55, .46, .46])

        self.spriteLoop = cmds.checkBox(label = 'Loop', cc = self.saveSegmentUI)

        cmds.rowLayout(nc = 2)
        cmds.text(label = 'Total Sprite Frames')
        self.spriteTotalFrames = cmds.textField(cc = self.saveSegmentUI, bgc = [.55, .46, .46])
        cmds.setParent('..')

        cmds.rowLayout(nc = 3)
        cmds.text(label = 'Source Size')
        self.spriteSourceSizeX = cmds.textField(cc = self.saveSegmentUI, bgc = [.55, .46, .46])
        self.spriteSourceSizeY = cmds.textField(cc = self.saveSegmentUI, bgc = [.55, .46, .46])
        cmds.setParent('..')
        
        cmds.rowLayout(nc = 2)
        cmds.text(label = 'Image Path')
        self.spriteImagePath = cmds.textField(cc = self.saveSegmentUI, bgc = [.55, .46, .46])
        cmds.setParent('..')

        
        # Sprite load in stuff
        cmds.frameLayout(label = 'Sprite Editor', collapsable = True, collapse = True)
        cmds.button(label = 'Import Sprite', c = self.importSprite, bgc = [.55, .46, .46])
        
        cmds.setParent('..')

        cmds.setParent('..')
        cmds.setParent('..')
        cmds.setParent('..')

        # Sequences tab
        sequenceTab = cmds.columnLayout('Sequences')
        cmds.text(label = '')

        cmds.columnLayout()
        cmds.text(font = 'boldLabelFont', label = 'Sequences')
        cmds.rowLayout(nc = 2)
        cmds.button(label = 'Duplicate Sequence', c = self.duplicateSequence, bgc = [.55, .46, .46])
        cmds.button(label = 'Delete Sequence', c = self.deleteSequence, bgc = [.55, .46, .46])
        cmds.setParent('..')
        self.sequenceTSL = cmds.textScrollList('animationSequence', height = 100, selectCommand = self.animationSequenceSelected)
        self.populateSequenceTSL()
        cmds.rowLayout(nc = 2)
        self.sequenceSearchField = cmds.textField(cc = self.searchSequences, bgc = [.55, .46, .46])
        cmds.button(label = 'Search', c = self.searchSequences, bgc = [.55, .46, .46])
        cmds.setParent('..')

        # Spacer
        cmds.text('')

        cmds.rowLayout(nc = 3)
        cmds.text(label = 'Name')
        self.sequenceNameField = cmds.textField(cc = self.saveSequenceUI, bgc = [.55, .46, .46])
        cmds.button(label = 'Match Seq Name', c = self.matchSequenceName, bgc = [.55, .46, .46])
        cmds.setParent('..')

        self.sequenceLoopCB = cmds.checkBox(label = 'Loop', cc = self.saveSequenceUI)
        cmds.text(label = '')

        # Segments that build up a sequence
        cmds.text(font = 'boldLabelFont', label = 'Segments')
        cmds.rowLayout(nc = 1)
        self.seqSegDropdown = cmds.optionMenu()
        self.populateSeqSegDropdown()
        cmds.setParent('..')

        # Buttons for moving around
        cmds.rowLayout(nc = 4)
        cmds.button(label = 'Add', c = self.addSegmentToSequence, bgc = [.55, .46, .46])
        cmds.button(label = 'Remove', c = self.removeSegmentFromSequence, bgc = [.55, .46, .46])
        cmds.button(label = 'Move Up', c = self.moveSegment('up'), bgc = [.55, .46, .46])
        cmds.button(label = 'Move Down', c = self.moveSegment('down'), bgc = [.55, .46, .46])
        cmds.setParent('..')

        # The textScrollList
        self.seqSegTSL = cmds.textScrollList()

        # Required items
        cmds.text(label = '')
        cmds.text(font = 'boldLabelFont', label = 'Required Item Sets')
        cmds.rowLayout(nc = 2)
        cmds.button(label = 'New Set', c = self.reqSetNew, bgc = [.55, .46, .46])
        cmds.button(label = 'Delete Selected Set', c = self.reqSetRemove, bgc = [.55, .46, .46])
        cmds.setParent('..')
        cmds.text(label = 'Sets')
        cmds.rowLayout(nc = 1)
        self.reqItemsSetsTSL = cmds.textScrollList(height = 100, sc = self.populateSetValues)
        cmds.setParent('..')
        cmds.text(label = 'Items')
        self.reqItemsTSL = cmds.textScrollList(height = 100)
        cmds.rowLayout(nc = 3)
        self.reqItemsAdd = cmds.textField(enterCommand = self.addRequiredItem, aie = True, bgc = [.55, .46, .46])
        cmds.button(label = 'Add Item', c = self.addRequiredItem, bgc = [.55, .46, .46])
        cmds.button(label = 'Remove Item', c = self.removeRequiredItem, bgc = [.55, .46, .46])

        cmds.setParent('..')
        cmds.setParent('..')
        cmds.setParent('..')

        # SAItems tab
        sequenceTab = cmds.columnLayout('SAItems')
        cmds.text(label = '')

        cmds.columnLayout()
        cmds.text(font = 'boldLabelFont', label = 'SAItems')

        cmds.rowLayout(nc = 2)
        cmds.button(label = 'Duplicate SAItem', c = self.duplicateSAItem, bgc = [.55, .46, .46])
        cmds.button(label = 'Delete SAItem', c = self.deleteSAItem, bgc = [.55, .46, .46])
        cmds.setParent('..')

        self.SAItemsTSL = cmds.textScrollList(height = 100, sc = self.populateSAItemsValues)
        self.populateSAItemsTSL()

        cmds.rowLayout(nc = 3)
        self.SAItemsSearchField = cmds.textField(cc = self.searchSAItems, ec = self.searchSAItems, aie = True)
        cmds.button(label = 'Search', c = self.searchSAItems, bgc = [.55, .46, .46])
        cmds.setParent('..')

        cmds.text(label = '')
        cmds.rowLayout(nc = 3)
        cmds.text(label = 'Mesh')
        self.SAItemsMeshField = cmds.textField(cc = self.saveSAItemsUI, bgc = [.55, .46, .46])
        cmds.button(label = 'Browse', bgc = [.55, .46, .46], c = self.browseSAItemsMesh)
        cmds.setParent('..')

        cmds.rowLayout(nc = 2)
        cmds.text(label = 'Slot Name')
        self.SAItemsSlotNameOM = cmds.optionMenu(cc = self.saveSAItemsUI, bgc = [.55, .46, .46])
        self.populateSAItemsSlotNameOM()
        cmds.setParent('..')

        cmds.rowLayout(nc = 3)
        cmds.text(label = 'Texture')
        self.SAItemsTextureField = cmds.textField(cc = self.saveSAItemsUI, bgc = [.55, .46, .46])
        cmds.button(label = 'Browse', bgc = [.55, .46, .46], c = self.browseSAItemsTexture)
        cmds.setParent('..')

        cmds.rowLayout(nc = 2)
        cmds.text(label = 'Attach Joint')
        self.SAItemsAttachJointField = cmds.textField(cc = self.saveSAItemsUI, bgc = [.55, .46, .46])
        cmds.setParent('..')


        cmds.showWindow('jsonWindow')
        cmds.window('jsonWindow', edit = True, topLeftCorner = (100,0))
        cmds.window('jsonWindow', edit = True, w = 335, h = 450)

    def addSAItem(self, junk = None):
        """ Adds an item from the SAItem option menu to the spawned item list """
        # Get the value of the option menu

        self.getCurrentSegment()
        segJson = self.animationJsonTree.penguin.segments[self.currentSegment]
        item = cmds.optionMenu(self.spawnedItemsSAItemsOM, q = True, v = True)
        # allItems will return None if there are no items in the textScrollList
        # Make sure we have something to iterate through
        allItems = cmds.textScrollList(self.segmentSpawnedItemsTSL, q = True, ai = True)
        if not allItems:
            allItems = []
        # Iterate through the items gathered from the textScrollList
        if item not in allItems:
            cmds.textScrollList(self.segmentSpawnedItemsTSL, e = True, append = item)
            segJson.spawnedItems[item] = fig.Tree({'mma':'','visibility':''})
            # Clear the textField
            cmds.textField(self.segmentSpawnedItems, e = True, tx = '')
        else:
            cmds.confirmDialog(message = 'There is already a %s entry.' % item)


    def browseSAItemsMesh(self, junk = None):
        """ Browse for the SAItems mesh """

        selected = cmds.fileDialog2(dir = self.mmfFilePath, fm = 1, cap = 'Select', ds = True)[0]
        if selected:
            cmds.textField(self.SAItemsMeshField, e = True, tx = selected.split('/')[-1])
        self.saveSAItemsUI()

    def browseSAItemsTexture(self, junk = None):
        """ Browse for the SAItems Texture """
        pass

        selected = cmds.fileDialog2(dir = self.mmfFilePath, fm = 1, cap = 'Select', ds = True)[0]
        if selected:
            cmds.textField(self.SAItemsTextureField, e = True, tx = selected.split('/')[-1])

        self.saveSAItemsUI()

    def browseMMA(self, junk = None):
        """ Browse for the spawned item's mma file """

        selected = cmds.fileDialog2(dir = self.animFilePath, fm = 1, cap = 'Select', ds = True)[0]
        if selected:
            cmds.textField(self.segmentSpawnedItemsMMA, e = True, tx = selected.split('/')[-1])

    def browseAnimFile(self, junk = None):
        """ Browse for the Anim File attribute """

        selected = cmds.fileDialog2(dir = self.animFilePath, fm = 1, cap = 'Select', ds = True)[0]
        if selected:
            cmds.textField(self.segmentAnimFileField, e = True, tx = selected.split('/')[-1])

    def browseAnimIcon(self, junk = None):
        """ Browse for the Anim Icon attribute """

        selected = cmds.fileDialog2(dir = self.animIconPath, fm = 1, cap = 'Select', ds = True)[0]
        if selected:
            cmds.textField(self.segmentIconFileField, e = True, tx = selected)

    def browseSourceFile(self, junk = None):
        """ Browse for the source file attribute """

        selected = cmds.fileDialog2(dir = self.sourceFilePath, fm = 1, cap = 'Select', ds = True)[0]
        if selected:
            cmds.textField(self.segmentSourceFileField, e = True, tx = selected)

    def browseStaticFile(self, junk = None):
        """ Browse for the static file attribute """

        selected = cmds.fileDialog2(dir = self.staticFilePath, fm = 1, cap = 'Select', ds = True)[0]
        if selected:
            cmds.textField(self.segmentStaticFileField, e = True, tx = selected)

    def changeTab(self, junk = None):
        """ Tries to resave the info """

        try:
            self.saveSegmentUI()
        except:
            pass
        try:
            self.saveSequenceUI()
        except:
            pass

    def browseSpriteAnimFile(self, junk = None):
        """ Browse for the anim file attribute """

        selected = cmds.fileDialog2(dir = self.spriteAnimFilePath, fm = 1, cap = 'Select', ds = True)[0]
        if selected:
            selected = selected.split('/')[-1]
            cmds.textField(self.spriteAnimFile, e = True, tx = selected)

    def browseAnimDef(self, junk = None):
        """ Browse for the anim def attribute """

        selected = cmds.fileDialog2(dir = self.spriteAnimFilePath, fm = 1, cap = 'Select', ds = True)[0]
        if selected:
            selected = selected.split('/')[-1]
            cmds.textField(self.spriteAnimDef, e = True, tx = selected)

    def searchSAItems(self, junk = None):
        """ Searches the SAItems textScrollList """

        # Get the value of the textField
        val = cmds.textField(self.SAItemsSearchField, q = True, tx = True)

        # Repopulate the textScrollList with the searched value
        self.populateSAItemsTSL(search = val)

    def searchSegments(self, junk = None):
        """ Searches the segments textScrollList """

        # Get the value of the textField
        val = cmds.textField(self.segmentSearchField, q = True, tx = True)

        # Repopulate the textScrollList with the searched value
        self.populateSegmentTSL(search = val)

    def searchSequences(self, junk = None):
        """ Searches the sequences textScrollList """

        # Get the value of the textField
        val = cmds.textField(self.sequenceSearchField, q = True, tx = True)

        # Repopulate the textScrollList with the searched value
        self.populateSequenceTSL(search = val)

    def addRequiredItem(self, junk = None):
        """ Add the required item from the textField to the textScrollList """

        # Get current sequence
        self.getCurrentSequence()

        # Get current sequence set
        self.getCurrentSequenceSet()

        # Get the fig tree
        seqJson = self.getSequenceTree()

        # Get the value from the textField
        text = cmds.textField(self.reqItemsAdd, q = True, tx = True)

        if text and text not in seqJson[self.currentSequence]['requiredItems'][self.currentSequenceSet - 1]:
            seqJson[self.currentSequence]['requiredItems'][self.currentSequenceSet - 1].append(text)
            # Reload the textScrollLists
            self.populateSetNames()
            # Select the previously selected required item set
            cmds.textScrollList(self.reqItemsSetsTSL, e = True, sii = self.currentSequenceSet)
            # Populate the set values
            self.populateSetValues()
            # Clear the textField
            cmds.textField(self.reqItemsAdd, e = True, tx = '')

    def removeRequiredItem(self, junk = None):
        """ Removes the required item from the textScrollList """

        # Get current sequence
        self.getCurrentSequence()

        # Get current sequence set
        self.getCurrentSequenceSet()

        # Get the fig tree
        seqJson = self.getSequenceTree()

        # Get selected item
        item = cmds.textScrollList(self.reqItemsTSL, q = True, si = True)[0]

        if item:
            # Rebuild the list
            newList = []
            count = 0
            for i in seqJson[self.currentSequence]['requiredItems'][self.currentSequenceSet - 1]:
                if i != item:
                    newList.append(i)
            seqJson[self.currentSequence]['requiredItems'][self.currentSequenceSet - 1] = newList
            # Populate the set values
            self.populateSetValues()

    def reqSetNew(self, junk = None):
        """ Creates a new set of required items """
        
        # Get current sequence
        self.getCurrentSequence()

        # Get the fig tree
        seqJson = self.getSequenceTree()

        # Add to the list in the fig tree
        seqJson[self.currentSequence]['requiredItems'].append([])

        # Call to update the textScrollLists
        self.populateSetNames()
        
    def reqSetRemove(self, junk = None):
        """ Deletes a set of required items """

        # Get current sequence
        self.getCurrentSequence()

        # Get the fig tree
        seqJson = self.getSequenceTree()

        # Get the index of the selected item
        try:
            selIndex = cmds.textScrollList(self.reqItemsSetsTSL, q = True, sii = True)[0] - 1
        except:
            cmds.confirmDialog(message = 'Could not delete segment set - Is there one selected?')
            return

        # Loop through the list and delete the selected list
        newList = []
        count = 0
        for i in seqJson[self.currentSequence]['requiredItems']:
            if count != selIndex:
                newList.append(i)
            count += 1
        seqJson[self.currentSequence]['requiredItems'] = newList

        # Repopulate the textScrollList
        self.populateSetNames()

    def populateSpawnedItemsSAItemsOM(self, junk = None, append = None):
        """ Populates the option menu for selecting an SAItem for the spawned items in a segment """
        items = self.SAItemsJsonTree['items'].keys()
        items.sort()
        for i in items:
            cmds.menuItem(i)

    def populateSetNames(self, junk = None):
        """ Populates the required item set names """

        # Get current sequence
        self.getCurrentSequence()

        # Get the fig tree
        seqJson = self.getSequenceTree()
        
        # Get list of required items
        reqItemsList = seqJson[self.currentSequence].requiredItems

        # Clear out both textScrollLists
        cmds.textScrollList(self.reqItemsSetsTSL, e = True, ra = True)
        cmds.textScrollList(self.reqItemsTSL, e = True, ra = True)
        for i in range(0, len(reqItemsList)):
            cmds.textScrollList(self.reqItemsSetsTSL, e = True, append = 'reqItemSet_%s' % str(i+1))

    def populateSAItemsValues(self, junk = None):
        """ Populates the value of the SAItems """

        # Get current SAItems
        self.getCurrentSAItem()

        # Get the fig tree
        SAItemsJson = self.getSAItemsTree()

        cmds.textField(self.SAItemsMeshField, e = True, tx = SAItemsJson[self.currentSAItem]['mesh'])
        cmds.optionMenu(self.SAItemsSlotNameOM, e = True, v = SAItemsJson[self.currentSAItem]['slotName'])
        cmds.textField(self.SAItemsTextureField, e = True, tx = SAItemsJson[self.currentSAItem]['texture'])
        cmds.textField(self.SAItemsAttachJointField, e = True, tx = SAItemsJson[self.currentSAItem]['attachJoint'])

    def populateSetValues(self, junk = None):
        """ Populates the value of the required items sets """

        # Get current sequence
        self.getCurrentSequence()

        # Get the fig tree
        seqJson = self.getSequenceTree()

        # Clear the list
        cmds.textScrollList(self.reqItemsTSL, e= True, ra = True)

        # Get the index number from the sets text scroll list
        index = cmds.textScrollList(self.reqItemsSetsTSL, q = True, sii = True)[0] - 1

        # Fill in the textScrollList with the list from the list of lists
        for i in seqJson[self.currentSequence]['requiredItems'][index]:
            cmds.textScrollList(self.reqItemsTSL, e = True, append = i)

    def populateSAItemsTSL(self, search = None):
        """ Populates the SAItems text scroll list """
        cmds.textScrollList(self.SAItemsTSL, e = True, removeAll = True)
        newList = self.SAItemsJsonTree['items'].keys()
        newList.sort()
        print 'newList:', newList
        for item in newList:
            if not search:
                cmds.textScrollList(self.SAItemsTSL, e = True, append = item)
            else:
                if search.lower() in item.lower():
                    cmds.textScrollList(self.SAItemsTSL, e = True, append = item)


    def populateSegmentTSL(self, search = None):
        """ Populates the segment text scroll list """
        cmds.textScrollList(self.segmentTSL, e = True, removeAll = True)
        newList = self.animationJsonTree.penguin.segments.keys()
        newList.sort()
        for segment in newList:
            if not search:
                cmds.textScrollList(self.segmentTSL, e = True, append = segment)
            else:
                if search.lower() in segment.lower():
                    cmds.textScrollList(self.segmentTSL, e = True, append = segment)

    def populateSeqSegTSL(self):
        """ Populates the sequence segment textScrollList """
        cmds.textScrollList(self.seqSegTSL, e = True, removeAll = True)
        if self.currentSequence:
            seqList = self.getSequenceTree()
            # Get the segments
            segs = seqList[self.currentSequence]['segments']
            if not segs:
                segs = []
            for segment in segs:
                cmds.textScrollList(self.seqSegTSL, e = True, append = segment)

    def populateSAItemsSlotNameOM(self, junk = None):
        """ Populate slot name option menu """
        for i in self.slotList:
            cmds.menuItem(i)

    def populateCategory(self):
        """ Populates category option menus """
        for cat in ['', 'idle', 'special', 'idle_long']:
            cmds.menuItem(cat)

    def populateSeqSegDropdown(self):
        """ Fills in the sequence segment dropdown """

        # Get a list of segments
        segments = self.getSegmentTree().keys()
        segments.sort()
        for seg in segments:
            try:
                cmds.menuItem(seg)
            except:
                pass

    def addSegmentToSequence(self, junk = None):
        """ Adds segment from the dropdown box to the seqSeg textScrollList """

        # Get the current segment from the dropdown box
        segment = cmds.optionMenu(self.seqSegDropdown, q = True, v = True)
        # Add it to the textScrollList
        cmds.textScrollList(self.seqSegTSL, e = True, append = segment)
        # Remove it from the json
        seqJson = self.getSequenceTree()
        seqJson[self.currentSequence]['segments'] = cmds.textScrollList(self.seqSegTSL, q = True, ai = True)
            
    def removeSegmentFromSequence(self, junk = None):
        """ Removes a segment from a sequence """

        # Get the current segment from the dropdown box
        segment = cmds.textScrollList(self.seqSegTSL, q = True, sii = True)
        # Remove it from the textScrollList
        cmds.textScrollList(self.seqSegTSL, e = True, rii = segment)
        # Add it to the json
        seqJson = self.getSequenceTree()
        seqJson[self.currentSequence]['segments'] = cmds.textScrollList(self.seqSegTSL, q = True, ai = True)


    def animationSegmentSelected(self):
        """ Fills in data when a segment is selected """

        # Check if the json has been changed at all without saving
        self.currentSegment = cmds.textScrollList('animationSegments', q = True, si = True)[0]

        self.populateSegmentUI()

    def animationSequenceSelected(self):
        """ Fills in data when a sequence is selected """

        # Check if the json has been changed at all without saving
        self.currentSequence = cmds.textScrollList(self.sequenceTSL, q = True, si = True)[0]

        self.populateSeqSegTSL()
        self.populateSequenceUI()

    def duplicateSAItem(self, junk = None):
        """ Duplicates the current SAItem """

        self.getCurrentSAItem()

        SAItemsJson = self.getSAItemsTree()

        # Ask for a name
        cmds.promptDialog(message = 'Enter a name', tx = self.currentSAItem)
        name = cmds.promptDialog(q = True, text = True)

        # Add to the json
        tempEntry = SAItemsJson[self.currentSAItem]
        SAItemsJson[name] = tempEntry.clone()
        
        # Repopulate the SAItem textScrollList
        self.reloadSAItemsTSL(SAItemsJson)

        cmds.textScrollList(self.SAItemsTSL, e = True, si = name)

    def duplicateSegment(self, junk = None):
        """ Duplicates the current segment """

        self.getCurrentSegment()

        # Get copy of json
        segJson = self.getSegmentTree()

        # Ask for a name
        cmds.promptDialog(message = 'Enter a name', tx = self.currentSegment)
        name = cmds.promptDialog(q = True, text = True)

        # Add to the json
        tempEntry = segJson[self.currentSegment]
        segJson[name] = tempEntry.clone()
        
        # Repopulate the sequence segment textScrollList
        self.populateSeqSegDropdown()

        # Reset the segment textScrollList
        self.reloadSegmentTSL(segJson)
        
        # Select the newly created sequence and call the associated function
        cmds.textScrollList(self.segmentTSL, e = True, si = name)
        self.animationSegmentSelected()

    def duplicateSequence(self, junk = None):
        """ Duplicates the current sequence """

        self.getCurrentSequence()

        # Get copy of json
        seqJson = self.getSequenceTree()

        # Ask for a name
        cmds.promptDialog(message = 'Enter a name')
        name = cmds.promptDialog(q = True, text = True)

        # Add to the json
        tempEntry = seqJson[self.currentSequence]
        seqJson[name] = tempEntry.clone()
        seqJson[name]['name'] = name

        # Reset the sequence textScrollList
        self.reloadSequenceTSL(seqJson)
        
        # Select the newly created sequence and call the associated function
        cmds.textScrollList(self.sequenceTSL, e = True, si = name)
        self.animationSequenceSelected()

    def deleteSAItem(self, junk = None):
        """ Deletes the selected SAItem """

        self.getCurrentSAItem()
        SAItemsJson = self.getSAItemsTree()

        del(SAItemsJson[self.currentSAItem])
        self.reloadSAItemsTSL(SAItemsJson)

    def deleteSegment(self, junk = None):
        """ Deletes the selected segment """

        self.getCurrentSegment()
        segJson = self.getSegmentTree()

        del(segJson[self.currentSegment])
        self.reloadSegmentTSL(segJson)

    def deleteSequence(self, junk = None):
        """ Deletes the selected sequence """

        self.getCurrentSequence()
        seqJson = self.getSequenceTree()

        del(seqJson[self.currentSequence])
        self.reloadSequenceTSL(seqJson)

    def buildSequenceFromSegment(self, junk = None):
        """ Takes the current segment and creates a sequence for it """

        # Get current segment
        self.getCurrentSegment()
        # Get the json
        seqJson = self.getSequenceTree()
        # Copy the empty sequence then enter the data
        dup = seqJson.zEmptySeq.clone()
        dup.name = self.currentSegment + 'Seq'
        dup.segments = [self.currentSegment]
        seqJson[self.currentSegment + 'Seq'] = dup
        cmds.textScrollList(self.sequenceTSL, e = True, si = self.currentSegment + 'Seq')
        self.populateSequenceUI()
        self.populateSeqSegTSL()

    def reloadSegmentTSL(self, segJson = None):
        """ Reloads the segment textScrollList """
        # Reload textScrollList
        cmds.textScrollList(self.segmentTSL, e = True, ra = True)
        segments = segJson.keys()
        segments.sort()
        for item in segments:
            cmds.textScrollList(self.segmentTSL, e = True, append = item)

    def reloadSAItemsTSL(self, SAItemsJson = None):
        """ Reloads the SAItems textScrollList """
        # Reload SAItems
        cmds.textScrollList(self.SAItemsTSL, e = True, ra = True)
        SAItems = SAItemsJson.keys()
        SAItems.sort()
        for item in SAItems:
            cmds.textScrollList(self.SAItemsTSL, e = True, append = item)

    def reloadSequenceTSL(self, seqJson = None):
        """ Reloads the sequence textScrollList """
        # Reload textScrollList
        cmds.textScrollList(self.sequenceTSL, e = True, ra = True)
        sequences = seqJson.keys()
        sequences.sort()
        for item in sequences:
            cmds.textScrollList(self.sequenceTSL, e = True, append = item)

    def getCurrentSequenceSet(self, junk = None, index = True):
        """ Returns the index of the current item set of the sequence """

        # Get the index of the selected sequence set
        self.currentSequenceSet = cmds.textScrollList(self.reqItemsSetsTSL, q = True, sii = True)[0]
        if not self.currentSequenceSet:
            cmds.confirmDialog(message = 'No required item set selected')
            return

    def getCurrentSegment(self):
        """ Gets the current segment """

        # Get current segment
        try:
            self.currentSegment = cmds.textScrollList(self.segmentTSL, q = True, si = True)[0]
        except:
            raise Exception, 'Select a segment!'

    def getCurrentSAItem(self):
        """ Gets the current SAItems """

        # Get current SAItems
        try:
            self.currentSAItem = cmds.textScrollList(self.SAItemsTSL, q = True, si = True)[0]
        except:
            raise Exception, 'Select an SAItems!'

    def getCurrentSequence(self):
        """ Gets the current sequence """

        # Get current sequence
        try:
            self.currentSequence = cmds.textScrollList(self.sequenceTSL, q = True, si = True)[0]
        except:
            raise Exception, 'Select a sequence!'

    def getSegmentTree(self):
        """ Gets the segment tree """

        return self.animationJsonTree.penguin.segments

    def getSequenceTree(self):
        """ Gets the sequence tree """

        return self.animationJsonTree.penguin.sequences

    def getSAItemsTree(self):
        """ Gets the SAItems tree """

        return self.SAItemsJsonTree['items']

    def moveSegment(self, direction):
        """ Returns a function that moves the segment """

        def move(junk = None, direction = direction):
            # Rearrange the list
            # Get the list
            segList = cmds.textScrollList(self.seqSegTSL, q = True, ai = True)
            # Get the index
            selectedSegIndex = cmds.textScrollList(self.seqSegTSL, q = True, sii = True)[0] - 1

            newList = []
            skip = False
            if direction == 'up':
                for i in range(len(segList)):
                    if i == selectedSegIndex:
                        temp = newList[-1]
                        newList[-1] = segList[i]
                        newList.append(temp)
                    else:
                        newList.append(segList[i])
            elif direction == 'down':
                for i in range(len(segList)):
                    if i == selectedSegIndex:
                        newList.append(segList[i + 1])
                        newList.append(segList[i])
                        skip = True
                    else:
                        if not skip:
                            newList.append(segList[i])
                        else:
                            skip = False

            # Get the json and whatnot
            seqJson = self.getSequenceTree()
            self.getCurrentSequence()
            seqJson[self.currentSequence]['segments'] = newList
            # Reload the textScrollList
            self.populateSeqSegTSL()
            # Reselect the index
            if direction == 'up':
                cmds.textScrollList(self.seqSegTSL, e = True, sii = selectedSegIndex)
            elif direction == 'down':
                cmds.textScrollList(self.seqSegTSL, e = True, sii = selectedSegIndex + 2)


        return move

    def stringToBool(self, val):
        """ Converts string to a boolean """
        if val == '0' or val == False:
            return False
        else:
            return True

    def boolToString(self, val):
        """ Converts a boolean to a string """
        if val == True:
            return '1'
        else:
            return '0'

    def populateSegmentUI(self):
        """ Fills in all the checkboxes and text fields and whatnot """

        # Make a copy of the tree
        segJson = self.animationJsonTree.penguin.segments[self.currentSegment]
        # segJson.show()

        if segJson.category not in ['', 'idle', 'special']:
            segJson.category = ''
        cmds.optionMenu(self.segmentCategoryOM, e = True, v = segJson.category, cc = self.saveSegmentUI)
        cmds.checkBox(self.segmentBroadcastCB, e = True, v = self.stringToBool(segJson.broadcast))
        cmds.checkBox(self.segmentFaceMouseCB, e = True, v = self.stringToBool(segJson.faceMouse))
        cmds.checkBox(self.segmentFaceCameraCB, e = True, v = self.stringToBool(segJson.faceCamera))
        cmds.checkBox(self.segmentRotatableCB, e = True, v = self.stringToBool(segJson.rotatable))
        cmds.checkBox(self.segmentLoopCB, e = True, v = self.stringToBool(segJson.loop))
        cmds.checkBox(self.segmentHoldCB, e = True, v = self.stringToBool(segJson.hold))

        cmds.textField(self.segmentStartFrameField, e = True, tx = segJson.startFrame)
        cmds.textField(self.segmentEndFrameField, e = True, tx = segJson.endFrame)
        cmds.textField(self.segmentAnimFileField, e = True, tx = segJson.animFile)
        cmds.textField(self.segmentAnimIconField, e = True, tx = segJson.animIcon)
        cmds.textField(self.segmentSourceFileField, e = True, tx = segJson.sourceFile)
        # TODO: Clean this crap code up!
        try:
            print segJson.animCallbackData
        except:
            segJson['animCallbackData'] = ''
        if segJson.animCallbackData == str(segJson.animCallbackData):
            cmds.textField(self.segmentAnimCallbackDataField, e = True, tx = segJson.animCallbackData)

        # Fill in spawned items
        cmds.textScrollList(self.segmentSpawnedItemsTSL, e = True, removeAll = True)
        for spawned in segJson.spawnedItems:
            cmds.textScrollList(self.segmentSpawnedItemsTSL, e = True, append = spawned)

        # Sprite info
        cmds.textField(self.spriteStartFrame, e = True, tx = segJson.sprite.showFrame)
        cmds.textField(self.spriteHideFrame, e = True, tx = segJson.sprite.hideFrame)
        cmds.textField(self.spriteStaticFile, e = True, tx = segJson.sprite.staticFile)
        cmds.textField(self.spriteAnimFile, e = True, tx = segJson.sprite.animFile)
        cmds.textField(self.spriteAnimDef, e = True, tx = segJson.sprite.animDef)
        cmds.textField(self.spriteRegistrationX, e = True, tx = segJson.sprite.registration.x)
        cmds.textField(self.spriteRegistrationY, e = True, tx = segJson.sprite.registration.y)
        cmds.textField(self.spritePositionX, e = True, tx = segJson.sprite.position.x)
        cmds.textField(self.spritePositionY, e = True, tx = segJson.sprite.position.y)
        cmds.checkBox(self.spriteLoop, e = True, v = self.stringToBool(segJson.sprite.loop))
        cmds.textField(self.spriteTotalFrames, e = True, tx = segJson.sprite.totalSpriteFrames)
        cmds.textField(self.spriteSourceSizeX, e = True, tx = segJson.sprite.sourceSize.x)
        cmds.textField(self.spriteSourceSizeY, e = True, tx = segJson.sprite.sourceSize.y)
        cmds.textField(self.spriteImagePath, e = True, tx = segJson.sprite.imagePath)

        # Sound info
        cmds.textField(self.soundNameField, e = True, tx = segJson.sound)
        cmds.textField(self.soundFrameField, e = True, tx = segJson.soundFrame)
        cmds.checkBox(self.soundLoopCB, e = True, v = self.stringToBool(segJson.soundLoop))

        print 'omgfg!!!!:', segJson.hideFrame, ' ... good grief'
        cmds.textField(self.hideFrameField, e = True, tx = segJson.hideFrame)

        # Slot hiding
        for slot in self.slotCheckboxes:
            cmds.checkBox(self.slotCheckboxes[slot], e = True, v = 0)
        for slot in segJson.slotVisibility:
            if slot in self.slotCheckboxes:
                cmds.checkBox(self.slotCheckboxes[slot], e = True, v = 1)



    def populateSequenceUI(self, junk = None):
        """ Fills in all the checkboxes and text fields and whatnot """

        # Get the fig tree
        seqJson = self.getSequenceTree()
        # Get the current sequence
        self.getCurrentSequence()

        # Store the name
        cmds.textField(self.sequenceNameField, e = True, tx = seqJson[self.currentSequence].name)

        # Loop checkbox
        cmds.checkBox(self.sequenceLoopCB, e = True, v = self.stringToBool(seqJson[self.currentSequence].loop))

        # Populate required items sets
        self.populateSetNames()

    def saveSAItemsUI(self, junk = None):
        """ Puts the info into the SAItems json """
        self.getCurrentSAItem()
        SAItemsJson = self.SAItemsJsonTree['items'][self.currentSAItem]
        SAItemsJson['mesh'] = cmds.textField(self.SAItemsMeshField, q = True, tx = True)
        SAItemsJson['slotName'] = cmds.optionMenu(self.SAItemsSlotNameOM, q = True, v = True)
        SAItemsJson['texture'] = cmds.textField(self.SAItemsTextureField, q = True, tx = True)
        SAItemsJson['attachJoint'] = cmds.textField(self.SAItemsAttachJointField, q = True, tx = True)

    def saveSegmentUI(self, junk = None):
        """ Puts the info back into the json """

        # Raise error if no segment is selected
        selected = cmds.textScrollList(self.segmentTSL, q = True, si = True)
        if not selected:
            return

        # Make a copy of the tree
        segJson = self.animationJsonTree.penguin.segments[self.currentSegment]
        # segJson.show()

        segJson.category = cmds.optionMenu(self.segmentCategoryOM, q = True, v = True)
        segJson.broadcast = self.boolToString(cmds.checkBox(self.segmentBroadcastCB, q = True, v = True))
        segJson.faceMouse = self.boolToString(cmds.checkBox(self.segmentFaceMouseCB, q = True, v = True))
        segJson.faceCamera = self.boolToString(cmds.checkBox(self.segmentFaceCameraCB, q = True, v = True))
        segJson.rotatable = self.boolToString(cmds.checkBox(self.segmentRotatableCB, q = True, v = True))
        segJson.loop = self.boolToString(cmds.checkBox(self.segmentLoopCB, q = True, v = True))
        segJson.hold = self.boolToString(cmds.checkBox(self.segmentHoldCB, q = True, v = True))

        segJson.startFrame = cmds.textField(self.segmentStartFrameField, q = True, tx = True)
        segJson.endFrame = cmds.textField(self.segmentEndFrameField, q = True, tx = True)
        segJson.animFile = cmds.textField(self.segmentAnimFileField, q = True, tx = True)
        segJson.animIcon = cmds.textField(self.segmentAnimIconField, q = True, tx = True)
        segJson.sourceFile = cmds.textField(self.segmentSourceFileField, q = True, tx = True)
        segJson.animCallbackData = cmds.textField(self.segmentAnimCallbackDataField, q = True, tx = True)

        # Fill in spawned items

        # Fix old messed up spawned item hierarchies
        if type(segJson.spawnedItems) == dict:
            segJson.spawnedItems = fig.Tree(segJson.spawnedItems)

        # Get selected spawned item
        si = cmds.textScrollList(self.segmentSpawnedItemsTSL, q = True, si = True)
        if not si:
            si = [None]
        if si[0]:
            mma = cmds.textField(self.segmentSpawnedItemsMMA, q = True, tx = True)
            visibility = cmds.textField(self.segmentSpawnedItemsVisibility, q = True, tx = True)
            visList = visibility.split(',')
            if len(visList) == 1 and visList[0] == '':
                visList = []
            segJson.spawnedItems[si[0]] = fig.Tree({'mma':mma, 'visibility':visList})

        # Sprite info
        segJson.sprite.showFrame = cmds.textField(self.spriteStartFrame, q = True, tx = True)
        segJson.sprite.hideFrame = cmds.textField(self.spriteHideFrame, q = True, tx = True)
        segJson.sprite.staticFile = cmds.textField(self.spriteStaticFile, q = True, tx = True)
        segJson.sprite.animFile = cmds.textField(self.spriteAnimFile, q = True, tx = True)
        segJson.sprite.animDef = cmds.textField(self.spriteAnimDef, q = True, tx = True)
        segJson.sprite.registration.x = cmds.textField(self.spriteRegistrationX, q = True, tx = True)
        segJson.sprite.registration.y = cmds.textField(self.spriteRegistrationY, q = True, tx = True)
        segJson.sprite.position.x = cmds.textField(self.spritePositionX, q = True, tx = True)
        segJson.sprite.position.y = cmds.textField(self.spritePositionY, q = True, tx = True)
        segJson.sprite.loop = self.boolToString(cmds.checkBox(self.spriteLoop, q = True, v = True))
        segJson.sprite.totalSpriteFrames = cmds.textField(self.spriteTotalFrames, q = True, tx = True)
        segJson.sprite.sourceSize.x = cmds.textField(self.spriteSourceSizeX, q = True, tx = True)
        segJson.sprite.sourceSize.y = cmds.textField(self.spriteSourceSizeY, q = True, tx = True)
        segJson.sprite.imagePath = cmds.textField(self.spriteImagePath, q = True, tx = True)

        # Sound info
        segJson.sound = cmds.textField(self.soundNameField, q = True, tx = True)
        segJson.soundFrame = cmds.textField(self.soundFrameField, q = True, tx = True)
        segJson.soundLoop = self.boolToString(cmds.checkBox(self.soundLoopCB, q = True, v = True))

        segJson.hideFrame = cmds.textField(self.hideFrameField, q = True, tx = True)

        # Slot hiding stuff
        slotHideList = []
        for i in self.slotCheckboxes:
            val = cmds.checkBox(self.slotCheckboxes[i], q = True, v = True)
            if val:
                slotHideList.append(i)
        segJson.slotVisibility = slotHideList

        # Store the plane position
        if cmds.objExists('effectsPlane'):
            segJson.mayaPlanePosition = self.planePosition()
        
        # Shift keyframes if there is a plane
        try:
            self.shiftKeyframes()
        except:
            pass

    def saveSequenceUI(self, junk = None):
        """ Saves the info from the ui to the json """

        # Get the fig tree
        seqJson = self.getSequenceTree()
        # Get the current sequence
        self.getCurrentSequence()

        # Store the name
        seqJson[self.currentSequence].name = cmds.textField(self.sequenceNameField, q = True, tx = True)

        # Store loop info
        seqJson[self.currentSequence].loop = self.boolToString(cmds.checkBox(self.sequenceLoopCB, q = True, v = True))

    def populateSequenceTSL(self, search = None):
        """ Populates the sequence text scroll list """
        # Get the value from the textScrollList
        cmds.textScrollList(self.sequenceTSL, e = True, removeAll = True)
        # Get the keys of the sequence names and sort
        newList = self.animationJsonTree.penguin.sequences.keys()
        newList.sort()
        for sequence in newList:
            # If searching, display only items with the search text
            if not search:
                cmds.textScrollList(self.sequenceTSL, e = True, append = sequence)
            else:
                if search.lower() in sequence.lower():
                    cmds.textScrollList(self.sequenceTSL, e = True, append = sequence)

    def checkOutJson(self, junk = None):
        """ Checks out the animation json file """

        abUser = abm.getCurrentUserLock(self.animationJsonPath)
        abm.flush(self.animationJsonPath)
        if not abUser:
            try:
                abm.checkOutFile(self.animationJsonPath, comment = 'Checked in from animJsonEditor')
            except:
                cmds.error('Unable to check out %s'%self.animationJsonPath)

    def saveSAItemsJson(self, junk = None):
        """ Saves out the SAItems json file """

        try:
            self.saveSAItemsUI()
        except:
            pass

        abUser = abm.getCurrentUserLock(self.SAItemsJsonPath)
        abm.flush(self.SAItemsJsonPath)
        if not abUser:
            try:
                abm.checkOutFile(self.SAItemsJsonPath)
            except:
                cmds.error('Unable to check out %s'%self.SAITemsJsonPath)
            # Write to the json file
            self.SAItemsJsonTree.plant(self.SAItemsJsonPath)
            try:
                abm.checkInFile(self.SAItemsJsonPath, comment = 'Checked in from animJsonEditor')
            except:
                cmds.error('Unable to check out %s'%self.SAItemsJsonPath)
        else:
            if abUser != self.user:
                cmds.error('The json file is checked out by %s. Have them check the file back in.'%self.SAITemsJsonPath)
            else:
                try:
                    abm.checkInFile(self.SAItemsJsonPath)
                except:
                    cmds.error('Unable to check out %s'%self.SAItemsJsonPath)

    def saveAnimationJson(self, junk = None):
        """ Saves out the json file """

        try:
            self.saveSegmentUI()
        except:
            pass
        try:
            self.saveSequenceUI()
        except:
            pass

        abUser = abm.getCurrentUserLock(self.animationJsonPath)
        abm.flush(self.animationJsonPath)
        if not abUser:
            try:
                abm.checkOutFile(self.animationJsonPath)
            except:
                cmds.error('Unable to check out %s'%self.animationJsonPath)
            # Write to the json file
            self.animationJsonTree.plant(self.animationJsonPath)
            try:
                abm.checkInFile(self.animationJsonPath)
            except:
                cmds.error('Unable to check out %s'%self.animationJsonPath)
        else:
            if abUser != self.user:
                cmds.error('The json file is checked out by %s. Have them check the file back in.'%self.animationJsonPath)
            else:
                try:
                    abm.checkInFile(self.animationJsonPath)
                except:
                    cmds.error('Unable to check out %s'%self.animationJsonPath)

    def getLatestJson(self, junk = None, reloadWindow = True):
        """ Gets the latest json file """

        abm.flush(self.animationJsonPath)
        abm.getLatest(self.animationJsonPath)
        self.animationJsonTree = fig.Tree(self.animationJsonPath)
        if reloadWindow:
            self.buildUI()

    def getLatestSAItemsJson(self, junk = None, reloadWindow = True):
        """ Gets the latest SAItems json file """

        abm.flush(self.SAItemsJsonPath)
        abm.getLatest(self.SAItemsJsonPath)
        self.SAItemsJsonTree = fig.Tree(self.SAItemsJsonPath)
        if reloadWindow:
            self.buildUI()

    def segmentAddItem(self, junk = None):
        """ Adds a tag from the text field into the text scroll list """

        self.getCurrentSegment()
        segJson = self.animationJsonTree.penguin.segments[self.currentSegment]

        item = cmds.textField(self.segmentSpawnedItems, q = True, tx = True)
        # allItems will return None if there are no items in the textScrollList
        # Make sure we have something to iterate through
        allItems = cmds.textScrollList(self.segmentSpawnedItemsTSL, q = True, ai = True)
        if not allItems:
            allItems = []
        # Iterate through the items gathered from the textScrollList
        if item not in allItems:
            cmds.textScrollList(self.segmentSpawnedItemsTSL, e = True, append = item)
            segJson.spawnedItems[item] = fig.Tree({'mma':'','visibility':''})
            # Clear the textField
            cmds.textField(self.segmentSpawnedItems, e = True, tx = '')
        else:
            cmds.confirmDialog(message = 'There is already a %s entry.' % item)

    def segmentRemoveItem(self, junk = None):
        """ Removes a tag from the text scroll list """

        segJson = self.animationJsonTree.penguin.segments[self.currentSegment]
        currentSpawnedItem = cmds.textScrollList(self.segmentSpawnedItemsTSL, q = True, si = True)[0]
        # try:
        selected = cmds.textScrollList(self.segmentSpawnedItemsTSL, q = True, si = True)
        cmds.textScrollList(self.segmentSpawnedItemsTSL, e = True, ri = selected)
        del(segJson.spawnedItems[currentSpawnedItem])
        # except:
          #  cmds.confirmDialog(message = 'Select an item')

    def segmentSpawnedItemSelect(self, junk = None):
        """ Updates the mma and visibility fields """

        segJson = self.animationJsonTree.penguin.segments[self.currentSegment]
        currentSpawnedItem = cmds.textScrollList(self.segmentSpawnedItemsTSL, q = True, si = True)[0]
        try:
            currentSpawnedItem = cmds.textScrollList(self.segmentSpawnedItemsTSL, q = True, si = True)[0]
        except:
            cmds.confirmDialog(message = 'Select an item')
        cmds.textField(self.segmentSpawnedItemsMMA, e = True, tx = segJson.spawnedItems[currentSpawnedItem].mma)
        visStr = ''
        for i in segJson.spawnedItems[currentSpawnedItem].visibility:
            visStr += str(i)
            visStr += ','
        # TODO: I think this is a dumb way to remove the last comma - find a better way
        try:
            visStr = visStr[:-1]
        except:
            pass

        cmds.textField(self.segmentSpawnedItemsVisibility, e = True, tx = visStr)

    def validateAnimationSaved(self):
        """ Attempts to validate if the json file has been saved """
        # TODO: I don't think this is needed...
        if self.animationJsonChanged:
            save = cmds.promptDialog(title = 'Json not saved', button = ['Save', 'Do not Save'], defaultButton = 'Save')
            if save == 'Save':
                self.animationJsonChanged = False

    def matchSequenceName(self, junk = None):
        """ Sets the name string field to the name of the sequence """
        # Get the name
        name = self.currentSequence
        cmds.textField(self.sequenceNameField, e = True, tx = name)
        self.saveSequenceUI()

    # Sprite importing stuff =============================================================================================

    def importSprite(self, junk = None):
        """ Imports the sprite """

        # Get the anim file
        animFile = cmds.textField(self.spriteAnimFile, q = True, tx = True)
        print 'self.spriteAnimFile:', self.spriteAnimFile

        # If the folder exists
        folders = os.listdir(self.effectPNGPath)
        print 'folders:', folders
        candidates = []
        for folder in folders:
            if animFile.split('NUM_')[-1].replace('.png', '') in folder:
                candidates.append(folder)
        # Variables for the path
        pngPath = ''
        print 'pngPath:', pngPath
        if len(candidates) == 1:
            # DO IT
            pngPath = self.effectPNGPath + candidates[0]
            self.currentEffectPath = self.effectPNGPath + candidates[0]


        # Check for an animation file (source file)
        sourceFile = cmds.textField(self.segmentSourceFileField, q = True, tx = True)
        print 'sourceFile:', sourceFile

        # If everything checks out
        if not os.path.isfile(sourceFile) and os.path.exists(pngPath):
            return

        self.fullPngPath = pngPath + '/PNG/FRAMES/' + animFile.replace('.png', '') + '/'
        print 'self.fullPngPath:', self.fullPngPath

        # Get the sprites
        spriteList = self.getSprites(path = self.fullPngPath)

        # Create a new scene
        cmds.file(new = True, force = True)

        # Ensure correct units
        cmds.currentUnit(linear = self.units, updateAnimation = False)

        # Open the file
        cmds.file(sourceFile, open = True, force = True)

        # Create the texture
        self.buildShader(spriteList)

        # Create the image plane
        self.buildPlane(sourceFiles = spriteList)

        # shift the keyframes to the show keyframe value
        self.shiftKeyframes()

        # Create the metaplace camera like a BOSS
        self.buildCamera()

    def buildCamera(self):
        """ Builds the metaplace camera """
        cpCamera.getCamera()
        cmds.lookThru('MetaplaceCamera')

        # Unlock some attributes so animator can zoom and pan 
        # (these should really be options in the getCamera method - I don't like hard coding these)
        cmds.setAttr('MetaplaceCameraShape.cameraScale', l = False)
        cmds.setAttr('MetaplaceCamera.translateX', l = False)
        cmds.setAttr('MetaplaceCamera.translateY', l = False)
        cmds.setAttr('MetaplaceCamera.translateZ', l = False)

    def buildPlane(self, sourceFiles):
        """ Builds the sprite plane """
        from PIL import Image

        # Ensure correct units
        cmds.currentUnit(linear = self.units, updateAnimation = False)

        # Delete if it already exists
        if cmds.objExists('effectsPlane'):
            cmds.delete('effectsPlane')

        # Get the image dimensions
        img = Image.open(self.fullPngPath + sourceFiles[0])
        imageWidth, imageHeight = img.size
        imagePlane = cmds.polyPlane(name = 'effectsPlane', width = 0.0078125, height = 0.0078125)
        cmds.setAttr('effectsPlane.scaleX', imageWidth)
        cmds.setAttr('effectsPlane.scaleZ', imageHeight)
        cmds.setAttr((imagePlane[0] + '.rx'), 60)
        cmds.setAttr((imagePlane[0] + '.ty'), imageHeight / 200)

        # Store the texture node in an attribute
        cmds.addAttr('effectsPlane', ln = 'textureNode', dt = 'string')
        cmds.setAttr('effectsPlane.textureNode', self.texture, type = 'string')

        # Set the pivot point to the center bottom of the plane
        newPiv = cmds.xform('effectsPlane.vtx[5]', q = True, t = True, ws = True)
        cmds.xform('effectsPlane', pivots = newPiv, ws = True)
        cmds.makeIdentity('effectsPlane', apply = True, t = 1, r = 1, s = 1, n = 0)

        # Get the fig tree
        segJson = self.getSegmentTree()

        self.getCurrentSegment()

        # Set the Start Frame slider to the saved value
        newStart = segJson[self.currentSegment].sprite.showFrame
        if newStart:
            pass
            # INSERT SLIDER STUFF HERE
            # cmds.intSliderGrp(self.offsetSlider, e = True, v = int(newStart))
            # self.shiftKeyframes(val = int(newStart))

        # Position plane
        self.planePosition(segJson[self.currentSegment].mayaPlanePosition)

        cmds.select(imagePlane)
        cmds.hyperShade(assign=self.shader)
        cmds.select(imagePlane, d=True)

    def buildShader(self, files):
        """ Creates the shader for the sprite animation """

        files.sort()
        firstFile = files[0]
        lastFile = files[-1]
        firstFrameBuffer = firstFile.split(".")[0]
        lastFrameBuffer = lastFile.split(".")[0]

        # Create a lambert shader
        shaderName = firstFrameBuffer.replace(self.firstFrame, '') + '_shader'
        textureName = firstFrameBuffer.replace(self.firstFrame, '') + '_texture'
        if cmds.objExists(shaderName):
            cmds.delete(shaderName)
            cmds.delete(textureName)
        self.shader = cmds.shadingNode('lambert', asShader = True, name = shaderName)
        self.texture = cmds.shadingNode('file', asTexture = True, name = textureName)

        # Set up attribute to store length of the animation
        fDiff = int(self.lastFrame) - int(self.firstFrame)
        cmds.addAttr(self.texture, ln = 'frameDiff', at = 'byte')
        cmds.setAttr(self.texture + '.frameDiff', fDiff)
        cmds.setAttr(self.texture + '.fileTextureName', self.fullPngPath + firstFile, type = 'string')
        # Connect to lambert shader
        cmds.connectAttr(self.texture + '.outColor', self.shader + '.color')
        cmds.connectAttr(self.texture + '.outTransparency', self.shader + '.transparency')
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

    def getSprites(self, path):
        """ Some logic for getting the sprites in the folder """

        items = os.listdir(path)
        pngSeq = []
        for item in items:
            if '.png' in item:
                pngSeq.append(item)

        #grab the first and last file in the folder to determine the frame numbers, use .split
        highest, lowest = 0, 100000
        for f in pngSeq:
            name = f.split('.')[-2]
            # Frame numbers are the last four digits of the filename
            num = int(name[-4:])
            if num < lowest:
                lowest = num
            elif num > highest:
                highest = num

        self.firstFrame = str(lowest)
        self.lastFrame = str(highest)

        return pngSeq

    def shiftKeyframes(self):
        """ Shifts the keyframes of the animated texture as the show frame is changed """
        if cmds.objExists('effectsPlane'):
            val = str(cmds.textField(self.spriteStartFrame, q = True, tx = True))
            tex = cmds.getAttr('effectsPlane.textureNode')
            fExt = tex + '.frameExtension'
            key1, key2 = cmds.keyframe(fExt, q = True)
            startDiff = int(val) - int(key1)
            cmds.keyframe(fExt, e = True, relative = True, timeChange = startDiff)

    def planePosition(self, pos = None):
        """ Method for getting and setting the plane position """

        if cmds.objExists('effectsPlane'):
            if pos:
                cmds.xform('effectsPlane', t = pos, ws = True)
            else:
                return cmds.xform('effectsPlane', q = True, t = True, ws = True)

    def getScreenPosition(self, junk = None):
        """ Find the relative screen space from the penguin's origin to the plane """
        
        sp = camLib.getScreenSpaceFromPoint('effectsPlane', cam = 'MetaplaceCamera')
        # Get the position if the object exists
        if cmds.objExists('anim:ctrl_base2'):
            pos = camLib.relativePos('effectsPlane.vtx[5]', 'anim:ctrl_base2')
        elif cmds.objectExists('ctrl_base2'):
            pos = camLib.relativePos('effectsPlane.vtx[5]', 'ctrl_base2')
        else:
            findObj = cmds.ls('*ctrl_base2*', type = 'joint')
            if len(findObj) == 1:
                pos = camLib.relativePos('effectsPlane.vtx[5]', findObj)
        xVal = decimal.Decimal(str(pos[0]))
        xVal = decimal.Decimal.quantize(xVal, decimal.Decimal('0.0001'))
        yVal = decimal.Decimal(str(pos[1]))
        yVal = decimal.Decimal.quantize(yVal, decimal.Decimal('0.0001'))
        cmds.textField(self.spritePositionX, e = True, tx = str(xVal))
        cmds.textField(self.spritePositionY, e = True, tx = str(yVal))







