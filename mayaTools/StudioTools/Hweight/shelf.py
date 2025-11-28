import os
import stat
import shutil

try:
    import maya.cmds as cmds
except ImportError:
    print 'WARNING: maya.cmds module not found - some functionality may be broken.'

try:
    import maya.mel as mel
except ImportError:
    print 'WARNING: maya.mel module not found - some functionality may be broken.'

try:
    import AlienbrainMaya
    reload(AlienbrainMaya)
except ImportError:
    print 'WARNING: AlienbrainMaya module not found - some functionality may be broken.'

import res


def getTopLevelShelf ():
    '''
    Return the ShelfTabLayout that all of the Maya shelves are on.
    '''
    return mel.eval('string $m = $gShelfTopLevel')

def getCurrentShelf ():
    '''
    Return the string name of the currently selected Maya shelf.
    '''
    return cmds.shelfTabLayout(getTopLevelShelf(), query=True, selectTab=True)


def getLatestDeferred (shelfName):
    '''
    Run as an evalDeferred by getLatest to allow the button to detach
    from the script deleting it so it won't crash Maya.
    '''
    topLevelShelf = getTopLevelShelf()
    versionedShelf = '%sshelf_%s.mel' % (res.path_shelves_versioned, shelfName)

    try:
        AlienbrainMaya.getLatest(versionedShelf)
    except:
        raise Exception('could not get latest shelf from Alienbrain')

    if not cmds.shelfLayout(shelfName, query=True, exists=True):
        cmds.shelfLayout(shelfName, parent=topLevelShelf)

    if cmds.shelfLayout(shelfName, query=True, exists=True):
        btns = cmds.shelfLayout(shelfName, query=True, childArray=True)
        if btns:
            for btn in btns:
                cmds.deleteUI(btn)
        btns = cmds.shelfLayout(shelfName, query=True, childArray=True)
        if not btns:
            cmds.setParent(shelfName)
            mayaShelfBuildProc = 'shelf_%s' % shelfName
            mel.eval('source "%s"; %s;' % (versionedShelf, mayaShelfBuildProc))

            # HACK - Maya stores shelf names in optionVars named shelfName1..shelfNameN
            # If these don't exist, you get an error every time you switch shelf tabs.
            # Making a new shelf seems to replace the name strings with indices, so...
            shelves = cmds.shelfTabLayout(topLevelShelf, query=True, tabLabelIndex=True)
            for index, shelf in enumerate(shelves):
                cmds.optionVar(stringValue=('shelfName%d' % (index+1), str(shelf)))

            cmds.saveAllShelves(topLevelShelf)
    else:
        raise Exception('could not create missing shelf %s' % shelfName)

def getLatest (shelfName):
    '''
    Get the latest version of the named shelf from the versioner.
    '''
    cmds.evalDeferred('import shelf; shelf.getLatestDeferred("%s")' % (shelfName))


def getPublishMessage (title='Check-In'):
    result = cmds.promptDialog(
                               title=title,
                               message='Check-in message:',
                               button=('Publish','Cancel'),
                               defaultButton='Publish',
                               cancelButton='Cancel',
                               dismissString='Cancel')
    if result == 'Publish':
        msg = cmds.promptDialog(query=True, text=True)
        if not msg:
            raise Exception('PLEASE PROVIDE A CHECK-IN MESSAGE')
        print 'Checking in with message: "%s"' % msg
        return msg
    else:
        print 'Publish operation aborted.'
        return False


def publishShelf (userShelfPath, versionedShelfPath, msg=None, requireMessage=True):
    if requireMessage:
        msg = msg or getPublishMessage()
        if not msg:
            raise Exception('PLEASE PROVIDE A USEFUL CHECK-IN COMMENT! Check-in operation canceled.')
    AlienbrainMaya.checkOutFile(versionedShelfPath, msg)
    topLevelShelf = getTopLevelShelf()
    cmds.saveAllShelves(topLevelShelf)
    shutil.copy2(userShelfPath, versionedShelfPath)
    AlienbrainMaya.checkInFile(versionedShelfPath, msg)

def makePublishShelfButton (userFlags):
    '''
    Create a button for publishing a shelf incorporating the flags passed in via the userFlags dict.
    '''
    coreFlags = {
        'enableCommandRepeat':1,
        'enable':1,
        'width':35,
        'height':35,
        'manage':1,
        'visible':1,
        'preventOverride':0,
        'enableBackground':0,
        'align':'center',
        'labelOffset':0,
        'font':'plainLabelFont',
        'style':'iconOnly',
        'marginWidth':1,
        'marginHeight':1,
        'sourceType':'python',
        'commandRepeatable':1,
        }
    flags = dict(coreFlags.items() + userFlags.items())
    cmds.shelfButton(parent=getCurrentShelf(), **flags)
