##########################
# Avatar UI
# matt.antoski@disney.com
##########################
import maya.cmds as cmds
import cpAvatarTool
import cpAvatarToolDataTreeHandler as dtHandler
import cpTextureCompositor 
#import DatabaseUpdater.inMaya.CP_inventory

def avatarDataTab(parentTab):
    #avatarDataTab = cmds.columnLayout('avatarData', parent=parentTab)
    cmds.frameLayout('avatarData', label='Tree', borderStyle='out', parent=parentTab)
    cmds.rowColumnLayout('avatarDataRC',nc=2,cw=[(1,400),(2,5)],parent='avatarData')
    #cmds.columnLayout('avatarData',parent=parentTab)
    layout = cmds.formLayout('main_RCL',parent='avatarDataRC')
    control = cmds.treeView( 'avatarDataTree_TV', parent=layout, abr=False)
    
    cmds.formLayout(h=225)   
    
    cmds.formLayout(layout,e=True, attachForm=(control,'top', 2))
    cmds.formLayout(layout,e=True, attachForm=(control,'left', 2))
    cmds.formLayout(layout,e=True, attachForm=(control,'bottom', 2))
    cmds.formLayout(layout,e=True, attachForm=(control,'right', 2))    
    cmds.treeView( control, e=True, addItem = ("items", ""))
    cmds.setParent('..')
    
    cmds.columnLayout()    
    cmds.rowColumnLayout('dataRCL',nc=2,cw=[(1,300),(2,99)],parent="avatarData")
    cmds.frameLayout('dataFL', label='Data', borderStyle='out', parent='dataRCL')
    cmds.rowColumnLayout(nc=3,cw=[(1,200),(2,50),(3,50)],parent="dataFL")
    cmds.text(l='Node Name:', align='left')
    cmds.text(l="")
    cmds.text(l="")
    cmds.textField('nodeNameTF', enable=False)
    cmds.text(l="")  
    cmds.text(l="")  
    cmds.text(l='Node Value:', align='left')
    cmds.text(l="")  
    cmds.text(l="")     
    cmds.textField('nodeValueTF', cc='cpAvatarToolUI.dtHandler.avatarDataTreeUpdateBTNHandler()')
    cmds.button('nodeValueBTN',l="Update",c='cpAvatarToolUI.dtHandler.avatarDataTreeUpdateBTNHandler()')  
    cmds.setParent('avatarDataRC')
    
    cmds.frameLayout( label='Actions', borderStyle='out', parent='dataRCL')
    cmds.button(label='Add Entry')
    cmds.button(label='Remove Entry')
    cmds.button(label='Save', bgc=(0.404, 0.553, 0.698),c='cpAvatarToolUI.dtHandler.avatarDataTreeSaveBTNHandler()')
    cmds.setParent('avatarData')    
    
def avatarToolTab(parentTab):
    avatarTab = cmds.columnLayout('avatarTool', parent=parentTab)    
    cmds.text(label='')   
    cmds.columnLayout(avatarTab)    
    cmds.columnLayout()
    cmds.separator( height=2, style='out', w=400 )
    cmds.setParent('..')
    
    #--ICON MENU    
    cmds.rowColumnLayout('icon_RCL', nc=8, cw=[(1,50),(2,50),(3,50),(4,50),(5,50),(6,50),(7,50),(8,50)] )
    cmds.iconTextButton( style='iconAndTextVertical', image1='cMuscle_misc_about.png', label='Exp MMF', ann='Export MMF to Alienbrain', c='cpAvatarToolUI.cpAvatarTool.batchExportMMF()')
    cmds.iconTextButton( style='iconAndTextVertical', image1='cMuscle_disp_connect.png', label='Imp WGT', ann='Import weighting file', c='cpAvatarToolUI.cpAvatarTool.importWGT()' )
    cmds.iconTextButton( style='iconAndTextVertical', image1='cMuscle_disp_disconnect.png', label='Exp WGT', ann='Export weighting fie', c='cpAvatarToolUI.cpAvatarTool.exportWGT()')
    cmds.iconTextButton( style='iconAndTextVertical', image1='kinRemove.png', label='Clean', ann='Removes all objects from scene', c='cpAvatarToolUI.cpAvatarTool.cleanScene()' )
    cmds.iconTextButton( style='iconAndTextVertical', image1='toonDarkProfile.png', label='Toon', ann='Convert to Toon Shader', c='cpAvatarToolUI.cpAvatarTool.toToonShader()' )
    cmds.iconTextButton( style='iconAndTextVertical', image1='render_misss_fast_shader.png', label='Lambert', ann='Convert to Phong Shader', c='cpAvatarToolUI.cpAvatarTool.toLambertShader()'  )
    cmds.iconTextButton( style='iconAndTextVertical', image1='render_mia_lens_bokeh.png', label='CP Cam', ann='Import Club Penguin Metaplace Camera', c="cpAvatarToolUI.cpAvatarTool.importCPCamera()" )
    cmds.iconTextButton( style='iconAndTextVertical', image1='cMuscle_misc_web.png', label='Publish', enable=False )
    cmds.setParent('..')
    
    cmds.columnLayout('separator_CL')
    cmds.separator( height=2, style='in', w=400)
    cmds.setParent('..') 
    
    #--SEARCH BAR
    cmds.rowColumnLayout('searchBar_RCL',nc=3,cw=[(1,225),(2,55),(3,20)])
    cmds.textField('TF_search', w=200, cc="cpAvatarToolUI.cpAvatarTool.searchItemsScrollList('itemName_TSL')")
    cmds.button(label='Search', command="cpAvatarToolUI.cpAvatarTool.searchItemsScrollList('itemName_TSL')")
    cmds.iconTextButton( style='iconOnly', image1='viewList_disabled.png', ann="Refresh Items List", c='cpAvatarToolUI.cpAvatarTool.populateItemsTextScrollList("itemName_TSL"); cmds.textField("TF_search",edit=True,tx="")')
    cmds.setParent('..')
    
    cmds.rowColumnLayout('main_RCL',nc=2,cw=[(1,300),(2,100)])

    #--ITEM NAMES
    cmds.frameLayout( label='ITEMS', borderStyle='out' )
    cmds.columnLayout()
    cmds.textScrollList('itemName_TSL', w=300, allowMultiSelection=False, sc="cpAvatarToolUI.cpAvatarTool.itemOnPressHandler('itemName_TSL','avatarDataTree_TV')")
    cmds.setParent('..')
    cmds.setParent('..')
    
    #--Filters    
    cmds.frameLayout( label='Sort By:', borderStyle='out' )
    cmds.checkBox('itemNumber_CB',l="Item number", enable=False)
    cmds.checkBox('byName_CB',l="By Name",onc="cpAvatarToolUI.cpAvatarTool.sortItemsInTextScrollList('itemName_TSL')")
    cmds.scrollLayout()
    cmds.checkBox(l="Penguin", enable=False)
    cmds.checkBox(l="Puffle", enable=False)
    cmds.text(l='')
    cmds.checkBox('head_CB', l="Head", onc="cpAvatarToolUI.cpAvatarTool.filterItemsInTextScrollList('itemName_TSL')", ofc="cpAvatarToolUI.cpAvatarTool.filterItemsInTextScrollList('itemName_TSL')", enable=True)
    cmds.checkBox('nose_CB', l="Nose", onc="cpAvatarToolUI.cpAvatarTool.filterItemsInTextScrollList('itemName_TSL')", ofc="cpAvatarToolUI.cpAvatarTool.filterItemsInTextScrollList('itemName_TSL')", enable=True)
    cmds.checkBox('hatsHair_CB', l="Hats Hair", onc="cpAvatarToolUI.cpAvatarTool.filterItemsInTextScrollList('itemName_TSL')", ofc="cpAvatarToolUI.cpAvatarTool.filterItemsInTextScrollList('itemName_TSL')", enable=True)
    cmds.checkBox('hands_CB', l="Hands", onc="cpAvatarToolUI.cpAvatarTool.filterItemsInTextScrollList('itemName_TSL')", ofc="cpAvatarToolUI.cpAvatarTool.filterItemsInTextScrollList('itemName_TSL')", enable=True)
    cmds.checkBox('arms_CB', l="Arms", onc="cpAvatarToolUI.cpAvatarTool.filterItemsInTextScrollList('itemName_TSL')", ofc="cpAvatarToolUI.cpAvatarTool.filterItemsInTextScrollList('itemName_TSL')", enable=True)
    cmds.checkBox('torso_CB', l="Torso", onc="cpAvatarToolUI.cpAvatarTool.filterItemsInTextScrollList('itemName_TSL')", ofc="cpAvatarToolUI.cpAvatarTool.filterItemsInTextScrollList('itemName_TSL')", enable=True)
    cmds.checkBox('hips_CB', l="Hips", onc="cpAvatarToolUI.cpAvatarTool.filterItemsInTextScrollList('itemName_TSL')", ofc="cpAvatarToolUI.cpAvatarTool.filterItemsInTextScrollList('itemName_TSL')", enable=True)
    cmds.checkBox('feet_CB', l="Feet", onc="cpAvatarToolUI.cpAvatarTool.filterItemsInTextScrollList('itemName_TSL')", ofc="cpAvatarToolUI.cpAvatarTool.filterItemsInTextScrollList('itemName_TSL')", enable=True)
    cmds.checkBox('back_CB', l="Back", onc="cpAvatarToolUI.cpAvatarTool.filterItemsInTextScrollList('itemName_TSL')", ofc="cpAvatarToolUI.cpAvatarTool.filterItemsInTextScrollList('itemName_TSL')", enable=True)
    cmds.checkBox('neck_CB', l="Neck", onc="cpAvatarToolUI.cpAvatarTool.filterItemsInTextScrollList('itemName_TSL')", ofc="cpAvatarToolUI.cpAvatarTool.filterItemsInTextScrollList('itemName_TSL')", enable=True)
    cmds.checkBox('props_CB', l="Props", onc="cpAvatarToolUI.cpAvatarTool.filterItemsInTextScrollList('itemName_TSL')", ofc="cpAvatarToolUI.cpAvatarTool.filterItemsInTextScrollList('itemName_TSL')", enable=True)
    cmds.checkBox('tail_CB', l="Tail", onc="cpAvatarToolUI.cpAvatarTool.filterItemsInTextScrollList('itemName_TSL')", ofc="cpAvatarToolUI.cpAvatarTool.filterItemsInTextScrollList('itemName_TSL')", enable=True)
    cmds.text(label='')
        
    cmds.setParent('..')
    cmds.setParent('..')
    cmds.setParent('..')
    
    #--ITEM IN ITEM OUT
    cmds.rowColumnLayout(nc=4,cw=[(1,75),(2,75),(3,75),(4,75)])
    cmds.text(l='')
    cmds.iconTextButton( style='iconAndTextVertical', image1='shotSwapLeft.png', label='ITEM OUT', c="cpAvatarToolUI.cpAvatarTool.itemOUT('itemName_TSL')" )
    cmds.iconTextButton( style='iconAndTextVertical', image1='shotSwapRight.png', label='ITEM IN', c="cpAvatarToolUI.cpAvatarTool.itemIN('itemName_TSL')" )
    cmds.text(l='')
    cmds.setParent('..')
    #--ITEM PIECES
    '''
    cmds.frameLayout( label='ITEM PIECES', borderStyle='out' )
    cmds.columnLayout()
    cmds.textScrollList('itemPieces_TSL',w=300,h=100)
    cmds.setParent('..')
    '''
    cmds.setParent('main_RCL')
    cmds.setParent(avatarTab)  

def AvatarToolUI():   
    
    if(cmds.window('avatarTool_Window', q=True, ex=True)):
        cmds.deleteUI('avatarTool_Window', window=True)
    win = cmds.window('avatarTool_Window', title='Avatar Tool', toolbox=True, mb=True)
      
    #--FILE MENU
    #---file
    cmds.menu('avatarTool_fileMenu', label='File', tearOff=False, parent='avatarTool_Window')  
    cmds.menuItem( label='Restore Defaults', parent='avatarTool_fileMenu', command='cpAvatarToolUI.AvatarTool()' )
    cmds.menuItem( divider=True)
    cmds.menuItem( label='Import WGT', parent='avatarTool_fileMenu', enable=True, command='cpAvatarToolUI.cpAvatarTool.importWGT()' )
    cmds.menuItem( label='Export WGT', parent='avatarTool_fileMenu', command='cpAvatarToolUI.cpAvatarTool.exportWGT()' )
    cmds.menuItem( divider=True)
    cmds.menuItem( label='Export MMF', parent='avatarTool_fileMenu', command='cpAvatarToolUI.cpAvatarTool.batchExportMMF()' )
    cmds.menuItem( label='Export MMA', parent='avatarTool_fileMenu', enable=False, command='' )
    #---options   
    cmds.menu('avatarTool_optionsMenu', label='Options', tearOff=False, parent='avatarTool_Window')
    cmds.menuItem( label='Clear Scene', parent='avatarTool_optionsMenu', command='cpAvatarToolUI.cpAvatarTool.cleanScene()' )
    cmds.menuItem( label='Clear Item', parent='avatarTool_optionsMenu', command="cpAvatarToolUI.cpAvatarTool.itemOUT('itemPieces_TSL')" )
    cmds.menuItem( divider=True)
    cmds.menuItem( label='Convert to Toon Shader', parent='avatarTool_optionsMenu', command='cpAvatarToolUI.cpAvatarTool.toToonShader()' )
    cmds.menuItem( label='Convert to Phong Shader', parent='avatarTool_optionsMenu', command='cpAvatarToolUI.cpAvatarTool.toPhongShader()' )      
    #---tools
    cmds.menu('avatarTool_toolsMenu', label='Tools', tearOff=False, parent='avatarTool_Window')
    cmds.menuItem( label='Texture Compositor', parent='avatarTool_toolsMenu', command='cpAvatarToolUI.cpTextureCompositor.textureViewerUI()' )
    #---help menu
    cmds.menu('avatarTool_helpMenu', label='Help', tearOff=False, parent='avatarTool_Window', enable=False)  
    cmds.menuItem( label='HelpMe', parent='avatarTool_helpMenu', command='' )
    cmds.menuItem( label='About', parent='avatarTool_helpMenu', command='' )
    
    form = cmds.formLayout()
    tabs = cmds.tabLayout(innerMarginWidth=5, innerMarginHeight=5)
    cmds.formLayout( form, edit=True, attachForm=((tabs, 'top', 0), (tabs, 'left', 0), (tabs, 'bottom', 0), (tabs, 'right', 0)) )
    
    #--TABS
    avatarToolTab(tabs)
    #avatarDataTab(tabs)
   
    cmds.window(win, e=True, width=400, height=425)
    cmds.showWindow(win)

def AvatarTool():    
    AvatarToolUI()
    cpAvatarTool.populateItemsTextScrollList('itemName_TSL')
    
    
#AvatarTool()