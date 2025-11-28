try:
    import maya.cmds as cmds
except ImportError:
    print 'WARNING: maya.cmds module not found - some functionality may be broken.'

import gmath
import ob
import polevec
import ikfk

reload(gmath)
reload(ob)
reload(polevec)
reload(ikfk)


def resolveSide (side='l'):
    return 'l' if side.lower() == 'l' else 'r'

def ikToFk_arm (side='l'):
    """
    ImagiNation rig-specific IK to FK arm snapper.
    """
    side = 'l' if side.lower() == 'l' else 'r'
    sels = cmds.ls(selection=True)
    ns = sels[0].split(':')[0] + ":" if ':' in sels[0] else ''
    ikfk.ikToFk_limb(
            ns + 'ctrl_%s_ikArm' % side,
            ns + 'ctrl_%s_pvArm' % side,
            ns + 'fkj_%s_shoulder' % side,
            ns + 'fkj_%s_elbow' % side,
            ns + 'fkj_%s_wrist' % side,
            ns + 'ikj_%s_wrist' % side,
            )
    cmds.select(sels)

def fkToIk_arm (side='l'):
    """
    ImagiNation rig-specific FK to IK arm snapper.
    """
    side = 'l' if side.lower() == 'l' else 'r'
    sels = cmds.ls(selection=True)
    ns = sels[0].split(':')[0] + ":" if ':' in sels[0] else ''
    ctrls = (ns + 'ctrl_%s_fkShoulder' % side, ns + 'ctrl_%s_fkElbow' % side, ns + 'ctrl_%s_fkWrist' % side,)
    fkjs = (ns + 'fkj_%s_shoulder' % side, ns + 'fkj_%s_elbow' % side, ns + 'fkj_%s_wrist' % side,)
    ikjs = (ns + 'ikj_%s_shoulder' % side, ns + 'ikj_%s_elbow' % side, ns + 'ikj_%s_wrist' % side,)
    print ctrls
    print fkjs
    print ikjs
    ikfk.fkToIk_limb(ctrls, fkjs, ikjs)
    cmds.select(sels)


def propHandToIkHand (side='l'):
    side == 'l' if side.lower() == 'l' else 'r'
    posRot_ctrl_prop = ob.getWSPosRot('ctrl_prop')
    ob.setWSPosRot('ctrl_%s_propHand' % side, ob.getWSPosRot('ctrl_%s_ikArm' % side))
    ob.setWSPosRot('ctrl_prop', posRot_ctrl_prop)

