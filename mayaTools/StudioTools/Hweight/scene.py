# This file handles scene-level settings and query work in Maya

try:
    import maya.cmds as cmds
except ImportError:
    print 'WARNING: maya.cmds module not found - some functionality may be broken.'

try:
    import maya.mel as mel
except ImportError:
    print 'WARNING: maya.mel module not found - some functionality may be broken.'

import ui
import ob


def deleteUnusedNodes ():
    """Deletes all unused textures, materials, etc..."""
    mel.eval('MLdeleteUnused')


def selectTool (tool):
    """Pass in a string from this list: select, lasso, move, rotate, scale."""
    cmds.setToolTo(mel.eval('string $selectTool_temp = $g%s' % tool.capitalize()))

def setUnitsToFeet ():
    '''A common need as I write this, so let's make it a function call with a simple name'''
    cmds.currentUnit(linear='foot')
    cmds.grid(size=12, spacing=5, divisions=5)

def fixAllCameraClipping ():
    '''Sets clipping values on all cameras in the scene to respectable values, especially useful with certain unit settings, e.g. "feet."'''
    for cam in cmds.ls(type='camera'):
#        if cmds.camera(cam, query=True, startupCamera=True):
        cmds.viewFit(cam, all=True)
        cmds.setAttr('%s.farClipPlane' % cmds.listRelatives(cam, parent=True)[0], 1000)

def frameAll ():
    '''Hack to call mel's allViewFit to frame all objects in all views'''
    import maya.mel as mel
    mel.eval('allViewFit 1;') # 1 means fit all objects (0 means just selected ones)

def openMayaScene (fullpath):
    cmds.file(fullpath, open=True, force=True, type='mayaBinary', options='v=0')

def importMayaScene (fullpath):
    # does not use namespaces... yet
    return cmds.file(fullpath, i=True, type='mayaBinary', options='v=0', loadReferenceDepth='all')

def referenceMayaScene (fullpath, namespace):
    return cmds.file(fullpath, reference=True, type='mayaBinary', namespace=namespace, sharedNodes='renderLayersByName', options='v=0', loadReferenceDepth='all', preserveReferences=True)

def isOnLeft (node):
    """pass in a node or vector (length-3 list or tuple) and receive true for left (+X) of YZ plane, false if right (-X)"""
    # TODO: get this working with new axis stuff
    pos = ob.resolveXYZPosition(node)
    if pos:
        if pos[0] > 0:
            return True
    return False


def getMayaShelfLayout ():
    """Returns the tabLayout that contains all of the shelves at the top of the Maya UI."""
    return mel.eval('string $result = $gShelfTopLevel')

def getMayaCurrentShelf ():
    layout = getMayaShelfLayout()
    index = cmds.tabLayout(layout, query=True, selectTabIndex=True)
    return cmds.tabLayout(layout, query=True, childArray=True)[index - 1]


class Vislooper (object):
    '''Pass in a list of objects at instance-creation time, get back a generator whose .next() method cycles through their visibility'''
    def __init__ (self, items=None):
        if items:
            self.setItems(items)
        else:
            self.setItemsFromSelected()
    def __iter__ (self):
        return self
    def next (self):
        self.items = self.items[1:] + [self.items[0]]
        for item in self.items:
            cmds.setAttr('%s.v' % item, 0)
        cmds.setAttr('%s.v' % item, 1)
    def setItems (self, items):
        self.items = [item for item in items if 'visibility' in cmds.listAttr(item, keyable=True)]
    def setItemsFromSelected (self):
        self.setItems(cmds.ls(selection=True))
    def listItems (self):
        for item in self.items:
            print item


class Vislooper_ui_button (Vislooper):
    def __init__ (self, items=None, parent=None):
        super(Vislooper_ui_button, self).__init__(items)
        self.createUI(parent)

    def changeName (self):
        result = cmds.promptDialog(
            title='Rename VisLooper',
            message='Enter Name:',
            button=['OK', 'Cancel'],
            defaultButton='OK',
            cancelButton='Cancel',
            dismissString='Cancel')

        if result == 'OK':
            text = cmds.promptDialog(query=True, text=True)
            cmds.button(self.button, edit=True, label=text)

    def createUI (self, parent):
        self.button = cmds.button(parent=parent)
        cmds.popupMenu()
        cmds.menuItem('Change Name', command=lambda crap: self.changeName())
        cmds.menuItem('List Items', command=lambda crap: self.listItems())
        cmds.menuItem('Replace Items', command=lambda crap: self.setItemsFromSelected())
        cmds.menuItem('Delete', command=lambda crap: self.delete())
        cmds.button(self.button, edit=True, command=lambda crap: self.next())

    def delete (self):
        cmds.deleteUI(self.button)


class Vislooper_ui (object):

    def __init__ (self):
        self.createUI()

    def addVisSwapButton (self):
        Vislooper_ui_button(parent=self.layout)

    def createUI (self):
        cmds.window(title='VisLooper')
        ui.simpleColumnLayout()
        cmds.rowLayout(numberOfColumns=2)
        self.addButton = cmds.button(label='Add')
        cmds.setParent('..')
        self.layout = ui.simpleColumnLayout()

        cmds.button(self.addButton, edit=True, command=lambda crap: self.addVisSwapButton())
        cmds.showWindow()

