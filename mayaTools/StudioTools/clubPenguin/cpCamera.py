##############################
# cpCamera
# matt.antoski@disney.com
# creates the club penguin camera for maya
##############################

import maya.cmds as cmds

def getCamera():
    "creates the Club Penguin Metaplace Camera"
    cmds.currentUnit(linear='meter')
    cam = ['MetaplaceCamera', 'MetaplaceCameraShape']
    
    if(not cmds.objExists(cam[0])):
        cam = cmds.camera(name='MetaplaceCamera')
        cam[0] = cmds.rename(cam[0], 'MetaplaceCamera')
        cam[1] = cmds.listRelatives(cam[0], s=True)[0]
        cmds.xform(cam[0], ws=True, t=(0,5,6), ro=(-30,0,0))
        cmds.setAttr(cam[1] + '.orthographic', 1)
        cmds.setAttr(cam[1] + '.orthographicWidth', 15)        
        #lock channels
        
        cmds.setAttr(cam[0]+'.tx', lock=True)
        cmds.setAttr(cam[0]+'.ty', lock=True)
        cmds.setAttr(cam[0]+'.tz', lock=True)
        cmds.setAttr(cam[0]+'.rx', lock=True)
        cmds.setAttr(cam[0]+'.ry', lock=True)
        cmds.setAttr(cam[0]+'.rz', lock=True)
        cmds.setAttr(cam[0]+'.sx', lock=True)
        cmds.setAttr(cam[0]+'.sy', lock=True)
        cmds.setAttr(cam[0]+'.sz', lock=True)
        
        #lock the camera attrs        
        camAttrs = cmds.listAttr(cam[1], unlocked=False)
        
        removeItems = ('publishedNodeInfo.publishedNode',
                        'publishedNodeInfo.isHierarchicalNode',
                        'publishedNodeInfo.publishedNodeType',
                        'instObjGroups.objectGroups.objectGrpCompList',
                        'instObjGroups.objectGroups.objectGroupId',
                        'instObjGroups.objectGroups.objectGrpColor',
                        'renderLayerInfo.renderLayerId',
                        'renderLayerInfo.renderLayerRenderable',
                        'renderLayerInfo.renderLayerColor')
        for item in removeItems:camAttrs.remove(item)            
        for ca in camAttrs:cmds.setAttr('MetaplaceCameraShape.'+ca, lock=True)
        