try:
    import maya.cmds as cmds
except (ImportError):
    print 'WARNING: maya.cmds module not found - some functionality may be broken.'

import py
import axis # should use mayaaxis eventually
import naming
import ob
import mayactrl

reload(py)
#reload(axis) # TODO: should not be reloaded, or AXES singleton will be reset
reload(naming)
reload(ob)
reload(mayactrl)


worldNode = 'piv_position' # this thing never moves/moves the entire character # TODO: this is clearly a hack

# set up character-based, perceptual axes
axes = axis.AXES


class RigSpine (object):
    """
    Rigs a standard quadruped spine, given a few joints.
    """

    def __init__ (self,
            rootJoint = 'def_root',
            hipsJoint = 'def_hips',
            backboneJoint = 'def_backbone',
            armBaseJoint = 'def_armBase',
            neckBaseJoint = 'def_neckBase',
            neckJoint = 'def_neck',
            headJoint = 'def_head',
            globalScale = 1.0,
            ):

        # useful for things like ctrl scales
        self.globalScale = globalScale # TODO: this needs more thought around it

        # save on some typing with this giant variable name
        ringDefaultArgs = {'matchRotation':False, 'normal':axes.FW}

        # TODO: axisize everything in here

        # SET UP SPINE TWEAKERS

        # set up the hips joint ctrls
        self.hipsCtrl = mayactrl.RingCtrl('hips', hipsJoint, scale=0.7*self.globalScale, **ringDefaultArgs)
        # orient hipsCtrl away from hips joint
        cmds.delete(cmds.aimConstraint(rootJoint, self.hipsCtrl.top, aimVector=axes.BK))
        # hipsCtrl -> hipsJoint
        cmds.parentConstraint(self.hipsCtrl.bottom, hipsJoint, maintainOffset=True)

        # set up the root joint ctrls
        self.rootCtrl = mayactrl.RingCtrl('root', rootJoint, scale=1.0*self.globalScale, **ringDefaultArgs)
        self.rootAdjustCtrl = mayactrl.RingCtrl('rootAdjust', rootJoint, scale=0.7*self.globalScale, **ringDefaultArgs)
        # orient the root joint ctrl properly
        ob.vectorAim(self.rootCtrl.top, axes.BK, axes.FW)
        # rootCtrl -> rootAdjustCtrl -> rootJoint
        cmds.parentConstraint(self.rootCtrl.bottom, self.rootAdjustCtrl.top)
        cmds.parentConstraint(self.rootAdjustCtrl.bottom, rootJoint, maintainOffset=True)
        # rootCtrl -> hipsCtrl
        cmds.parentConstraint(self.rootCtrl.bottom, self.hipsCtrl.top, maintainOffset=True)

        # set up the backbone joint ctrls
        self.backboneCtrl = mayactrl.RingCtrl('backbone', backboneJoint, scale=1.0*self.globalScale, **ringDefaultArgs)
        # orient the backbone joint ctrl properly
        ob.vectorAim(self.backboneCtrl.top, axes.FW, axes.FW)
        # backboneCtrl -> backboneJoint
        cmds.parentConstraint(self.backboneCtrl.bottom, backboneJoint, maintainOffset=True)

        # set up the armBase joint ctrls
        self.armBaseCtrl = mayactrl.RingCtrl('armBase', armBaseJoint, scale=1.0*self.globalScale, **ringDefaultArgs)
        self.armBaseAdjustCtrl = mayactrl.RingCtrl('armBaseAdjust', armBaseJoint, scale=0.7*self.globalScale, **ringDefaultArgs)
        # orient the armBase joint ctrl properly
        ob.vectorAim(self.armBaseCtrl.top, axes.FW, axes.FW)
        # armBaseCtrl -> armBaseAdjustCtrl -> armBaseJoint
        cmds.parentConstraint(self.armBaseCtrl.bottom, self.armBaseAdjustCtrl.top)
        cmds.parentConstraint(self.armBaseAdjustCtrl.bottom, armBaseJoint, maintainOffset=True)

        # SET UP NECK/HEAD CTRLS

        # set up neckBase joint ctrl
        self.neckBaseCtrl = mayactrl.RingCtrl('neckBase', neckBaseJoint, scale=1.0*self.globalScale, **ringDefaultArgs)
        self.neckBaseAdjustCtrl = mayactrl.RingCtrl('neckBaseAdjust', self.neckBaseCtrl.bottom, scale=0.7*self.globalScale, **ringDefaultArgs)
        # orient neckBaseCtrl toward neck joint
        ob.vectorAim(self.neckBaseCtrl.top, neckJoint, axes.FW)
        # neckBaseCtrl -> neckBaseAdjustCtrl -> neckBaseJoint
        cmds.parentConstraint(self.neckBaseCtrl.bottom, self.neckBaseAdjustCtrl.top)
        cmds.parentConstraint(self.neckBaseAdjustCtrl.bottom, neckBaseJoint, maintainOffset=True)
        # armBaseCtrl -> neckBaseCtrl
        cmds.parentConstraint(self.armBaseCtrl.bottom, self.neckBaseCtrl.top, maintainOffset=True)

        # set up neck joint ctrl
        self.neckCtrl = mayactrl.RingCtrl('neck', neckJoint, scale=1.0*self.globalScale, **ringDefaultArgs)
        self.neckAdjustCtrl = mayactrl.RingCtrl('neckAdjust', neckJoint, scale=0.7*self.globalScale, **ringDefaultArgs)
        # orient neckCtrl toward head joint
        ob.vectorAim(self.neckCtrl.top, headJoint, axes.FW)
        # neckCtrl -> neckAdjustCtrl -> neckJoint
        cmds.parentConstraint(self.neckCtrl.bottom, self.neckAdjustCtrl.top)
        cmds.parentConstraint(self.neckAdjustCtrl.bottom, neckJoint, maintainOffset=True)
        # neckBaseCtrl -> neckCtrl
        cmds.parentConstraint(self.neckBaseCtrl.bottom, self.neckCtrl.top, maintainOffset=True)

        # set up head joint ctrl
        self.headCtrl = mayactrl.RingCtrl('head', headJoint, normal=axes.UP, scale=1.0*self.globalScale, matchRotation=False)
        # headCtrl -> headJoint
        cmds.parentConstraint(self.headCtrl.bottom, headJoint, maintainOffset=True)
        # neckCtrl -> headCtrl
        cmds.parentConstraint(self.neckCtrl.bottom, self.headCtrl.top, maintainOffset=True)

        # SET UP FRONT/BACK SPINE CTRLS

        # set up the spine back ctrls
        self.spineBackCtrl = mayactrl.RingCtrl('spineBack', backboneJoint, normal=axes.FW, scale=1.25*self.globalScale, matchRotation=False)
        # orient the spine back joint ctrl properly
        ob.vectorAim(self.spineBackCtrl.top, axes.FW, axes.BK)
        cmds.parentConstraint(self.spineBackCtrl.bottom, self.rootCtrl.top, maintainOffset=True)

        # set up the spine front ctrls
        self.spineFrontCtrl = mayactrl.RingCtrl('spineFront', backboneJoint, scale=1.25*self.globalScale, **ringDefaultArgs)
        cmds.parentConstraint(self.spineFrontCtrl.bottom, self.armBaseCtrl.top, maintainOffset=True)

        # SET UP TOP LEVEL SPINE CTRL

        # set up the spine ctrl
        self.spineCtrl = mayactrl.RingCtrl('spine', rootJoint, scale=1.25*self.globalScale, **ringDefaultArgs)
        cmds.parentConstraint(self.spineCtrl.bottom, self.spineBackCtrl.top, maintainOffset=True)
        cmds.parentConstraint(self.spineCtrl.bottom, self.spineFrontCtrl.top, maintainOffset=True)
        cmds.parentConstraint(self.spineCtrl.bottom, self.backboneCtrl.top, maintainOffset=True)
        # constrain the spine ctrl
        cmds.parentConstraint(worldNode, self.spineCtrl.top, maintainOffset=True)


class RigTail (object):
    """
    Rigs a simple, 3-joint tail.
    """
    def __init__ (self,
            tailParent,
            jnts,
            names,
            globalScale = 1.0,
            ):

        # useful for things like ctrl scales
        self.globalScale = globalScale

        self.ctrls = {}
        for name, jnt in zip(names, jnts):
            self.ctrls[name] = mayactrl.RingCtrl(name, jnt, normal=axes.BK, scale=0.3*self.globalScale)
            # orient the tail joint ctrl properly
            ob.vectorAim(self.ctrls[name].top, axes.FW, axes.BK)
            cmds.parentConstraint(self.ctrls[name].bottom, jnt, maintainOffset=True)
        for a, b in py.tweenPairs(names):
            cmds.parentConstraint(self.ctrls[a].bottom, self.ctrls[b].top, maintainOffset=True)
        cmds.parentConstraint(tailParent, self.ctrls[names[0]].top, maintainOffset=True)


class RigClavicle (object):
    """
    Rigs controls for quadruped clavicle.
    """

    def __init__ (self,
            clavicleJoint,
            pivotPoint = None,
            ctrlParent = None,
            globalScale = 1.0,
            ):

        # useful for things like ctrl scales
        self.globalScale = globalScale # TODO: this needs more thought around it

        # determine side being rigged # TODO: axisize this eventually
        side = 'r' if ob.getWSPos(clavicleJoint)[0] < 0 else 'l'

        # get the pivot point vector
        pivotPoint = ob.resolveXYZPosition(pivotPoint)

        # get clavicle joint position for use in positioning control CVs
        x, y, z = ob.getWSPos(clavicleJoint)
        # create the clavicle control
        self.clavicleCtrl = mayactrl.RingCtrl('%s_clavicle' % side, pivotPoint, scale=0.3*self.globalScale)
        # move control CVs to a better location
        cmds.move(
                x, abs(x)*2, 0,
                cmds.ls('%s.cv[*]' % self.clavicleCtrl.ctrl, flatten=True),
                worldSpace=True,
                relative=True,
                ) # TODO: axisize this
        # constrain joint to control
        cmds.parentConstraint(self.clavicleCtrl.bottom, clavicleJoint, maintainOffset=True)
        # constrain control to control parent, if specified
        if ctrlParent:
            cmds.parentConstraint(ctrlParent, self.clavicleCtrl.top, maintainOffset=True)


class RigHip (object):
    """
    Rigs controls for quadruped hips.
    """

    def __init__ (self,
            ikj_hip,
            ctrlParent = None,
            isShoulder = False,
            globalScale = 1.0,
            ):

        # useful for things like ctrl scales
        self.globalScale = globalScale # TODO: this needs more thought around it

        # determine side being rigged # TODO: axisize this eventually
        side = 'r' if ob.getWSPos(ikj_hip)[0] < 0 else 'l'

        # save on some typing
        ringDefaultArgs = {'matchRotation':False, 'normal':(1,0,0)}

        # create the control curve
        # TODO: axisize all of the x-axis stuff below
        x, y, z = ob.getWSPos(ikj_hip)
        hipsCenter = (0, y, z)
        self.hipCtrl = mayactrl.RingCtrl(
                '%s_%s' % (side, 'shoulder' if isShoulder else 'hip'),
                hipsCenter,
                scale=0.4*self.globalScale,
                **ringDefaultArgs
                )
        cmds.move(x * 2, cmds.ls('%s.cv[*]' % self.hipCtrl.ctrl, flatten=True), relative=True, moveX=True)

        # constrain things up
        cmds.parentConstraint(self.hipCtrl.bottom, ikj_hip, maintainOffset=True)
        # constrain control to control parent, if specified
        if ctrlParent:
            cmds.parentConstraint(ctrlParent, self.hipCtrl.top, maintainOffset=True)


class RigShoulder (RigHip):
    """
    Rigs controls for quadruped shoulders.
    """

    def __init__ (self,
            ikjShoulder,
            ctrlParent = None,
            globalScale = 1.0,
            ):

        # use hip rigging base class
        super(RigShoulder, self).__init__(
                ikjShoulder,
                ctrlParent,
                isShoulder=True,
                globalScale=globalScale,
                )

