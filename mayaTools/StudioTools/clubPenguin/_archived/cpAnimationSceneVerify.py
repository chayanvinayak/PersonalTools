#############################
# cpAnimationSceneVerify
# Matt Antoski
# A tool to verify the animation scene
#############################

import maya.cmds as cmds
import AlienbrainMaya
import os

penguinRig_CONSTANT = 'Z:/pim/Maya/rig/penguin/Penguin_Rig_a.ma'
penguinRigBinary_CONSTANT = 'Z:/pim/Maya/rig/penguin/Penguin_Rig_a.mb'
grey_CONSTANT = (0.5,0.5,0.5)
green_CONSTANT = (0.25,1.0,0.25)
red_CONSTANT = (1.0,0.25,0.25)
 
def asv_SetLabelPass(textLabel, value=None):
    if(cmds.text(textLabel, q=True, ex=True)):
        if value is None:
            cmds.text(textLabel, edit=True, label='Pass/Fail', bgc=grey_CONSTANT)
        elif(value==True):
            cmds.text(textLabel, e=True, label='Pass', bgc=green_CONSTANT)
        elif(value==False):
            cmds.text(textLabel, e=True, label='Fail', bgc=red_CONSTANT)
        else:
            cmds.text(textLabel, e=True, label=value, bgc=(1.0,1.0,0.25))    

def asv_checkFPSHandler():
    try:
        cmds.currentUnit(time='ntsc')
        return True
    except:    
        print 'Auto adjust to 30 fps has failed. Please fix manually.'
        return False
    
def asv_checkFPS(empty=False, auto=False):
    print 'asv_checkFPS'
    currentFPS = cmds.currentUnit(query=True, time=True)
    if not currentFPS == 'ntsc':
        asv_SetLabelPass('asv_checkFPS', False)
        result = cmds.confirmDialog( title='Confirm', 
                                     message=('Scene is currently set to "%s".  Would you like the set the scene to NTSC (30 FPS)?'%currentFPS), 
                                     button=['Yes','No'], 
                                     defaultButton='Yes', 
                                     cancelButton='No', 
                                     dismissString='No' )
        if result == 'Yes':
            check = asv_checkFPSHandler()
            if check == True:
                asv_SetLabelPass('asv_checkFPS', True)
            else:
                asv_SetLabelPass('asv_checkFPS', False)
    else:
        asv_SetLabelPass('asv_checkFPS', True)

def asv_checkRigHandler():
    #get all references and remove them
    references = cmds.file(query=True, r=True)
        
    for ref in references:
        if not ref == penguinRigBinary_CONSTANT:
            cmds.file(ref, rr=True)    
            references.remove(ref)    
    
    if references[0] == penguinRigBinary_CONSTANT:
        try:
            AlienbrainMaya.getLatest(penguinRig_CONSTANT) 
            cmds.file(references[0], type='mayaAscii', options='v=0', loadReference='Z:/pim/Maya/rig/penguin/Penguin_Rig_a.mb')
            asv_SetLabelPass('asv_checkRig', True)
        except:
            print '### ERROR cannot replace mayaBinary reference with mayaAcsii reference. Please replace manually.'
    else:    
        try:
            AlienbrainMaya.getLatest(penguinRig_CONSTANT)
            cmds.file(penguinRig_CONSTANT, r=True)
            asv_SetLabelPass('asv_checkRig', True)
        except:
            print '### ERROR cannot find %s'%penguinRig_CONSTANT
            asv_SetLabelPass('asv_checkRig', False)
        
def asv_checkRig(empty=False, auto=False):

    references = cmds.file(query=True, r=True)
    refCheck = 0
    
    if not references:
        asv_SetLabelPass('asv_checkRig', False)
        refCheck = 1      
    
    if references:
        for ref in references:
            if ref == penguinRig_CONSTANT:
                asv_SetLabelPass('asv_checkRig', True)
                break
            if not ref == penguinRig_CONSTANT:
                refCheck = 1
                
            
    if refCheck == 1:
        result = cmds.confirmDialog( title='Confirm', 
                             message=('Animation file does not contain "%s" reference.  Would you like to try auto-loading it?\rWarning all previous references will be lost!'%penguinRig_CONSTANT), 
                             button=['Yes','No'], 
                             defaultButton='Yes', 
                             cancelButton='No', 
                             dismissString='No' )
        if result == 'No':
            asv_SetLabelPass('asv_checkRig', False)    
        if result == 'Yes':
            asv_checkRigHandler()

def asv_namespaceCheckHandler():
    try:
        cmds.file(penguinRig_CONSTANT,edit=True, namespace='anim')
        asv_SetLabelPass('asv_namespaceCheck', True)
    except:
        print '### Error: Namespacing cannot be changed automatically. Please do it manually'
        
def asv_namespaceCheck(empty=False, auto=False):    
    #check if the rig has been fixed
    result = cmds.text('asv_checkRig', query=True, label=True)
    if not result == 'Pass':
        print '### Error: Please run the rig reference check before proceeding'
        asv_SetLabelPass('asv_namespaceCheck', False)
    else:
        namespace = cmds.file(penguinRig_CONSTANT, query=True, namespace=True)
        if namespace == 'anim':
            asv_SetLabelPass('asv_namespaceCheck', True)
        else:
            asv_SetLabelPass('asv_namespaceCheck', False)
            result = cmds.confirmDialog( title='Confirm', 
                     message=('Namespacing on reference rig does not match "anim".\r Would you like to auto-fix?'), 
                     button=['Yes','No'], 
                     defaultButton='Yes', 
                     cancelButton='No', 
                     dismissString='No' )
            if result == 'Yes':
                asv_namespaceCheckHandler() 
            
    
def asv_displayLayerCheckHandler():
    print 'asv_displayLayerCheckHandler'
    layers = cmds.ls(type='displayLayer')
    for layer in layers:
        members = []
        members = cmds.editDisplayLayerMembers(layer,query=True)
        if not members:
            cmds.delete(layer)  
    
    newLayers = cmds.ls(type='displayLayer')        
    if len(newLayers) == 6:
        asv_SetLabelPass('asv_displayLayerCheck', True)
    else:
        print '### ERROR - Autofix tried and failed!'
        asv_SetLabelPass('asv_displayLayerCheck', False)  
    
def asv_displayLayerCheck(empty=False, auto=False):
    print 'asv_displayLayerCheck'
    layers = cmds.ls(type='displayLayer')
    if not len(layers) == 6:
        print '### ERROR - there are more or less than 4 display layers in the scene.'
        result = cmds.confirmDialog( title='Confirm', 
                             message=('Animation scene does not contain the correct amount of layers./r  Would you like to try auto-remove redundant layers!'), 
                             button=['Yes','No'], 
                             defaultButton='Yes', 
                             cancelButton='No', 
                             dismissString='No' )
        if result == 'No':
            asv_SetLabelPass('asv_displayLayerCheck', False)    
        if result == 'Yes':
            asv_displayLayerCheckHandler()         
    else:
        asv_SetLabelPass('asv_displayLayerCheck', True)  
    
def asv_resetAll(empty=False):
    asv_SetLabelPass('asv_checkFPS')
    asv_SetLabelPass('asv_checkRig')
    asv_SetLabelPass('asv_solidKeyCheck')
    asv_SetLabelPass('asv_namespaceCheck')
    asv_SetLabelPass('asv_displayLayerCheck')
    
def asv_CheckAll(empty=False):
    asv_checkFPS()
    cmds.refresh()
    asv_checkRig()
    cmds.refresh()
    asv_namespaceCheck()
    cmds.refresh()
    asv_displayLayerCheck()
    cmds.refresh()

def asv_ShowWindow():
    if(cmds.window('asv_window', q=True, ex=True)):
        cmds.deleteUI('asv_window', window=True)
    win = cmds.window('asv_window', title='Animation Scene Verify', toolbox=True)
    cmds.rowColumnLayout(parent=win, nc=2)
    
    cmds.button(label='Check FPS', c=asv_checkFPS)
    cmds.text('asv_checkFPS', width=50)
    asv_SetLabelPass('asv_checkFPS')

    cmds.button(label='Check Rig', c=asv_checkRig)
    cmds.text('asv_checkRig')
    asv_SetLabelPass('asv_checkRig')
    
    cmds.button(label='Namespace Check', c=asv_namespaceCheck)
    cmds.text('asv_namespaceCheck')
    asv_SetLabelPass('asv_namespaceCheck')
    
    cmds.button(label='Display Layer Check', c=asv_displayLayerCheck)
    cmds.text('asv_displayLayerCheck')
    asv_SetLabelPass('asv_displayLayerCheck')
   
    #cmds.columnLayout(parent=win, adj=True)  
    cmds.button(label='Check All', c=asv_CheckAll)
    cmds.button(label='Reset All', c=asv_resetAll)    
    
    cmds.window(win, e=True, width=50, height=50)
    cmds.showWindow(win)
    
#asv_ShowWindow()