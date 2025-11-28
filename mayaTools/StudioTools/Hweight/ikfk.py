try:
    import maya.cmds as cmds
except ImportError:
    print 'WARNING: maya.cmds module not found - some functionality may be broken.'

import gmath
import polevec
import ob

reload(gmath)
reload(polevec)
reload(ob)


def ikToFk_limb (ikCtrl, pvCtrl, fkjBase, fkjMid, fkjTip, ikjTip):
    """
    Moves IK arm and pole vector controls to align IK arm joints to
    FK arm joints.
    """
    ob.setWSPos(ikCtrl, fkjTip)
    pvPos = polevec.getLimbPoleVectorCtrlPosition(fkjBase, fkjMid, fkjTip)
    cmds.xform(pvCtrl, worldSpace=True, translation=pvPos)
    ob.matchControlledNodeTransforms(ikCtrl, ikjTip, fkjTip)

def fkToIk_limb (fkCtrls, fkjs, ikjs):
    """
    Moves FK arm controls to align FK arm joints to IK arm joints.
    Pass in lists of controls, FK joints, and IK joints. Lists can be
    of any length, as the FK controls are simply moved to position the
    FK joints where the IK joinst are, e.g. shoulder/elbow/wrist for
    an arm, or even hip/knee/ankle/ball/toe for a leg.
    """
    ob.setWSPos(fkCtrls[0], ikjs[0])
    for fkCtrl, fkj, ikj in zip(fkCtrls, fkjs, ikjs):
        ob.matchControlledNodeTransforms(fkCtrl, fkj, ikj)



