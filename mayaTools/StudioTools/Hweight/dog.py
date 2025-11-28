try:
    import maya.cmds as cmds
except ImportError:
    print 'WARNING: maya.cmds module not found - some functionality may be broken.'

import os

import mayactrl
from quadped import body, limb
import layers

reload(mayactrl)
reload(body)
reload(limb)
reload(layers)

try:
    dogs = '/home/gfixler/maya/projects/gary/2012/2012-03-29_dogRig/'
    filelist = os.listdir(dogs)
    filelist = filter(lambda x: not os.path.isdir(dogs+x), filelist)
    newest = max(filelist, key=lambda x: os.stat(dogs+x).st_mtime)
    cmds.file(dogs+newest, open=True, force=True, options="v=0;p=17", typ="mayaBinary")
except:
    cmds.file("Z:/ThemePark/maya/scenes/character/pets/dog/rig/dog_small.mb", force=True, options="v=0", typ="mayaBinary", o=True)

# global scale
gs = 1.0/11

position = mayactrl.RingCtrl('position', normal=(0,1,0), scale=2.5*gs)
limb.worldNode = body.worldNode = position.bottom # character's static node

spine = body.RigSpine(globalScale=gs)

leftLeg = limb.RigLeg(
        'def_l_hip',
        freeLockCtrl=spine.hipsCtrl.bottom,
        globalScale=gs,
        )
rightLeg = limb.RigLeg(
        'def_r_hip',
        freeLockCtrl=spine.hipsCtrl.bottom,
        globalScale=gs,
        )

leftArm = limb.RigArm(
        'def_l_shoulder',
        freeLockCtrl=spine.armBaseCtrl.bottom,
        globalScale=gs,
        )
rightArm = limb.RigArm(
        'def_r_shoulder',
        freeLockCtrl=spine.armBaseCtrl.bottom,
        globalScale=gs,
        )

leftClav = body.RigClavicle(
    'def_l_scapula',
    pivotPoint='def_armBase',
    ctrlParent=spine.armBaseCtrl.bottom,
    globalScale=gs,
    )
rightClav = body.RigClavicle(
    'def_r_scapula',
    pivotPoint='def_armBase',
    ctrlParent=spine.armBaseCtrl.bottom,
    globalScale=gs,
    )

leftHip = body.RigHip(
    'ikj_l_hip',
    ctrlParent=spine.hipsCtrl.bottom,
    globalScale=gs,
    )
rightHip = body.RigHip(
    'ikj_r_hip',
    ctrlParent=spine.hipsCtrl.bottom,
    globalScale=gs,
    )

leftShoulder = body.RigShoulder(
    'ikj_l_shoulder',
    ctrlParent=leftClav.clavicleCtrl.bottom,
    globalScale=gs,
    )
rightShoulder = body.RigShoulder(
    'ikj_r_shoulder',
    ctrlParent=rightClav.clavicleCtrl.bottom,
    globalScale=gs,
    )

tailNames = ['tail%s' % part for part in 'Base Mid Tip'.split()]
tailJnts = ['def_%s' % part for part in tailNames]
tail = body.RigTail('ctrl_hips', tailJnts, tailNames, globalScale=gs)

# TODO: clean up these hacked-together groupings with smarter objects
grp_ringCtrl = cmds.group(cmds.ls('zero_*_sup'), name='grp_ringCtrl', world=True)
grp_ctrl = cmds.group(grp_ringCtrl, name='grp_ctrl')
cmds.parent(cmds.ls('zero_ctrl_*', assemblies=True), grp_ctrl)
grp_ik = cmds.group(cmds.ls(type='ikHandle'), name='grp_ik')
grp_notouch = cmds.parent('grp_notouch', world=True)
grp_layout = cmds.parent('grp_layout', world=True)
cmds.parent(grp_ik, grp_notouch)
cmds.parent(cmds.ls(('zero_piv_*','piv_*'), assemblies=True), grp_notouch)
cmds.parent(cmds.ls(grp_ctrl, grp_notouch, grp_layout), 'grp_husky')

# delete any existing layers and rebuild nice ones, and tuck the above groups into them
layers.deleteExistingLayers()
layers.createDefaultDIMGCharLayers()

