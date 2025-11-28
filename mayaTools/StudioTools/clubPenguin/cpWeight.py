############################
# Club Penguin Weight Class
# matt.antoski@disney.com
# calls need to attach weights to avatar
############################
import AlienbrainMaya
import maya.cmds as cmds
import cpBindPose
import fileinput
import os
import avatarSkin

class cpWeight():
    ""
    
def cleanWGT(wgtFile):    
    "will remove any instance of 'anim:' in the weighting file. If "
    text = 'anim:'
    data = open(wgtFile).read()
    position = data.find(text)
    if position != -1:
        #print("Found at position", position)        
        AlienbrainMaya.checkOutFile(wgtFile)

        for line in fileinput.FileInput(wgtFile,inplace=1):
            line = line.replace("anim:","")
            print line,
        AlienbrainMaya.checkInFile(wgtFile)
    else:
        print '**Success: WGT file is clean!'

def bindWGT(wgtFile,item):
    "" 
    if os.path.exists(wgtFile):                   
        cleanWGT(wgtFile) 
        if cmds.objExists('Penguin_Avatar'):       
            avatarSkin.skinMeshFromWeightFile(item,wgtFile)        
        
        elif cmds.objExists('anim:Penguin_Avatar'):
            currentFrame = cmds.currentTime(query=True)
            cmds.currentTime(-5, edit=True)
            cpBindPose.setPenguinBind()        
            avatarSkin.skinMeshFromWeightFileNameSpace(item,wgtFile,'anim')
            cmds.currentTime(currentFrame, edit=True)
        else:
            print ""
            #errorPrompt('Please import the penguin rig')
            #cmds.error('Please import the penguin rig')
    else:
        cmds.error('%s does not exist! Please get lastest on file from AlienBrain \r. If file doesnt exist on AlienBrain a new wgt file is required.'%wgtFile)


def importWGT():
    ""
    return

def exportWGT(wgtPath, mesh):
    
    if os.path.exists(wgtPath):
        confirmCheckOut = cmds.confirmDialog( title='ConfirmA', message=(wgtPath+' already exists, would you like to overwrite?'), button=['OK','Cancel'])
        if confirmCheckOut == 'OK':
            AlienbrainMaya.checkOutFile(wgtPath)
            currentFrame = cmds.currentTime(query=True)
            cmds.currentTime(-5, edit=True) 
            cpBindPose.setPenguinBind()           
            try:                
                meshSkin = avatarSkin.AvatarSkin(mesh)
                meshSkin.writeWeightsToFile(wgtPath)                             
                print 'exported %s'%wgtPath
            except:
                cmds.confirmDialog( title='ConfirmError', message=('Cannot checkOut weighting file, please manually checkout before proceeding'), button=['OK','Cancel'])
                print('!!!ERROR writing %s. You may need to check out the file form alien brain.? '%wgtPath)
                cmds.error('Check the script editor for details')       
            cmds.currentTime(currentFrame, edit=True)
            confirmCheckIn = cmds.confirmDialog( title='ConfirmB', message=('Exported to:' + wgtPath + '\r Would you like to check the file in?'), button=['OK','Cancel'])
            if confirmCheckIn == 'OK':
                AlienbrainMaya.checkInFile(wgtPath)
            else:
                print '%s remains local.'%wgtPath
        if confirmCheckOut == 'Cancel':
            cmds.warning('Operation Cancelled!')
    else:
        AlienbrainMaya.checkOutFile(wgtPath)
        currentFrame = cmds.currentTime(query=True)
        cmds.currentTime(-5, edit=True) 
        cpBindPose.setPenguinBind()
        try:
            meshSkin = avatarSkin.AvatarSkin(mesh)
            meshSkin.writeWeightsToFile(wgtPath)                             
            print 'exported %s'%wgtPath 
        except:
            cmds.confirmDialog( title='ConfirmError', message=('Cannot checkOut weighting file, please manually checkout the wgt file before proceeding'), button=['OK','Cancel'])
            print('!!!ERROR writing %s. You may need to check out the file form alien brain.? '%wgtPath)
            cmds.error('Check the script editor for details')  
        cmds.currentTime(currentFrame, edit=True)
        cmds.confirmDialog( title='ConfirmB', message=('Exported to:' + wgtPath + '\r Would you like to import file to Alienbrain?'), button=['OK','Cancel'])
        if confirmCheckIn == 'OK':
            AlienbrainMaya.importNew(wgtPath)
        else:
            print '%s remains local.'%wgtPath
