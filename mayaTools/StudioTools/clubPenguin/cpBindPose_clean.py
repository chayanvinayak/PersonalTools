##############
# test code
##############

import maya.cmds as cmds

penguinControls = ["ctrl_armBase","ctrl_backbone","ctrl_base","ctrl_base2","ctrl_beak","ctrl_belly","ctrl_c_brow",
                   "ctrl_ctb_a_eyelid","ctrl_head","ctrl_l_armpit","ctrl_l_cheek","ctrl_l_clavicle","ctrl_l_eyebrow_inner",
                   "ctrl_l_eyebrow_outer","ctrl_l_fkElbow","ctrl_l_fkShoulder","ctrl_l_fkWrist","ctrl_l_foot","ctrl_l_ikArm",
                   "ctrl_l_lowerLid","ctrl_l_pupil","ctrl_l_pv_arm","ctrl_lfb_b_eyelid","ctrl_lfb_c_eyelid","ctrl_lft_b_eyelid",
                   "ctrl_lft_c_eyelid","ctrl_positionShape","ctrl_prop_A","ctrl_prop_B","ctrl_prop_C","ctrl_prop_D",
                   "ctrl_prop_E","ctrl_prop_F","ctrl_prop_G","ctrl_prop_H","ctrl_prop_I","ctrl_prop_J","ctrl_propJoints",
                   "ctrl_pupils","ctrl_r_armpit","ctrl_r_cheek","ctrl_r_clavicle","ctrl_r_eyebrow_inner","ctrl_r_eyebrow_outer",
                   "ctrl_r_fkElbow","ctrl_r_fkShoulder","ctrl_r_fkWrist","ctrl_r_foot","ctrl_r_ikArm","ctrl_r_lowerLid",
                   "ctrl_r_pupil","ctrl_r_pv_arm","ctrl_rootShape","ctrl_rtb_b_eyelid","ctrl_rtb_c_eyelid","ctrl_rtt_b_eyelid",
                   "ctrl_rtt_c_eyelid","ctrl_staff","ctrl_staffRotate"]

puffleControls = []

zeroValueAttributes = ["translateX","translateY","translateZ","rotateX","rotateY","rotateZ","ikFk","footRock","HeelSwivel","HeelSwivel","ToeSwivel","HeelRoll",
                       "BallRoll","ToeRoll","ToeWave","footRock","handPlant","shoulderScale","elbowScale","lowerRightEyelidC",
                       "upperEyelid","lowerEyelid","upperLeftEyelidC","upperLeftEyelidB","upperCenterEyelidA","upperRightEyelidB",
                       "upperRightEyelidC","lowerLeftEyelidC","lowerLeftEyelidB","lowerCenterEyelidA","lowerRightEyelidB","adjust",
                       "handA","handB","handC","headA","headB","neckA","neckB","neckC","bodyA","bodyB"]
oneValueAttributes = ["scaleX","scaleY","scaleZ","orient"]

def setPenguinBind(namespace='anim:'):
    attrs = []
    for c in penguinControls:
        c = namespace+c
        attrs = cmds.listAttr(c)
        for a in attrs:
            for zva in zeroValueAttributes:
                if a == zva:          
                    if not cmds.getAttr(c+"."+a) == 0:
                        try:
                            cmds.setAttr(c+"."+a,0)
                        except:
                            print ''
            for ova in oneValueAttributes:
                if a == ova:
                    if not cmds.getAttr(c+"."+a) == 1:
                        try:
                            cmds.setAttr(c+"."+a,1)
                        except:
                            print "***Failed to set attributes on %s"%(c+"."+a)
setPenguinBind()