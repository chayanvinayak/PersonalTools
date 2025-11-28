import time

try:
    import maya.cmds as cmds
except (ImportError):
    print 'WARNING: maya.cmds module not found - some functionality may be broken.'

import py
import gmath
import hier
import naming
import ob
import ik
import polevec
import mayactrl
import rig
import rigfoot

reload(py)
reload(gmath)
reload(hier)
reload(naming)
reload(ob)
reload(ik)
reload(polevec)
reload(mayactrl)
reload(rig)
reload(rigfoot)


## create groups for holding kinds of items
#grps = {}
#layers = 0
#for grp in 'ctrl piv ik notouch!'.split():
#    lay = '!' in grp
#    grp = grp.split('!')[0]
#    grps[grp] = cmds.group(name='grp_%s' % grp, empty=True)
#    if lay:
#        layers += 1
#        cmds.createDisplayLayer(name='lay_%s' % grp, number=layers)

worldNode = 'piv_position' # this thing never moves/moves the entire character # TODO: this is clearly a hack

class RigLimb (object):
    "Base class for rigging quadruped hind and front legs."

    def __init__ (self,
            def_hip,
            def_knee = None,
            def_ankle = None,
            def_ball = None,
            def_toeBase = None,
            def_toeTip = None,
            side = None,
            footBack = None,
            footFront = None,
            footInner = None,
            footOuter = None,
            isArm = False,
            pat_ikj = 'ikj_{side}_{part}',
            pat_fkj = 'fkj_{side}_{part}',
            pat_def = 'def_{side}_{part}',
            globalScale = 1.0,
            **kwargs
            ):

        # useful for things like ctrl scales
        self.globalScale = globalScale # TODO: this needs more thought around it

        # determine side being rigged # TODO: axisize this
        side = self.side = 'r' if ob.getWSPos(def_hip)[0] < 0 else 'l'
        # get the hip's parent
        self.legParent = cmds.listRelatives(def_hip, parent=True)[0]

        # patterns; TODO: so hacky
        self.pat_ikj = pat_ikj
        self.pat_fkj = pat_fkj
        self.pat_def = pat_def

        # set up part name atoms based on leg/arm choice
        if isArm:
            foot = 'hand'
            leg = 'arm'
            hip = 'shoulder'
            knee = 'elbow'
            ankle = 'wrist'
            ball = 'palm'
            toeBase = 'fingerBase'
            toeTip = 'fingerTip'
            elbow = 'knee'
        else:
            foot = 'foot'
            leg = 'leg'
            hip = 'hip'
            knee = 'knee'
            ankle = 'ankle'
            ball = 'ball'
            toeBase = 'toeBase'
            toeTip = 'toeTip'
            elbow = 'elbow'

        # leg joint iteration helpers
        legJointAtomNames = 'hip knee ankle ball toeBase toeTip'.split()
        legJointAtoms = hip, knee, ankle, ball, toeBase, toeTip

        # build all relevant joint names based on leg/arm choice
        self.names = naming.Names()
        for name, part in zip(legJointAtomNames, legJointAtoms):
            for kind, pat in ('def', self.pat_def), ('ikj', self.pat_ikj), ('fkj', self.pat_fkj):
                varName = '%s_%s' % (kind, name)
                partName = pat.replace('{side}', side).replace('{part}', part)
                self.names.addName(varName, partName)
                # create the ikj and fkj joints
                if kind != 'def':
                    rig.duplicateJointInWorld(self.names['def_%s' % name], partName)
        # parent up ikj and fkj joints
        for kind in 'ikj', 'fkj':
            for a, b in py.tweenPairs(legJointAtomNames):
                cmds.parent(self.names['%s_%s' % (kind, b)], self.names['%s_%s' % (kind, a)])
            cmds.parent(self.names['%s_%s' % (kind, legJointAtomNames[0])], self.legParent)

        # TODO: set up def joint argument overrides here

        # use user's foot piv locations, or sensible defaults
        self.footBack = footBack or 'lay_%s_%sBack' % (self.side, foot)
        self.footFront = footFront or 'lay_%s_%sFront' % (self.side, foot)
        self.footInner = footInner or 'lay_%s_%sInner' % (self.side, foot)
        self.footOuter = footOuter or 'lay_%s_%sOuter' % (self.side, foot)

        # TODO: having to call str everywhere in the following sections is ridiculous

        # create leg IK handle
        self.legIk, eff = cmds.ikHandle(
            name = 'ik_%s_%s' % (self.side, leg),
            startJoint = str(self.names.ikj_hip),
            endEffector = str(self.names.ikj_ankle),
            solver = 'ikRPsolver')
        cmds.rename(eff, self.legIk.replace('ik', 'ikeff', 1))

        # create leg IK pole vector
        pvSpot = polevec.getLimbPoleVectorCtrlPosition(
                str(self.names.ikj_hip),
                str(self.names.ikj_knee),
                str(self.names.ikj_ankle),
                distScale=0.6,
                )
        self.legPv = mayactrl.ZeroPiv('%s_pv%s' % (self.side, leg.capitalize()), pvSpot)
        # pole vector constrain leg IK to new leg PV
        cmds.poleVectorConstraint(self.legPv.piv, self.legIk)


        # SET UP FK JOINT CONTROLS

        # self.legParent -> ctrl_fkHip -> fkj_hip
        self.ctrl_fkHip = mayactrl.RingCtrl(str(self.names.fkj_hip), str(self.names.fkj_hip), scale=0.7*self.globalScale)
        cmds.parentConstraint(self.ctrl_fkHip.ctrl, str(self.names.fkj_hip))
        cmds.parentConstraint(self.legParent, self.ctrl_fkHip.top, maintainOffset=True)

        # ctrl_fkHip -> ctrl_fkKnee -> fkj_knee
        self.ctrl_fkKnee = mayactrl.RingCtrl(str(self.names.fkj_knee), str(self.names.fkj_knee), scale=0.6*self.globalScale)
        cmds.parentConstraint(self.ctrl_fkKnee.ctrl, str(self.names.fkj_knee))
        cmds.parentConstraint(self.ctrl_fkHip.bottom, self.ctrl_fkKnee.top, maintainOffset=True)

        # ctrl_fkKnee -> ctrl_fkAnkle -> fkj_ankle
        self.ctrl_fkAnkle = mayactrl.RingCtrl(str(self.names.fkj_ankle), str(self.names.fkj_ankle), scale=0.5*self.globalScale)
        cmds.parentConstraint(self.ctrl_fkAnkle.ctrl, str(self.names.fkj_ankle))
        cmds.parentConstraint(self.ctrl_fkKnee.bottom, self.ctrl_fkAnkle.top, maintainOffset=True)

        # ctrl_fkAnkle -> ctrl_fkBall -> fkj_ball
        self.ctrl_fkBall = mayactrl.RingCtrl(str(self.names.fkj_ball), str(self.names.fkj_ball), scale=0.4*self.globalScale)
        cmds.parentConstraint(self.ctrl_fkBall.ctrl, str(self.names.fkj_ball))
        cmds.parentConstraint(self.ctrl_fkAnkle.bottom, self.ctrl_fkBall.top, maintainOffset=True)

        # ctrl_fkBall -> ctrl_fkToeBase -> fkj_toeBase
        self.ctrl_fkToeBase = mayactrl.RingCtrl(str(self.names.fkj_toeBase), str(self.names.fkj_toeBase), scale=0.4*self.globalScale)
        cmds.parentConstraint(self.ctrl_fkToeBase.ctrl, str(self.names.fkj_toeBase))
        cmds.parentConstraint(self.ctrl_fkBall.bottom, self.ctrl_fkToeBase.top, maintainOffset=True)


        # CREATE FOOT SETTINGS CONTROL
        x, y, z = ob.getWSPos(str(self.names.def_ball))
        self.ctrl_legSettings = mayactrl.RingCtrl(
                '%s_%sSettings' % (self.side, leg),
                (x,-y,z),
                scale=0.1*self.globalScale,
                matchRotation=False) # TODO: axisize this
        cmds.parentConstraint(str(self.names.def_ball), self.ctrl_legSettings.top, maintainOffset=True)

        # SWITCHABLY CONSTRAIN DEF JOINTS TO IKJ AND FKJ JOINTS
        for part in legJointAtoms:
            ob.createCtrlDrivenConstraintSwitch(
                    self.pat_ikj.replace('{side}',self.side).replace('{part}',part),
                    self.pat_fkj.replace('{side}',self.side).replace('{part}',part),
                    self.pat_def.replace('{side}',self.side).replace('{part}',part),
                    'ikFk',
                    self.ctrl_legSettings.ctrl) # Maya 2008/Python 2.5.1 = no string.format :(

        # call the external foot rigging script
        self.footRig = rigfoot.RigFoot(
                ankleJoint = str(self.names.ikj_ball),
                ballJoint = str(self.names.ikj_toeBase),
                toeJoint = str(self.names.ikj_toeTip),
                footPivot = str(self.names.ikj_ball),
                footFront = self.footFront,
                footBack = self.footBack,
                footInner = self.footInner,
                footOuter = self.footOuter,
                layout = False,
                isHand=isArm,
                )

        # make some hind foot control curves, created by new ob.stringifySelectedCurve function
        # TODO: curve data/shapes should be handled by mayactrl.py (smart controls would adapt to positions, etc)
        ctrl_ikLeg_data = {}

        ctrl_ikLeg_data['l'] = '''
        -0.303239 -0.229571 -0.322140
        -0.358281 -0.229571 0.708562
        0.470408 -0.229571 0.708562
        0.306635 -0.229571 -0.322140
        -0.303239 -0.229571 -0.322140
        -0.223437 0.240030 -0.199286
        -0.288252 0.173029 0.588934
        -0.358281 -0.229571 0.708562
        -0.288252 0.173029 0.588934
        0.358304 0.173029 0.588934
        0.470408 -0.229571 0.708562
        0.358304 0.173029 0.588934
        0.214892 0.240030 -0.199286
        0.306635 -0.229571 -0.322140
        0.214892 0.240030 -0.199286
        -0.223437 0.240030 -0.199286
        '''

        ctrl_ikLeg_data['r'] = '''
        -0.306635 -0.229571 -0.322140
        -0.470408 -0.229571 0.708562
        0.358281 -0.229571 0.708562
        0.303239 -0.229571 -0.322140
        -0.306635 -0.229571 -0.322140
        -0.214892 0.240030 -0.199286
        -0.358304 0.173029 0.588934
        -0.470408 -0.229571 0.708562
        -0.358304 0.173029 0.588934
        0.288252 0.173029 0.588934
        0.358281 -0.229571 0.708562
        0.288252 0.173029 0.588934
        0.223437 0.240030 -0.199286
        0.303239 -0.229571 -0.322140
        0.223437 0.240030 -0.199286
        -0.214892 0.240030 -0.199286
        '''

        self.ctrl_ikLeg = cmds.curve(
                degree=1,
                name='ctrl_%s_ik%s' % (self.side, leg.capitalize()),
                point=zip(*[iter([float(f)*self.globalScale for l in ctrl_ikLeg_data[self.side].split('\n') if l for f in l.split()])]*3)
                )
        self.zero_ctrl_ikLeg = cmds.group(world=True, empty=True, name='zero_%s' % self.ctrl_ikLeg)
        self.ctrl_ikLeg = cmds.parent(self.ctrl_ikLeg, self.zero_ctrl_ikLeg)[0]
        cmds.delete(cmds.pointConstraint(self.footRig.piv_foot, self.zero_ctrl_ikLeg))
        cmds.parentConstraint(self.ctrl_ikLeg, self.footRig.piv_foot)

        # set up foot attrs on new control
        self.footRig.rigFootAttrs(self.ctrl_ikLeg)

        # constrain the inverse foot to the IK arm control
        cmds.parentConstraint(self.ctrl_ikLeg, self.footRig.piv_foot)
        # lock up attrs on IK arm control
        ob.lockAndHideAttrs(self.ctrl_ikLeg, ob.SV)

        ctrl_pvLeg_data = '''
        -0.317351 -0.106261 -0.106261
        -0.317351 -0.106261 0.106261
        0.000000 0.000000 0.000000
        0.000000 0.000000 0.000000
        -0.317351 -0.106261 -0.106261
        -0.317351 0.106261 -0.106261
        -0.317351 0.106261 0.106261
        -0.317351 -0.106261 0.106261
        -0.317351 0.106261 0.106261
        0.000000 0.000000 0.000000
        0.000000 0.000000 0.000000
        0.000000 0.000000 0.000000
        0.000000 0.000000 0.000000
        0.000000 0.000000 0.000000
        0.000000 0.000000 0.000000
        -0.317351 0.106261 -0.106261
        '''
        self.ctrl_pvLeg = cmds.curve(
                degree=1,
                name='ctrl_%s_pv%s' % (self.side, leg.capitalize()),
                point=zip(*[iter([float(f)*self.globalScale for l in ctrl_pvLeg_data.split('\n') if l for f in l.split()])]*3)
                )
        self.zero_ctrl_pvLeg = cmds.group(world=True, empty=True, name='zero_%s' % self.ctrl_pvLeg)
        self.ctrl_pvLeg = cmds.parent(self.ctrl_pvLeg, self.zero_ctrl_pvLeg)[0]
        # create aiming cluster for arm PV's curve shape (must do this before moving it away from the origin
        cluster = cmds.cluster('%s.cv[*]' % self.ctrl_pvLeg, name='clust_%s_pvLegCtrl' % self.side, relative=True)[1]
        cmds.move(0, 0, 0, '%s.scalePivot' % cluster, '%s.rotatePivot' % cluster)
        cluster = cmds.parent(cluster, self.ctrl_pvLeg)[0]
        cmds.setAttr('%s.visibility' % cluster, 0)
        # align and constrain the arm PV piv to the arm PV ctrl
        self.zero_ctrl_pvLeg = cmds.parent(self.zero_ctrl_pvLeg, self.legPv.zero)[0]
        ob.zeroOut(self.zero_ctrl_pvLeg)
        self.zero_ctrl_pvLeg = cmds.parent(self.zero_ctrl_pvLeg, world=True)[0]
        # aim the cluster at the IK knee joint
        cmds.aimConstraint(str(self.names.ikj_knee), cluster)
        cmds.pointConstraint(self.ctrl_pvLeg, self.legPv.zero)
        # allow the IK arm PV control to move with the IK arm control
        ob.createCtrlDrivenConstraintSwitch(worldNode, self.ctrl_ikLeg, self.zero_ctrl_pvLeg, 'lockToFoot', self.ctrl_pvLeg, maintainOffset=True)
        ob.lockAndHideAttrs(self.ctrl_pvLeg, ob.RSV)

        # lock up unwanted channels
        ob.lockAndHideAttrs(self.ctrl_ikLeg, ob.SV)
        ob.lockAndHideAttrs(self.ctrl_pvLeg, ob.RSV)
        ob.lockAndHideAttrs(self.ctrl_legSettings.ctrl, ob.TRSV)


class RigLeg (RigLimb):
    "Rigs a quadruped hind leg, given a few parameters."

    def __init__ (self,
            def_hip,
            freeLockCtrl = None,
            autoAnkleTargetParent = 'def_hips',
            **kwargs):

        # do all the base limb rigging
        super(RigLeg, self).__init__(def_hip, **kwargs)

        # object that the piv the ankle aims at should constrain to
        self.autoAnkleTargetParent = autoAnkleTargetParent

        # create an IK for the quadruped's raised ankle
        self.ankleIk, self.anklePv, sj, ej = ik.singleJointIkWithPoleVector(str(self.names.ikj_ball), '%s_ankle' % self.side)
        # create a place to constrain the new IK in the inverse foot
        self.piv_ankleIk = ob.createPositionGroup(str(self.names.ikj_ball), name='piv_%s_ankle_ik' % self.side)
        # parent the new piv into the right place in the inverse foot
        self.piv_ankleIk = cmds.parent(self.piv_ankleIk, self.footRig.piv_ballRoll)
        # constrain the ankle IK to the inverse foot's new pivot
        cmds.pointConstraint(self.piv_ankleIk, self.ankleIk)

        # CREATE AIM SYSTEM TO HELP KEEP FOOT PARALLEL WITH UPPER LEG

        # CREATE/PLACE/CONSTRAIN THE AUTO ANKLE AIM TARGET
        # get the distance between ankle and hip
        dist = gmath.vectorDistance(str(self.names.ikj_hip), str(self.names.ikj_ankle))
        # create auto ankle target piv at (and aligned with) the ik ankle joint
        self.aimTarget = mayactrl.ZeroPiv('%s_autoAnkleAimTarget' % self.side, str(self.names.ikj_ankle))
        # record its pos and move it along the ik ankle joint vector
        oldPos = ob.getWSPos(self.aimTarget.zero)
        cmds.move(dist, self.aimTarget.zero, objectSpace=True, relative=True, moveX=True)
        # check if we moved it up instead of down, and invert what we did if not
        newPos = ob.getWSPos(self.aimTarget.zero)
        if newPos[1] < oldPos[1]:
            cmds.move(dist*-2, self.aimTarget.zero, objectSpace=True, relative=True, moveX=True)
        cmds.parentConstraint(self.autoAnkleTargetParent, self.aimTarget.zero, maintainOffset=True) # FIXME: clunky constraint target callout

        # CREATE/PLACE/CONSTRAIN THE AUTO ANKLE AIM PIV
        # create the actual aimer piv that aims the ankle
        self.autoAnkleAim = mayactrl.ZeroPiv('%s_autoAnkleAim' % self.side, str(self.names.ikj_ball))
        # constrain it to the toe tip roll piv inside the inverse foot
        cmds.pointConstraint(self.piv_ankleIk, self.autoAnkleAim.zero, maintainOffset=True)
        # aim it at the auto ankle aim target (up behind the hips), and use the leg ik pv as its up object
        cmds.aimConstraint(self.aimTarget.piv, self.autoAnkleAim.zero, worldUpType='object', worldUpObject=self.legPv.piv)

        # CREATE/PLACE/CONSTRAIN THE AUTO ANKLE CTRL
        self.autoAnkleCtrl = mayactrl.RingCtrl('%s_autoAnkle' % self.side, self.autoAnkleAim.piv, scale=0.3*self.globalScale)
        # constrain the new auto ankle control to the auto ankle aim piv
        cmds.parentConstraint(self.autoAnkleAim.piv, self.autoAnkleCtrl.top)

        # CREATE/PLACE/CONSTRAIN THE MANUAL ANKLE CTRL
        self.manualAnkleCtrl = mayactrl.RingCtrl('%s_manualAnkle' % self.side, self.autoAnkleCtrl.top, scale=0.3*self.globalScale)
        # constrain the new manual ankle control to the toe base roll piv in the inverse foot, and keep its auto-ankle-matched orientation
        cmds.parentConstraint(self.footRig.piv_ballRoll, self.manualAnkleCtrl.top, maintainOffset=True)

        # now is a good time to constrain the anklePv to the new manual ankle ctrl
        cmds.parentConstraint(self.manualAnkleCtrl.bottom, self.anklePv, maintainOffset=True)

        # CREATE/PLACE/CONSTRAIN PIVS FOR LEG IK TO POINT CONSTRAIN TO (WHICH ALSO MOVES THE ANKLE IK BASE)

        # NON-AIMING ankle position (only moves with foot pivs)
        self.manualAnkle = mayactrl.ZeroPiv('%s_manualAnkle' % self.side, str(self.names.ikj_ankle))
        # parent constrain manual ankle position piv to manual ankle control
        cmds.parentConstraint(self.manualAnkleCtrl.bottom, self.manualAnkle.zero, maintainOffset=True) # TODO: consider parenting into foot piv structure

        # AIMING ankle position (moves based on leg position, pole vector position, etc, to auto-orient the ankle)
        self.autoAnkle = mayactrl.ZeroPiv('%s_autoAnkle' % self.side, str(self.names.ikj_ankle))
        # parent constrain auto ankle position piv to auto ankle control
        cmds.parentConstraint(self.autoAnkleCtrl.bottom, self.autoAnkle.zero, maintainOffset=True)

        # set up leg IK auto/manual switching
        self.legIkPntCon = ob.createConstraintSwitch(self.manualAnkle.piv, self.autoAnkle.piv, self.legIk, 'autoAnkle', constraintType='point')

        # CREATE/PLACE/CONSTRAIN PIVS FOR ORIENTING THE ANKLE'S POLE VECTOR
        # duplicate manual ankle pv for auto ankle
        self.autoAnklePv = mayactrl.ZeroPiv('%s_autoAnklePv' % self.side, self.anklePv)
        # create pole vector constraint switch on ankle IK between inverse foot rig and auto ankle control
        self.anklePvPVCon = ob.createConstraintSwitch(self.anklePv, self.autoAnklePv.piv, self.ankleIk, 'autoAnkle', constraintType='poleVector')
        # constrain ankle pv piv to auto ankle control so it moves with foot, and can be controlled
        cmds.parentConstraint(self.autoAnkleCtrl.bottom, self.autoAnklePv.piv, maintainOffset=True) # FIXME: shouldn't be constraining piv

        # hook up the autoAnkle switches
        cmds.addAttr(self.ctrl_ikLeg, longName='autoAnkle', minValue=0, maxValue=1, defaultValue=0, keyable=True, hidden=False)

        # connect up the auto ankle point and pole vector constraints
        cmds.connectAttr('%s.autoAnkle' % self.ctrl_ikLeg, '%s.autoAnkle' % self.anklePvPVCon)
        cmds.connectAttr('%s.autoAnkle' % self.ctrl_ikLeg, '%s.autoAnkle' % self.legIkPntCon)

        # connect up auto ankle manual and static control visibilities
        ob.createVisSwitch(self.manualAnkleCtrl.ctrl, self.autoAnkleCtrl.ctrl, self.ctrl_ikLeg, 'autoAnkle')
        # lock up attrs on the manual and auto ankle controls
        ob.lockAndHideAttrs(self.manualAnkleCtrl.ctrl, ob.TSV)
        ob.lockAndHideAttrs(self.autoAnkleCtrl.ctrl, ob.TSV)


        # SET UP IK/FK VIS SWITCHES
        # we hide the auto/manual ankle ctrl zeroes, as there is already vis-switching on the controls themselves
        ob.createVisSwitch(
                (self.ctrl_ikLeg, self.ctrl_pvLeg, self.autoAnkleCtrl.zero, self.manualAnkleCtrl.zero),
                (self.ctrl_fkHip.ctrl, self.ctrl_fkKnee.ctrl, self.ctrl_fkAnkle.ctrl, self.ctrl_fkBall.ctrl, self.ctrl_fkToeBase.ctrl),
                self.ctrl_legSettings.ctrl,
                'ikFk'
                )

        # set up free/lock to body, if control specified
        if freeLockCtrl:
            ob.createCtrlDrivenConstraintSwitch(worldNode, freeLockCtrl, self.zero_ctrl_ikLeg, 'lockToHips', self.ctrl_ikLeg, maintainOffset=True)

        # lock up unwanted channels
        ob.lockAndHideAttrs(self.ctrl_fkHip.ctrl, ob.SV)
        ob.lockAndHideAttrs(self.ctrl_fkKnee.ctrl, ob.SV)
        ob.lockAndHideAttrs(self.ctrl_fkAnkle.ctrl, ob.SV)
        ob.lockAndHideAttrs(self.ctrl_fkBall.ctrl, ob.SV)
        ob.lockAndHideAttrs(self.ctrl_fkToeBase.ctrl, ob.SV)


class RigArm (RigLimb):
    "Rigs a quadruped front leg, given a few parameters."

    def __init__ (self,
            def_hip,
            freeLockCtrl = None,
            **kwargs):

        # do all the base limb rigging
        super(RigArm, self).__init__(def_hip, isArm=True, **kwargs)

        # create and parent new forearm IK joints
        # these help the IK skip the inline wrist
        self.ikj_ikShoulder  =  rig.Joint(
                'ikj_%s_ikShoulder' % self.side,
                position = str(self.names.ikj_hip),
                preAligner = str(self.names.ikj_ball),
                postAligner = str(self.names.ikj_knee),
                layout = False
                )
        self.ikj_ikElbow  =  rig.Joint(
                'ikj_%s_ikElbow' % self.side,
                position = str(self.names.ikj_knee),
                preAligner = str(self.names.ikj_hip),
                postAligner = str(self.names.ikj_ball),
                layout = False
                )
        self.ikj_ikPalm  =  rig.Joint(
                'ikj_%s_ikPalm' % self.side,
                position = str(self.names.ikj_ball),
                preAligner = str(self.names.ikj_knee),
                postAligner = str(self.names.ikj_toeBase),
                layout = False
                )
        cmds.parent(self.ikj_ikPalm.joint, self.ikj_ikElbow.joint)
        cmds.parent(self.ikj_ikElbow.joint, self.ikj_ikShoulder.joint)
        if cmds.objExists(self.legParent):
            cmds.parent(self.ikj_ikShoulder.joint, self.legParent)

        self.straightArmIk, eff = cmds.ikHandle(
            name='ik_%s_straightArm' % self.side,
            startJoint=self.ikj_ikShoulder.joint,
            endEffector=self.ikj_ikPalm.joint,
            solver='ikRPsolver')
        cmds.rename(eff, self.straightArmIk.replace('ik', 'ikeff', 1))

        # point constrain straight arm IK into the inverse foot
        cmds.pointConstraint(self.footRig.piv_legIk, self.straightArmIk)
        # pole vector constrain straight arm IK to the leg PV
        cmds.poleVectorConstraint(self.legPv.piv, self.straightArmIk)

        self.wristIk, self.wristPv, sj, ej = ik.singleJointIkWithPoleVector(str(self.names.ikj_ball), '%s_wrist' % self.side)


        # SET UP AUTO-AIMING WRIST

        # create the original, manual, and auto wrist IK target positions
        self.wristIkPos = mayactrl.ZeroPiv('%s_wristIkPos' % self.side, str(self.names.ikj_ankle))
        self.autoWristIkPos = mayactrl.ZeroPiv('%s_autoWristIkPos' % self.side, str(self.names.ikj_ankle))
        self.manualWristIkPos = mayactrl.ZeroPiv('%s_manualWristIkPos' % self.side, str(self.names.ikj_ankle))
        # constrain the original wrist IK position's zero to the long IK elbow
        cmds.parentConstraint(self.ikj_ikElbow.joint, self.wristIkPos.zero, maintainOffset=True)

        # create aim "up" object for use in upcoming aimConstraint and constrain it into the inverse hand
        x, y, z = ob.getWSPos(str(self.names.ikj_ball))
        x *= 3 # move out a bit from the IK palm joint
        self.wristUp = mayactrl.ZeroPiv('%s_wristAimUp' % self.side)
        ob.setWSPos(self.wristUp.zero, (x,y,z))
        # constrain wrist "up" to the IK elbow so the auto wrist control's aim constraint secondary axis can stay perpendicular to the leg
        cmds.parentConstraint(self.ikj_ikElbow.joint, self.wristUp.zero, maintainOffset=True) # TODO: find a way to do this without direct skeleton access(?)


        # AIMING WRIST

        # create and zero auto wrist ctrl
        self.autoWristCtrl = mayactrl.RingCtrl('%s_autoWrist' % self.side, self.footRig.piv_legIk, scale=0.3*self.globalScale)
        # point constrain the wrist auto control's zero into the inverse foot
        cmds.pointConstraint(self.footRig.piv_legIk, self.autoWristCtrl.top)
        # aim constrain wrist auto control's zero at the original wrist position (moves with long elbow; serves as auto control's "home" target)
        cmds.aimConstraint(self.wristIkPos.piv, self.autoWristCtrl.top, aimVector=(1, 0, 0), worldUpType='object', worldUpObject=self.wristUp.piv)

        # constrain the auto wrist IK position's zero to the auto wrist ctrl's piv
        cmds.parentConstraint(self.autoWristCtrl.bottom, self.autoWristIkPos.zero, maintainOffset=True)


        # FIXED WRIST

        # create and zero manual wrist ctrl
        self.manualWristCtrl = mayactrl.RingCtrl('%s_manualWrist' % self.side, self.autoWristCtrl.top, scale=0.4*self.globalScale)
        # constrain the manual wrist control's zero into the inverse foot
        cmds.parentConstraint(self.footRig.piv_legIk, self.manualWristCtrl.top, maintainOffset=True)

        # constrain the manual wrist IK position's zero to the manual wrist ctrl's piv
        cmds.parentConstraint(self.manualWristCtrl.bottom, self.manualWristIkPos.zero, maintainOffset=True)

        # set up arm IK and wrist IK and PV auto/manual switching
        for item in self.legIk, self.wristIk, self.wristPv:
            ob.createCtrlDrivenConstraintSwitch(
                    self.manualWristIkPos.piv,
                    self.autoWristIkPos.piv,
                    item,
                    'autoWrist',
                    self.ctrl_ikLeg,
                    maintainOffset=True,
                    )

        # connect up auto ankle fixed and static control visibilities
        ob.createVisSwitch(self.manualWristCtrl.ctrl, self.autoWristCtrl.ctrl, self.ctrl_ikLeg, 'autoWrist')
        # lock up attrs on the fixed and auto ankle controls
        ob.lockAndHideAttrs(self.manualWristCtrl.bottom, ob.TSV)
        ob.lockAndHideAttrs(self.autoWristCtrl.ctrl, ob.TSV)


        # SET UP IK/FK VIS SWITCHES
        # we hide the auto/manual wrist ctrl zeroes, as there is already vis-switching on the controls themselves
        ob.createVisSwitch(
                (self.ctrl_ikLeg, self.ctrl_pvLeg, self.autoWristCtrl.zero, self.manualWristCtrl.zero),
                (self.ctrl_fkHip.ctrl, self.ctrl_fkKnee.ctrl, self.ctrl_fkAnkle.ctrl, self.ctrl_fkBall.ctrl, self.ctrl_fkToeBase.ctrl),
                self.ctrl_legSettings.ctrl,
                'ikFk'
                )

        # set up free/lock to body, if control specified
        if freeLockCtrl:
            ob.createCtrlDrivenConstraintSwitch(worldNode, freeLockCtrl, self.zero_ctrl_ikLeg, 'lockToArmBase', self.ctrl_ikLeg, maintainOffset=True)

        # lock up unwanted channels
        ob.lockAndHideAttrs(self.ctrl_fkHip.ctrl, ob.SV)
        ob.lockAndHideAttrs(self.ctrl_fkKnee.ctrl, ob.SV)
        ob.lockAndHideAttrs(self.ctrl_fkAnkle.ctrl, ob.SV)
        ob.lockAndHideAttrs(self.ctrl_fkBall.ctrl, ob.SV)
        ob.lockAndHideAttrs(self.ctrl_fkToeBase.ctrl, ob.SV)

