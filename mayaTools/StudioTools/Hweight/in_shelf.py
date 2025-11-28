import sys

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
import shelf

reload(shelf)


# avatar shelf
def getLatestShelf_avatar ():
    shelf.getLatest(res.name_IN_shelf_avatar)

def publishShelf_avatar (msg=None):
    shelf.publishShelf(res.file_IN_shelves_avatar_user, res.file_IN_shelves_avatar_versioned, msg)

def makePublishButton_avatar ():
    '''
    Generates a button on the current shelf for publishing the avatar shelf.
    '''
    flags = {
            'annotation':'Publish the current, local IN_Render shelf to Alienbrain',
            'label':'import in_shelf\nreload(in_shelf)\nin_shelf.publishShelf_avatar()\n',
            'imageOverlayLabel':'avatar',
            'overlayLabelColor':(0, 0, 0),
            'overlayLabelBackColor':(1, 1, 1, 0.4),
            'image':'Z:/Art_Tools/maya/icons/avashelf/publish_world.png',
            'image1':'Z:/Art_Tools/maya/icons/avashelf/publish_world.png',
            'command':'import in_shelf\nreload(in_shelf)\nin_shelf.publishShelf_avatar()\n',
            }
    shelf.makePublishShelfButton(flags)


# render shelf
def getLatestShelf_render ():
    shelf.getLatest(res.name_IN_shelf_render)

def publishShelf_render (msg=None):
    shelf.publishShelf(res.file_IN_shelves_render_user, res.file_IN_shelves_render_versioned, msg)

def makePublishButton_render ():
    '''
    Generates a button on the current shelf for publishing the render shelf.
    '''
    flags = {
            'annotation':'Publish the current, local IN_Render shelf to Alienbrain',
            'label':'import in_shelf\nreload(in_shelf)\nin_shelf.publishShelf_render()\n',
            'imageOverlayLabel':'render',
            'overlayLabelColor':(0, 0, 0),
            'overlayLabelBackColor':(1, 1, 1, 0.4),
            'image':'Z:/Art_Tools/maya/icons/avashelf/publish_world.png',
            'image1':'Z:/Art_Tools/maya/icons/avashelf/publish_world.png',
            'command':'import in_shelf\nreload(in_shelf)\nin_shelf.publishShelf_render()\n',
            }
    shelf.makePublishButton(flags)
