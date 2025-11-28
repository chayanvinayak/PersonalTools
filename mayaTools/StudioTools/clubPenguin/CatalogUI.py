import sys
new_path = ['Z:/Art_Tools/python/Libs/2.6/PyQt64bit/Lib/site-packages',
            'Z:/Art_Tools/maya/python/libraries',
            'Z:/Art_Tools/python/clubPenguin',
            'Z:/Art_Tools/python/clubPenguin/catalog'
            ]
for path in new_path:
    if not (path in sys.path):
        sys.path.append(path)

import os        
import sip
from PyQt4 import QtGui, uic, QtCore
import maya.OpenMayaUI as om
import maya.cmds as cmds
# import cmds

import Config
reload(Config)
import AvatarSchema
reload(AvatarSchema)
import Clothing
reload(Clothing)
import ClothingUI
reload(ClothingUI)
import IconUI
reload(IconUI)
import AvatarUI
reload(AvatarUI)

config = Config.Config('Z:/Art_Tools/python/clubPenguin/Catalog/config.json')
schema = AvatarSchema.AvatarSchema(config.getCharacter(), config.getSchemaPath())

def get_maya_main_window():
    ptr = om.MQtUtil.mainWindow()
    return sip.wrapinstance(long(ptr), QtCore.QObject)
    
def showWardrobe():
    c = AvatarUI.AvatarUI(config, schema, 'penguin')
    c.show()
    return c
    
def showPortrait():
    catalog = Clothing.Clothing(config.getCatalogFolder())
    catalog.loadFiles()
    c = IconUI.IconUI(config, schema, 'penguin', catalog)
    c.show()
    return c
    
def showCatalog():
    # config = Config.Config('Z:/Art_Tools/python/clubPenguin/Catalog/config.json')
    # schema = AvatarSchema.AvatarSchema(config.getCharacter(), config.getSchemaPath())
    catalog = Clothing.Clothing(config.getCatalogFolder())
    c = ClothingUI.ClothingUI(config, schema, 'penguin', catalog)
    c.show()
    return c

def showAll():
    catalog = Clothing.Clothing(config.getCatalogPath())
    # catalog.loadFiles()
    tabs = QtGui.QTabWidget()
    tabs.setGeometry(30, 30, 521, 741)
    tabs.setObjectName('CatalogTabsUI')
    c = ClothingUI.ClothingUI(config, schema, 'penguin', catalog)
    tabs.addTab(c, 'Catalog')
    w = AvatarUI.AvatarUI(config, schema, 'penguin', catalog)
    tabs.addTab(w, 'Wardrobe')
    i = IconUI.IconUI(config, schema, catalog=catalog)
    tabs.addTab(i, 'Portrait')
    tabs.show()
    return tabs
    
def dock_ui(win):
    if cmds.dockControl( 'catalogDock', q = 1, ex = 1 ):
        cmds.deleteUI( 'catalogDock' )
    allowedAreas = ['right', 'left']
    try:
        floatingLayout = cmds.paneLayout( configuration = 'single', width = 300, height = 400 )
    except RuntimeError:
        print( "Skipping docking. Restart to dock." )
        win.show()
        return False
    cmds.dockControl('CatalogTabsUI', area = 'right', allowedArea = allowedAreas,
                    content = floatingLayout, label = 'My Tool' )
    cmds.control('CatalogTabsUI', e = True, p = floatingLayout )

    return True

def getLatestCatalog():
    import AlienbrainMaya as ab
    ab.getLatest('Z:/pim/build/avatar/jsonData')
    ab.getLatest('Z:/pim/Maya/jsonData/itemData')
    config = Config.Config('Z:/Art_Tools/python/clubPenguin/Catalog/config.json')
    schema = AvatarSchema.AvatarSchema(config.getCharacter(), config.getSchemaPath())
    ab.getLatest(config.getIconPath())
    folders = []
    for slot in schema.slotNames:
        slotInfo = schema.getSlotInfo(slot)
        folder = (schema.srcMeshFolder + schema.getSlotMeshFolder(slot)).replace('/en_US/deploy/mesh/all_platforms', '/mesh').replace('//', '/')
        if not folder in folders:
            folders.append(folder)
        folder = (schema.srcTextureFolder + schema.getSlotTextureFolder(slot)).replace('/en_US/deploy/texture/all_platforms', '/texture').replace('//', '/')
        if not folder in folders:
            folders.append(folder)
    for folder in folders:
        if folder.split('/')[-2] == 'mesh':
            ab.getLatest(folder + 'blank.ma')
        elif folder.split('/')[-2] == 'texture':
            continue
        else:
            ab.getLatest(folder)
        
        
        
