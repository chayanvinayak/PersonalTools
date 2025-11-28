try:
    import maya.cmds as cmds
except ImportError:
    print 'WARNING: maya.cmds module not found - some functionality may be broken.'

import ob
import polevec

reload(polevec)
reload(ob)


def singleJointIkWithPoleVector (
        endJoint,
        basename,
        pvPos=None,
        startPoint=None,
        baseSuffix='Base',
        tipSuffix='Tip',
        ):
    '''
    Creates an IK to a specified joint from its found immediate parent joint.
    If startPoint specified, creates joints instead of adding IK to existing.
    If endJoint isn't a joint, it and startPoint will be resolved to vectors.
    It's an error if endJoint isn't a joint, and startPoint is not specified.
    It's an error if endJoint is a joint, but does not have a parent joint.
    If pvPos specified, pv piv is built there, else IK handle queried for it.
    The basename argument is used to name the IK, end effector, and pv group.
    Returns tuple of: IK handle, piv, resolved startJoint, resolved endJoint.
    '''
    # TODO: wrap - objectType seems to fail ambiguously on non-existing transforms
    createJoints = False
    if cmds.objectType(endJoint) != 'joint':
        createJoints = True
        if not startPoint:
            raise RuntimeError, "startPoint must be specified if endJoint is not a joint"
    if startPoint:
        createJoints = True
    else:
        try:
            startJoint = cmds.listRelatives(endJoint, parent=True)[0]
        except:
            raise RuntimeError, "endJoint must have a parent joint (or it's not an end joint)"
    if createJoints:
        endJoint = ob.resolveXYZPosition(endJoint)
        startPoint = ob.resolveXYZPosition(startPoint)
        startJoint = cmds.joint(name='jnt_%s%s' % (basename, baseSuffix), position=startPoint)
        endJoint = cmds.joint(name='jnt_%s%s' % (basename, tipSuffix), position=endJoint)
    # TODO: work in forced joint creation (createJoints arg), even if given a valid endJoint
    ik, eff = cmds.ikHandle(
            name='ik_%s' % basename,
            startJoint=startJoint,
            endEffector=endJoint,
            solver='ikRPsolver',
            twistType='linear',
            rootTwistMode=False,
            )
    eff = cmds.rename(eff, 'ikeff_%s' % basename)
    if pvPos:
        pos = ob.resolveXYZPosition(pvPos)
    else:
        pos = polevec.getWorldSpaceIKRPPVPosition(ik)
    # TODO: work in pv position offset scaling
    piv = ob.createPositionGroup(pos, name='piv_%s_pv' % basename) # TODO: this is clunky/hardcoded naming
    cmds.poleVectorConstraint(piv, ik, name='pvc_%s' % basename) # TODO: this is clunky/hardcoded naming
    # TODO: work in constraining of force-created joints to existing joints (after pv constraint!)
    return (ik, piv, startJoint, endJoint) # TODO: consider returning a dict

