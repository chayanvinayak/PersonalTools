try:
    import maya.cmds as cmds
except ImportError:
    print 'WARNING: maya.cmds module not found - some functionality may be broken.'

try:
    import maya.mel as mel
except ImportError:
    print 'WARNING: maya.mel module not found - some functionality may be broken.'

import gmath
import scene
import ik
import ob
import hier
import rig

reload(gmath)
reload(scene)
reload(ik)
reload(ob)
reload(hier)
reload(rig)


class RigFoot (object):
    "Rigs a foot, given a few parameters."

    def __init__ (self,
            ankleJoint,
            ballJoint,
            toeJoint,
            footPivot = None,
            footBack = None,
            footFront = None,
            footInner = None,
            footOuter = None,
            layout = True,
            manipScale = 0.1,
            isHand = False,
            ):
        "Pass in ankle joint, ball joint, toe joint; layout=True will give ManipPoint instances for user placement."

        # necessary args:
        self.ankleJoint = ankleJoint
        self.ballJoint = ballJoint
        self.toeJoint = toeJoint
        self.side = 'l' if scene.isOnLeft(self.ankleJoint) else 'r'
        self.isHand = isHand is True
        self.footPivot = footPivot or ankleJoint # (ankle great for bipeds, not great for quadrupeds)

        # optional args:
        self.footBackPos = ob.resolveXYZPosition(footBack)
        self.footFrontPos = ob.resolveXYZPosition(footFront)
        self.footInnerPos = ob.resolveXYZPosition(footInner)
        self.footOuterPos = ob.resolveXYZPosition(footOuter)
        self.layout = layout == True # allows layout via ManipPoint instances before final rigging
        self.layoutManipScale = manipScale

        self.generateNewObjectNames()
        if self.layout:
            self.createLayoutManips()
        else:
            self.rigFoot()

    def generateNewObjectNames (self):
        "Creates names for the objects created for this foot."

        pat_ik = 'ik_%s_%s' % (self.side, '%s')
        pat_piv = 'piv_%s_%s' % (self.side, '%s')
        pat_manip = 'lay_%s_%s' % (self.side, '%s')

        if self.isHand:
            leg = 'arm'
            foot = 'hand'
            ankle = 'wrist'
            heel = 'palm'
            toeBase = 'fingerBase'
            toeTip = 'fingerTip'
        else:
            leg = 'leg'
            foot = 'foot'
            ankle = 'ankle'
            heel = 'heel'
            toeBase = 'toeBase'
            toeTip = 'toeTip'

        # generate all the piv names
        self.name_footPiv = pat_piv % foot
        self.name_heelSwivelPiv = pat_piv % '%sSwivel' % heel
        self.name_toeSwivelPiv = pat_piv % '%sSwivel' % toeTip
        self.name_ballSwivelPiv = pat_piv % '%sSwivel' % toeBase
        self.name_footInnerPiv = pat_piv % '%sInner' % foot
        self.name_footOuterPiv = pat_piv % '%sOuter' % foot
        self.name_heelRollPiv = pat_piv % '%sRoll' % heel
        self.name_toeRollPiv = pat_piv % '%sRoll' % toeTip
        self.name_ballRollPiv = pat_piv % '%sRoll' % toeBase
        self.name_ankleIkPiv = pat_piv % '%s_ik' % self.ankleJoint
        self.name_toeWavePiv = pat_piv % '%sWave' % toeBase
        self.name_ballIkPiv = pat_piv % '%s_ik' % self.ballJoint
        self.name_legIkPiv = pat_piv % '%s_ik' % leg

        # names for the IK handle pole vectors
        self.name_anklePvSuffix = '%s_%s' % (self.side, self.ankleJoint)
        self.name_ballPvSuffix = '%s_%s' % (self.side, self.ballJoint)

        # generate the layout manip names
        self.name_layoutManipFootBack = pat_manip % '%sBack' % foot
        self.name_layoutManipFootFront = pat_manip % '%sFront' % foot
        self.name_layoutManipFootInner = pat_manip % '%sInner' % foot
        self.name_layoutManipFootOuter = pat_manip % '%sOuter' % foot

    def layoutManipFootBackCallback (self, manip):
        "Takes returned instance of interactive ManipPoint, finds its new, user-placed position, and stores it locally."
        self.footBackPos = manip.getPosition()

    def layoutManipFootFrontCallback (self, manip):
        "Takes returned instance of interactive ManipPoint, finds its new, user-placed position, and stores it locally."
        self.footFrontPos = manip.getPosition()

    def layoutManipFootInnerCallback (self, manip):
        "Takes returned instance of interactive ManipPoint, finds its new, user-placed position, and stores it locally."
        self.footInnerPos = manip.getPosition()

    def layoutManipFootOuterCallback (self, manip):
        "Takes returned instance of interactive ManipPoint, finds its new, user-placed position, and stores it locally."
        self.footOuterPos = manip.getPosition()

    def createLayoutManips (self):
        "If layout is specified, creates ManipPoint instances to allow user to place boundaries of foot for pivots."
        # create instances of ManipPoint at solved joint positions for user tweaks - callbacks update this instance with said position tweaks
        # TODO: clean this messiness up!
        self.layoutManipFootBack = rig.ManipPoint(name=self.name_layoutManipFootBack, position=self.footBackPos, scale=self.layoutManipScale, callback=self.layoutManipFootBackCallback)
        self.layoutManipFootFront = rig.ManipPoint(name=self.name_layoutManipFootFront, position=self.footFrontPos, scale=self.layoutManipScale, callback=self.layoutManipFootFrontCallback)
        self.layoutManipFootInner = rig.ManipPoint(name=self.name_layoutManipFootInner, position=self.footInnerPos, scale=self.layoutManipScale, callback=self.layoutManipFootInnerCallback)
        self.layoutManipFootOuter = rig.ManipPoint(name=self.name_layoutManipFootOuter, position=self.footOuterPos, scale=self.layoutManipScale, callback=self.layoutManipFootOuterCallback)
        ankleX = ob.resolveXYZPosition(self.ankleJoint)[0]
        footBackPos = self.layoutManipFootBack.getPosition()
        if footBackPos == (0, 0, 0):
            self.layoutManipFootBack.setPosition((ankleX, footBackPos[1], footBackPos[2]))
            print (ankleX, footBackPos[1], footBackPos[2])
        footFrontPos = self.layoutManipFootFront.getPosition()
        if footFrontPos == (0, 0, 0):
            self.layoutManipFootFront.setPosition((ankleX, footFrontPos[1], footFrontPos[2]))
        cmds.select(clear=True)

    def rigFoot (self):
        # destroy the layout ManipPoints, if they exist (we already have their locations stored, thanks to the layoutManip* callbacks)
        try:
            self.layoutManipFootBack.hideManip()
            self.layoutManipFootFront.hideManip()
            self.layoutManipFootInner.hideManip()
            self.layoutManipFootOuter.hideManip()
        except:
            pass

        # create and place all of the pivots
        self.piv_foot = ob.createPositionGroup(self.footPivot, name=self.name_footPiv)
        self.piv_heelSwivel = ob.createPositionGroup(self.footBackPos, name=self.name_heelSwivelPiv)
        self.piv_toeSwivel = ob.createPositionGroup(self.footFrontPos, name=self.name_toeSwivelPiv)
        self.piv_ballSwivel = ob.createPositionGroup(self.ballJoint, name=self.name_ballSwivelPiv)
        self.piv_footInner = ob.createPositionGroup(self.footInnerPos, name=self.name_footInnerPiv)
        self.piv_footOuter = ob.createPositionGroup(self.footOuterPos, name=self.name_footOuterPiv)
        self.piv_heelRoll = ob.createPositionGroup(self.footBackPos, name=self.name_heelRollPiv)
        self.piv_toeRoll = ob.createPositionGroup(self.footFrontPos, name=self.name_toeRollPiv)
        self.piv_ballRoll = ob.createPositionGroup(self.ballJoint, name=self.name_ballRollPiv)
        self.piv_ankleIk = ob.createPositionGroup(self.ballJoint, name=self.name_ankleIkPiv)
        self.piv_toeWave = ob.createPositionGroup(self.ballJoint, name=self.name_toeWavePiv)
        self.piv_ballIk = ob.createPositionGroup(self.toeJoint, name=self.name_ballIkPiv)
        self.piv_legIk = ob.createPositionGroup(self.footPivot, name=self.name_legIkPiv)

        # parent things into the correct hierarchy
        invFootHierarchy = """
        foot
            heelSwivel
                toeSwivel
                    ballSwivel
                        footInner
                            footOuter
                                heelRoll
                                    toeRoll
                                        ballRoll
                                            legIk
                                            ankleIk
                                        toeWave
                                            ballIk
        """
        invFootHier = hier.HierString(invFootHierarchy) # create a hierarchy from the preceeding multiline string
        # TODO: this craziness should be automated through HierString - let it do the work of creating and parenting things
        # TODO: also need a cleaner way to attach random data to HierString nodes, probably through user vars concept
        for item in invFootHier.hier:
            if item['parent']:
                node = self.__dict__['piv_%s' % item['node']]
                parent = self.__dict__['piv_%s' % item['parent']['node']]
                node = cmds.parent(node, parent)[0]

        # create the IK handles for the feet and set up proper constraints

        self.ankleIk, self.ankleIkPv, sj, ej = ik.singleJointIkWithPoleVector(self.ballJoint, self.name_anklePvSuffix)
        cmds.pointConstraint(self.piv_ankleIk, self.ankleIk)
        cmds.parent(self.ankleIkPv, self.piv_ballRoll)

        self.ballIk, self.ballIkPv, sj, ej = ik.singleJointIkWithPoleVector(self.toeJoint, self.name_ballPvSuffix)
        cmds.pointConstraint(self.piv_ballIk, self.ballIk)
        cmds.parent(self.ballIkPv, self.piv_toeWave)


    def rigFootAttrs (self, ctrl):

        # TODO: axisize this at some point, including vectors and rotation channels
        pivs = [
                ['heelSwivel', self.piv_heelSwivel, 'ry', -360, 360, (0,0,1), lambda a,b:abs(a[0])<abs(b[0])],
                ['toeSwivel', self.piv_toeSwivel, 'ry', -360, 360, (0,0,1), lambda a,b:abs(a[0])>abs(b[0])],
                ['ballSwivel', self.piv_ballSwivel, 'ry', -360, 360, (0,0,1), lambda a,b:abs(a[0])>abs(b[0])],
                ['heelRoll', self.piv_heelRoll, 'rx', -360, 360, (0,0,-1), lambda a,b:abs(a[1])>abs(b[1])],
                ['toeRoll', self.piv_toeRoll, 'rx', -360, 360, (0,0,-1), lambda a,b:abs(a[1])<abs(b[1])],
                ['ballRoll', self.piv_ballRoll, 'rx', -360, 360, (0,0,1), lambda a,b:abs(a[1])<abs(b[1])],
                ['footRock', self.piv_footInner, 'rz', -360, 0, (0,1,0), lambda a,b:abs(a[0])<abs(b[0])],
                ['footRock', self.piv_footOuter, 'rz', 0, 360, (0,1,0), lambda a,b:abs(a[0])<abs(b[0])],
                ['toeWave', self.piv_toeWave, 'rx', -360, 360, (0,0,1), lambda a,b:abs(a[1])<abs(b[1])],
                ]

        # this section sets up inverse foot rotations, testing movements to ensure proper directions
        # name is the name of the attribute
        # piv is the actual group that attribute will be rotating
        # attr is the channel that rotates (i.e. rx)
        # low and high are the rotation ranges to setKeyframe against (input values)
        # testVec is where, relative to piv that testPiv should be created
        # testFunc takes and tests pre/post rotation worldSpace testPiv positions to evaluate direction
#        print 'setting up inverse foot rotations'
#        print 'calculating piv rotation directions...'
#        print
        for name, piv, attr, low, high, testVec, testFunc, in pivs:
            source = '%s.%s' % (ctrl, name)
            if not cmds.objExists(source):
                cmds.addAttr(ctrl, longName=name, attributeType='float', minValue=-360, maxValue=360, defaultValue=0, keyable=True)
#            print '%s (%s)' % (name, piv)
            # find the attribute to test
            target = '%s.%s' % (piv, attr)
            # create constrained testPiv out from piv by testVec
            testPiv= 'rigfoot_testPiv'
            if cmds.objExists(testPiv):
                cmds.delete(testPiv) # delete any strays
            ob.createPositionGroup(gmath.addVectors(piv, testVec), name=testPiv)
#            print 'created testPiv at %s relative to %s in worldspace' % (testVec, piv)
            cmds.parentConstraint(piv, testPiv, maintainOffset=True)
            # now resolve rotation directions using the testPiv's movements
            oldPos = ob.resolveXYZPosition(testPiv)
#            print 'testPiv old position: %s' % ob.resolveXYZPosition(testPiv)
            cmds.setAttr(target, 1)
#            print 'rotating %s 1 degree' % target
            newPos = ob.resolveXYZPosition(testPiv)
#            print 'testPiv new position: %s' % ob.resolveXYZPosition(testPiv)
            cmds.delete(testPiv)
            mod = 1 if testFunc(oldPos, newPos) else -1
#            print 'setting mod to %d' % mod
            for driverValue, value in (low, mod * low), (high, mod * high):
                cmds.setDrivenKeyframe(
                        target,
                        currentDriver=source,
                        inTangentType='linear',
                        outTangentType='linear',
                        driverValue=driverValue,
                        value=value)
#            print

