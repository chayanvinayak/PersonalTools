import math
import re

try:
    import maya.cmds as cmds
except ImportError:
    print 'WARNING: maya.cmds module not found - some functionality may be broken.'

try:
    import maya.mel as mel
except ImportError:
    print 'WARNING: maya.mel module not found - some functionality may be broken.'

import py
import gmath
import scene
import ob
import ui
import hier

reload(py)
reload(gmath)
reload(scene)
reload(ob)
reload(ui)
reload(hier)


def copyAttrValue (objAttSrc, objAttDest):
    """
    Copies from source to dest.
    Pass in full obj.attr for each.
    Attributes must match in type.
    """
    cmds.setAttr(objAttDest, cmds.getAttr(objAttSrc))

@ob.multiselect
def scalePosition (target=None, scale=1.0):
    """
    Scales the translation values of the given object.
    """
    x, y, z = gmath.scaleVector(cmds.getAttr('%s.translate' % target)[0], scale)
    cmds.setAttr('%s.translate' % target, x, y, z)
    return [x, y, z]

def globalScaleJoints (scale, joints=None):
    if joints is None:
        joints = cmds.ls(type='joint')
    for joint in joints:
        scalePosition(joint, scale)
        cmds.setAttr('%s.radius' % joint, cmds.getAttr('%s.radius' % joint) * scale)

def globalScaleJoints_sel (scale):
    globalScaleJoints(scale, cmds.ls(selection=True))

def getWorldDistance (a, b):
    a = ob.resolveXYZPosition(a)
    b = ob.resolveXYZPosition(b)
    return vectorDistance(a, b)

def createKneeOrElbowAlignmentCurve (hipOrShoulder, kneeOrElbow, ankleOrWrist):
    "draws a linear, 2-pt curve through the points equidistant from hip/shoulder and ankle/wrist upon which the knee/elbow should sit."

    # get positions of input joints
    hipPos = cmds.xform(hipOrShoulder, query=True, worldSpace=True, translation=True)
    kneePos = cmds.xform(kneeOrElbow, query=True, worldSpace=True, translation=True)
    ankPos = cmds.xform(ankleOrWrist, query=True, worldSpace=True, translation=True)
    # create a joint chain from knee to hip to ankle, then align hip to get its axes in plane with knee and ankle
    kneeJnt = cmds.joint(position=kneePos)
    hipJnt = cmds.joint(position=hipPos)
    ankJnt = cmds.joint(position=ankPos)
    cmds.joint(hipJnt, edit=True, zeroScaleOrient=True, orientJoint='xyz')
    # get x position of new joint at position of ankle joint and halve it to find midpoint between hip/shoulder and ankle/wrist
    ankX = cmds.getAttr('%s.tx' % ankJnt)
    cmds.setAttr('%s.tx' % ankJnt, ankX / 2.0)
    # move joint now at halfway point between hip/shoulder and ankle/wrist back and forth to find guide curve endpoints
    cmds.setAttr('%s.ty' % ankJnt, ankX / 2.0)
    pointA = cmds.xform(ankJnt, query=True, worldSpace=True, translation=True)
    cmds.setAttr('%s.ty' % ankJnt, ankX / -2.0)
    pointB = cmds.xform(ankJnt, query=True, worldSpace=True, translation=True)
    # create guide curve between found points
    cmds.curve(name='guideCurve1', degree=1, point=(pointA, pointB), k=(0, 1))
    # cleanup junk
    cmds.delete(kneeJnt)

def createDistScaler (posA, posB, distName=None, muldivName=None, toScale=None):
    "creates distance and multiplyDivide nodes between specified XYZ points (tuples) and hooks them to specified scale channel."

    # toScale must be the full name of the channel(s) to scale (e.g. 'thing.sx', 'thing.scaleY', or 'thing.s')
    # scaler dict):
    #   INCOMING:
    #   scaleObject - the object that will be scaled, if any
    #   posAObject - the object that makes up the start of the distance, if any (call may have only provided a point in 3-space)
    #   posBObject - the object that makes up the end of the distance, if any (call may have only provided a point in 3-space)
    #   GENERATES:
    #   dist - the distance node that spans from posA to posB
    #   startLoc - start position locator created by call to distance node
    #   endLoc - end position locator created by call to distance node
    #   muldiv - multiplyDivide node that the distance node patches through for scaling

    scaler = {}
    scaler['scaleObject'] = toScale
    if cmds.objExists(posA):
        posA = cmds.xform(posA, query=True, worldSpace=True, translation=True)
        scaler['posAObject'] = posA
    if cmds.objExists(posB):
        posB = cmds.xform(posB, query=True, worldSpace=True, translation=True)
        scaler['posBObject'] = posB
    if distName is None:
        distName = 'dist'
    if muldivName is None:
        muldivName = 'muldiv'
    dist = cmds.distanceDimension(startPoint=(1000000,0,0), endPoint=(2000000,0,0))
    dist = cmds.rename(cmds.listRelatives(dist, parent=True)[0], distName)
    scaler['dist'] = dist
    print 'created distance node: %s' % dist
    scaler['startLoc'] = cmds.rename(cmds.listConnections('%s.startPoint' % dist)[0], 'loc_%s_start' % scaler['dist'])
    scaler['endLoc'] = cmds.rename(cmds.listConnections('%s.endPoint' % dist)[0], 'loc_%s_end' % scaler['dist'])
    ob.setWSPos(scaler['startLoc'], posA)
    ob.setWSPos(scaler['endLoc'], posB)
    muldiv = cmds.createNode('multiplyDivide', name=muldivName)
    scaler['muldiv'] = muldiv
    print 'created multiplyDivide node: %s' % muldiv
    cmds.setAttr('%s.input2X' % muldiv, cmds.getAttr('%s.distance' % dist))
    cmds.connectAttr('%s.distance' % dist, '%s.input1X' % muldiv)
    cmds.setAttr('%s.operation' % muldiv, 2) # division
    if toScale is not None:
        cmds.connectAttr('%s.outputX' % muldiv, toScale)
    return scaler

def createDistScaler_ui ():
    win = cmds.window(title="distScale")
    cmds.columnLayout(adjustableColumn=True, columnAttach=('both', 0))
    source = ui.tfbg_selGrab('Start', labelWidth=80)
    dest = ui.tfbg_selGrab('End', labelWidth=80)
    scale = ui.tfbg_selGrab('To Scale', labelWidth=80)
    opmen = cmds.optionMenu(label='Scale Channel')
    cmds.menuItem(label='scaleX')
    cmds.menuItem(label='scaleY')
    cmds.menuItem(label='scaleZ')
    cmds.menuItem(label='scale')
    distn = cmds.textFieldGrp(label='Dist Name', columnWidth=(1, 80), adjustableColumn=2)
    muldn = cmds.textFieldGrp(label='MulDiv Name', columnWidth=(1, 80), adjustableColumn=2)
    btn = cmds.button(label='Add Scaling')
    def distScalerGo (crap, source=source, dest=dest, distn=distn, muldn=muldn, scale=scale):
        source = ui.tfbg_getText(source)
        dest = ui.tfbg_getText(dest)
        toscale = ui.tfbg_getText(scale)
        scale = '%s.%s' % (toscale, cmds.optionMenu(opmen, query=True, value=True))
        distn = cmds.textFieldGrp(distn, query=True, text=True)
        if distn == '':
            distn = None
        muldn = cmds.textFieldGrp(muldn, query=True, text=True)
        if muldn == '':
            muldn = None
        createDistScaler(source, dest, distn, muldn, scale)
    cmds.button(btn, edit=True, command=distScalerGo)
    cmds.setParent('..')
    cmds.window(win, edit=True, widthHeight=(218, 190))
    cmds.showWindow(win)

def avatar_generateIKArmPackage (side='left', jointType='jnt'):
    left = '_l_'
    right = '_r_'
    pack = {}

    if side in ('l', 'L', 'left', 'Left'):
        side = left
    if side in ('r', 'R', 'right', 'Right'):
        side = right
    if not jointType in ('jnt', 'ikj', 'fkj'):
        return

    pack['shoulderJointName'] = '%s%sshoulder' % (jointType, '%s')
    pack['elbowJointName'] = '%s%selbow' % (jointType, '%s')
    pack['wristJointName'] = '%s%swrist' % (jointType, '%s')
    pack['wristIKJointName'] = '%s%swristIK' % (jointType, '%s')
    pack['ikName'] = 'ik%sarm'
    pack['wristIKName'] = 'ik%swristIK'
    pack['ikDistScalerName'] = 'dist%sarmScaler'
    pack['muldivName'] = 'muldiv%sarmScaler'
    pack['wristCtrlInternalName'] = 'ctrl%swrist_internal'
    pack['poleVectorCtrlInternalName'] = 'ctrl%spv_arm_internal'
    pack['wristIKPivName'] = 'piv%swristIK'
    pack['lowerArmScaleDistName'] = 'dist%sscaledLowerArm'
    pack['upperArmScaleDistName'] = 'dist%sscaledUpperArm'
    pack['lowerArmScaleMuldivName'] = 'muldiv%sscaledLowerArm'
    pack['upperArmScaleMuldivName'] = 'muldiv%sscaledUpperArm'

    for i in pack.keys():
        pack[i] = pack[i] % side

    return pack

def avatar_populateIKArmPackageLayoutJoints (pack, shoulder, elbow, wrist):
    "edits passed-in arm package in-place to tell it which layout objects to use for shoulder, elbow, and wrist."

    pack['shoulderLayoutObject'] = shoulder
    pack['elbowLayoutObject'] = elbow
    pack['wristLayoutObject'] = wrist

def avatar_createIKArmJoints (armPackage):
    "accepts arm package, creates arm bones based on layout objects, modifies arm package in-place."

    # armPackage (dict):
    #   REQUIRES:
    #   shoulderLayoutObject - layout object that resides at position final shoulder should occupy
    #   elbowLayoutObject - layout object that resides at position final elbow should occupy
    #   wristLayoutObject - layout object that resides at position final wrist should occupy
    #   shoulderJointName - expected full name of shoulder joint
    #   elbowJointName - expected full name of elbow joint
    #   wristJointName - expected full name of wrist joint
    #   GENERATES:
    #   shoulderJnt - actual generated shoulder joint
    #   elbowJnt - actual generated elbow joint
    #   wristJnt - actual generated wrist joint

    ap = armPackage # for brevity

    # joint position acquisition
    ap['shoulderPos'] = ob.getWSPos(ap['shoulderLayoutObject'])
    ap['elbowPos'] = ob.getWSPos(ap['elbowLayoutObject'])
    ap['wristPos'] = ob.getWSPos(ap['wristLayoutObject'])

    # bone creation
    sacrificialWristJnt = cmds.joint(position=ap['wristPos'])

    ap['shoulderJnt'] = cmds.joint(position=ap['shoulderPos'], name=ap['shoulderJointName'])

    ap['elbowJnt'] = cmds.joint(position=ap['elbowPos'], name=ap['elbowJointName'])
    cmds.joint(ap['shoulderJnt'], edit=True, zeroScaleOrient=True, orientJoint='xyz')

    ap['wristJnt'] = cmds.joint(position=ap['wristPos'], name=ap['wristJointName'])
    cmds.joint(ap['elbowJnt'], edit=True, zeroScaleOrient=True, orientJoint='xyz')

    cmds.parent(ap['shoulderJnt'], world=True)
    cmds.delete(sacrificialWristJnt)

def avatar_rigIKArm (armPackage):
    "pass in an armPackage containing existing shoulder, elbow, and wrist joints."

    # armPackage (dict):
    #   REQUIRES:
    #   shoulderJnt - actual shoulder joint
    #   elbowJnt - actual elbow joint
    #   wristJnt - actual wrist joint
    #   wristIKJointName - expected full name of wrist IK joint
    #   ikName - expected full name of main arm ikHandle
    #   wristIKName - expected full name of wrist ikHandle
    #   ikDistScalerName - name of distance node for IK arm scaling
    #   muldivName - name of multiplyDivide node that distance node for IK arm scaling feeds into for scaling object with distance
    #   wristCtrlInternalName - name of internal control that moves IK arm around and controls wrist rotation and which real ctrl will move
    #   poleVectorCtrlInternalName - name of internal control that acts as pole vector for the arm IK and which real ctrl will move
    #   wristIKPivName - name of empty group used as lock-to point for wristIK so wristCtrlInternal can move it through a constraint
    #   lowerArmScaleDistName - name of dist node to track length of lower arm
    #   upperArmScaleDistName - name of dist node to track length of upper arm
    #   lowerArmScaleMuldivName - name of muldiv node to track length of lower arm
    #   upperArmScaleMuldiv Name- name of muldiv node to track length of upper arm
    #   GENERATES:
    #   ikHandle - actual generated arm ikHandle
    #   ikHandleWrist - actual generated wrist ikHandle
    #   pvLayoutObject - layout object that resides at the position of the final arm IK pole vector
    #   armScaleDist - dist node package to track distance between shoulder and wrist
    #   wristCtrlInternal - internal control (group) which drives things, and which visible control will later drive
    #   poleVectorCtrlInternal - internal control that acts as pole vector for the arm IK and which real ctrl will move
    #   upperArmScaleDist - dist node package to track length of upper arm
    #   lowerArmScaleDist - dist node package to track length of lower arm
    #   upperArmScaleLowerLimitAddSub - plusMinusAverage node to subtract lower arm distance from total arm distance
    #   upperArmScaleLowerLimitMuldiv - multiplyDivide node to divide minimum length of lower arm original length to convert to scale factor
    #   upperArmScaleLowerLimitCond - condition node to limit scaling of upper arm joint if lower arm joint can no longer reach wrist

    ap = armPackage # for brevity

    # wrist IK joint - needed as scaling IK forearm tweaks even constrained wrist rotation, but an IK'd wrist joint can overcome this
    cmds.select(clear=True) # unselect to ensure wristIKJnt is created without modifying the wristJnt
    ap['wristIKJnt'] = cmds.joint(position=gmath.addVectors(ap['wristPos'], gmath.scaleVector((0, -vectorDistance(ap['elbowPos'], ap['wristPos']), 0), .25)), name=ap['wristIKJointName'])
    cmds.parent(ap['wristIKJnt'], ap['wristJnt'])
#    cmds.joint(wristJnt, edit=True, zeroScaleOrient=True, orientJoint='xyz')

    # IK creation
    ap['ikHandle'] = cmds.ikHandle(startJoint=ap['shoulderJnt'], endEffector=ap['wristJnt'], name=ap['ikName'], solver='ikRPsolver')
    ap['ikHandleWrist'] = cmds.ikHandle(startJoint=ap['wristJnt'], endEffector=ap['wristIKJnt'], name=ap['wristIKName'], solver='ikRPsolver')

    # PV creation
    ap['pvLayoutObject'] = getLimbPoleVectorCtrlPosition(ap['shoulderJnt'], ap['elbowJnt'], ap['wristJnt'], 0.5)

    # HACK to remove layout locators for now (eventually part of the layout procedure) as otherwise gluttonous distance node absorbs them
    cmds.delete(ap['shoulderLayoutObject'], ap['elbowLayoutObject'], ap['wristLayoutObject'])

    # add distance node to shoulder->wrist for scaling stuff
    ap['armScaleDist'] = createDistScaler(ap['shoulderJnt'], ap['wristJnt'], ap['ikDistScalerName'], ap['muldivName'])
    cmds.pointConstraint(ap['shoulderJnt'], ap['armScaleDist']['startLoc'])
    cmds.pointConstraint(ap['wristJnt'], ap['armScaleDist']['endLoc'])

    # create control groups (actual controls will be constrained to these later - this method allows for easy controls swapping)
    ap['wristCtrlInternal'] = ob.groupAtTransform(ap['wristJnt'], ap['wristCtrlInternalName'])

    ap['poleVectorCtrlInternal'] = ob.groupAtTransform(ap['pvLayoutObject'], ap['poleVectorCtrlInternalName'])
    cmds.delete(ap['pvLayoutObject'])

    ap['wristIKPiv'] = ob.groupAtTransform(ap['wristIKJnt'], ap['wristIKPivName'])

# SADLY, all of the below commented-out code creates a cycle-check error, and it would appear there's no way around it :(
#    # constrain IKs to internal controls
#    cmds.pointConstraint(ap['wristCtrlInternal'], ap['ikHandle'][0])
#    cmds.poleVectorConstraint(ap['poleVectorCtrlInternal'], ap['ikHandle'][0])
#    cmds.parentConstraint(ap['wristCtrlInternal'], ap['wristIKPiv'], maintainOffset=True)
#    cmds.pointConstraint(ap['wristIKPiv'], ap['ikHandleWrist'][0])
#
#    # create distance nodes on upper and lower arms, separately
#    ap['upperArmScaleDist'] = createDistScaler(ap['shoulderJnt'], ap['elbowJnt'], ap['upperArmScaleDistName'], ap['upperArmScaleMuldivName'])
#    ap['lowerArmScaleDist'] = createDistScaler(ap['elbowJnt'], ap['wristJnt'], ap['lowerArmScaleDistName'], ap['lowerArmScaleMuldivName'])
#    cmds.pointConstraint(ap['shoulderJnt'], ap['upperArmScaleDist']['startLoc'])
#    cmds.pointConstraint(ap['elbowJnt'], ap['upperArmScaleDist']['endLoc'])
#    cmds.pointConstraint(ap['elbowJnt'], ap['lowerArmScaleDist']['startLoc'])
#    cmds.pointConstraint(ap['wristJnt'], ap['lowerArmScaleDist']['endLoc'])
#
#    # add plusMinusAverage node to subtract scaled upper arm length from full arm length to get minimum allowable lower arm length in units
#    ap['upperArmScaleLowerLimitAddSub'] = cmds.createNode('plusMinusAverage') # TODO - needs a name
#    cmds.setAttr('%s.operation' % ap['upperArmScaleLowerLimitAddSub'], 2) # subtraction
#    cmds.connectAttr('%s.distance' % ap['armScaleDist']['dist'], '%s.input1D[0]' % ap['upperArmScaleLowerLimitAddSub'])
#    cmds.connectAttr('%s.distance' % ap['lowerArmScaleDist']['dist'], '%s.input1D[1]' % ap['upperArmScaleLowerLimitAddSub'])
#
#    # add multiplyDivide node to divide output of plusMinusAverage above by original length to get minimum allowable scale (instead of units)
#    ap['upperArmScaleLowerLimitMuldiv'] = cmds.createNode('multiplyDivide') # TODO - needs a name
#    cmds.setAttr('%s.operation' % ap['upperArmScaleLowerLimitMuldiv'], 2) # division
#    cmds.connectAttr('%s.output1D' % ap['upperArmScaleLowerLimitAddSub'], '%s.input1X' % ap['upperArmScaleLowerLimitMuldiv'])
#    cmds.setAttr('%s.input2X' % ap['upperArmScaleLowerLimitMuldiv'], cmds.getAttr('%s.distance' % ap['lowerArmScaleDist']['dist']))
#
#    # add attributes to wrist internal control to drive stretching of upper and lower arms
#    cmds.addAttr(ap['wristCtrlInternal'], longName='upperArmStretch', defaultValue=1.0, keyable=True)
#
#    # because we can't connect directly to scale limits, we need a condition to act as diplomat
#    ap['upperArmScaleLowerLimitCond'] = cmds.createNode('condition')
#    cmds.setAttr('%s.operation' % ap['upperArmScaleLowerLimitCond'], 5) # less than
#    cmds.connectAttr('%s.upperArmStretch' % ap['wristCtrlInternal'], '%s.firstTerm' % ap['upperArmScaleLowerLimitCond'])
#    cmds.connectAttr('%s.outputX' % ap['upperArmScaleLowerLimitMuldiv'], '%s.secondTerm' % ap['upperArmScaleLowerLimitCond'])
#    cmds.connectAttr('%s.outputX' % ap['upperArmScaleLowerLimitMuldiv'], '%s.colorIfTrueR' % ap['upperArmScaleLowerLimitCond'])
#    cmds.connectAttr('%s.upperArmStretch' % ap['wristCtrlInternal'], '%s.colorIfFalseR' % ap['upperArmScaleLowerLimitCond'])
#
# this is the line that creates the dreaded cycle that renders the above commented chunk inoperable:
#    cmds.connectAttr('%s.outColorR' % ap['upperArmScaleLowerLimitCond'], '%s.scaleX' % ap['shoulderJnt'])



class Point (object):
    "Creates an XYZ point in memory with no visual or manually manipulatable element."

    def __init__ (self, position=None):
        self.setPosition(position)

    def getPosition (self):
        return self.position

    def setPosition (self, position=None):
        "Pass in an iterable of 3 numbers for X, Y, and Z positions, or a node from which to derive them in worldspace."
        self.position = ob.resolveXYZPosition(position)


class ManipPoint (Point):
    "Extends Point with the ability to show a manipulatable locator in Maya."

    ID = {} # necessary for the createManipWatcher method to function

    def __init__ (self, position=None, name=None, showManip=True, scale=1, callback=None):
        self.name = name
        self.manip = None
        self.scale = scale
        self.callback = callback # called when setManipFromPosition is called, passes instance via self
        super(ManipPoint, self).__init__(position)
        if showManip:
            self.showManip()

    def manipExists (self):
        if self.manip:
            if cmds.objExists(self.manip):
                return True
        return False

    def createManipWatcher (self):
        "This bonko-bananabeans method creates a MEL scriptJob which keeps the instance position in sync with the Maya spaceLocator."
        if self.manipExists():
            thisModule = __name__
            thisClass = self.__class__.__name__
            selfID = str(id(self)) # ints were failing in Maya until I stringified the id for the later dictionary lookup
            ManipPoint.ID[selfID] = self
            melCmd = "python(\\\"%s.%s.ID['%s'].setPositionFromManip()\\\");" % (thisModule, thisClass, selfID)
            mel.eval('scriptJob -compressUndo 1 -attributeChange "%s.translate" "%s"' % (self.manip, melCmd))
            mel.eval('python("import %s")' % thisModule) # ensure this module is loaded in preparation for the following callback

    def showManip (self):
        "Shows a Maya spaceLocator in Maya, through which a user can manipulate the internal position of the ManipPoint."
        if not self.manipExists():
            self.manip = ob.locator(self.name, self.position, self.scale)
            self.createManipWatcher()

    def hideManip (self):
        "Hides the manipulatable Maya spaceLocator."
        if self.manip:
            if cmds.objExists(self.manip):
                cmds.delete(self.manip)
                self.manip = None

    def refreshManip (self):
        "Moves Maya spaceLocator to stored position, creating it first if it does not exist."
        self.showManip()
        self.setManipFromPosition()

    def setPositionFromManip (self):
        "Stores the XYZ values gathered from the Maya spaceLocator, if it exists."
        if self.manipExists():
            self.setPosition(ob.getWSPos(self.manip))
            print self.getPosition()
        if self.callback:
            self.callback(self)

    def setManipFromPosition (self):
        "Moves Maya spaceLocator to stored position, if it exists."
        if self.manipExists():
            ob.setWSPos(self.manip, self.getPosition())

    def setPosition (self, position=None):
        "Stores specified position, and updates position of Maya spaceLocator to match, if it exists."
        super(ManipPoint, self).setPosition(position)
        self.refreshManip()

    def isOnLeft (self):
        return scene.isOnLeft(self.getPosition())

    def setToLeftSide (self):
        pos = self.getPosition()
        self.setPosition((abs(pos[0]), pos[1], pos[2]))

    def setToRightSide (self):
        pos = self.getPosition()
        self.setPosition((-abs(pos[0]), pos[1], pos[2]))

    def toggleSide (self):
        if self.isOnLeft():
            self.setToRightSide()
        else:
            self.setToLeftSide()

    def convertToLocator (self):
        self.hideManip()
        loc = ob.locator(name=self.name, position=self.position, scale=self.scale)
        return loc


class Joint (object):
    "Holds information necessary to properly create a joint, including alignment info - also comes with layout ability."

    def __init__ (self,
            name=None,
            position=None,
            preAligner=None,
            postAligner=None,
            preAlignerOffset=None,
            postAlignerOffset=None,
            manipScale=1.0,
            layout=True
            ):
        "Pre/post aligners: joints created for orientation purposes (then deleted) around the joint - offsets: relative to these."
        self.setPosition(position)
        self.setPreAligner(preAligner)
        self.setPostAligner(postAligner)
        self.setPreAlignerOffset(preAlignerOffset)
        self.setPostAlignerOffset(postAlignerOffset)
        self.manipScale = manipScale
        self.layout = layout == True
        self.setName(name)
        self.joint = None
        if self.layout:
            if name:
                self.manip = ManipPoint(position, 'layout_%s' % name, scale=manipScale)
            else:
                self.manip = ManipPoint(position, scale=manipScale)
        else:
            self.createJoint()

    def setName (self, name=None):
        "This name only really matters during joint layout - higher logical systems will rename it as needed later."
        self.name = name

    def setPosition (self, position=None):
        "Set position from node (or tuple of 3 numbers) where target joint should be created."
        self.position = ob.resolveXYZPosition(position)

    def setPreAligner (self, preAligner=None):
        "Set position from node (or tuple of 3 numbers) where auto-alignment joint parent of target joint should be created."
        self.preAligner = ob.resolveXYZPosition(preAligner)

    def setPostAligner (self, postAligner=None):
        "Set position from node (or tuple of 3 numbers) where auto-alignment joint child of target joint should be created."
        self.postAligner = ob.resolveXYZPosition(postAligner)

    def setPreAlignerOffset (self, preAlignerOffset=None):
        "Set offset from node (or tuple of 3 numbers) of how much to offset preAligner from specified node or position."
        self.preAlignerOffset = ob.resolveXYZPosition(preAlignerOffset)
        self.preAligner = gmath.addVectors(self.preAligner, self.preAlignerOffset)

    def setPostAlignerOffset (self, postAlignerOffset=None):
        "Set offset from node (or tuple of 3 numbers) of how much to offset postAligner from specified node or position."
        self.postAlignerOffset = ob.resolveXYZPosition(postAlignerOffset)
        self.postAligner = gmath.addVectors(self.postAligner, self.postAlignerOffset)

    def convertManipToJoint (self):
        # TODO: What is this I don't even?
        self.position = self.manip.getPosition()
        self.manip.hideManip()

    def deleteJoint (self):
        "removes target joint from any parenting and deletes it - useful for going back to placement mode."
        if cmds.objExists(self.joint):
            kids = cmds.listRelatives(self.joint, children=True, type='transform')
            parent = cmds.listRelatives(self.joint, parent=True)
            if kids != None:
                if len(kids) > 0:
                    for kid in kids:
                        if parent is None:
                            cmds.parent(kid, world=True)
                        else:
                            cmds.parent(kid, parent)
            cmds.delete(self.joint)
            self.joint = None

    def createJoint (self):
        "create joint based on the position and alignment data."
        if self.layout:
            self.convertManipToJoint()
        a = self.preAligner
        c = self.postAligner
        cmds.select(clear=True)
        aj = cmds.joint(position=a)
        if self.name:
            bj = cmds.joint(name=self.name, position=self.position)
        else:
            bj = cmds.joint(position=self.position)
        cmds.joint(aj, edit=True, zeroScaleOrient=True, orientJoint='xyz')
        cj = cmds.joint(position=c)
        cmds.joint(bj, edit=True, zeroScaleOrient=True, orientJoint='xyz')
        cmds.delete(cj)
        bj = cmds.parent(bj, world=True)
        cmds.delete(aj)
        self.joint = bj[0]



def duplicateJointInWorld (joint, name=None):
    pos = ob.getWSPos(joint)
    ori = cmds.xform(joint, query=True, worldSpace=True, rotation=True)
    cmds.select(clear=True)
    if name == None:
        newJoint = cmds.joint()
    else:
        newJoint = cmds.joint(name=name)
    ob.setWSPos(newJoint, pos)
    x, y, z = ori
    cmds.setAttr('%s.jointOrient' % newJoint, x, y, z)
    return newJoint


def RigIKFKArmOrLeg (shoulderOrHipJoint, elbowOrKneeJoint, wristOrAnkleJoint, ballJoint=None, toeJoint=None):
    "Pass in shoulder, elbow, wrist to rig arm, or hip, knee, ankle, ball, toe to rig leg."

    # TODO: convert to class and store info?
    parent = cmds.listRelatives(shoulderOrHipJoint, parent=True)[0]
    if not ob.isJoint(shoulderOrHipJoint):
        return
    if not ob.isJoint(elbowOrKneeJoint):
        return
    if not ob.isJoint(wristOrAnkleJoint):
        return
    if ballJoint and toeJoint:
        if not ob.isJoint(ballJoint):
            return
        if not ob.isJoint(toeJoint):
            return

    # create IK joints
    ikjShoulderOrHip = duplicateJointInWorld(shoulderOrHipJoint, name=shoulderOrHipJoint.replace('def', 'ikj'))
    ikjElbowOrKnee = duplicateJointInWorld(elbowOrKneeJoint, name=elbowOrKneeJoint.replace('def', 'ikj'))
    ikjWristOrAnkle = duplicateJointInWorld(wristOrAnkleJoint, name=wristOrAnkleJoint.replace('def', 'ikj'))
    if ballJoint and toeJoint:
        ikjBall = duplicateJointInWorld(ballJoint, name=ballJoint.replace('def', 'ikj'))
        ikjToe = duplicateJointInWorld(toeJoint, name=toeJoint.replace('def', 'ikj'))
        ikjToe = cmds.parent(ikjToe, ikjBall)[0]
        ikjBall = cmds.parent(ikjBall, ikjWristOrAnkle)[0]
    ikjWristOrAnkle = cmds.parent(ikjWristOrAnkle, ikjElbowOrKnee)[0]
    ikjElbowOrKnee = cmds.parent(ikjElbowOrKnee, ikjShoulderOrHip)[0]

    # create IK handle for IK joints
    toreplace = 'shoulder' if ballJoint and toeJoint else 'hip'
    replacer = 'arm' if ballJoint and toeJoint else 'leg'
    ik = cmds.ikHandle(startJoint=ikjShoulderOrHip, endEffector=ikjWristOrAnkle, name=shoulderOrHipJoint.replace('def', 'ik').replace(toreplace, replacer), solver='ikRPsolver')[0]

    # create FK joints
    fkjShoulderOrHip = duplicateJointInWorld(shoulderOrHipJoint, name=shoulderOrHipJoint.replace('def', 'fkj'))
    fkjElbowOrKnee = duplicateJointInWorld(elbowOrKneeJoint, name=elbowOrKneeJoint.replace('def', 'fkj'))
    fkjWristOrAnkle = duplicateJointInWorld(wristOrAnkleJoint, name=wristOrAnkleJoint.replace('def', 'fkj'))
    if ballJoint and toeJoint:
        fkjBall = duplicateJointInWorld(ballJoint, name=ballJoint.replace('def', 'fkj'))
        fkjToe = duplicateJointInWorld(toeJoint, name=toeJoint.replace('def', 'fkj'))
        fkjToe = cmds.parent(fkjToe, fkjBall)[0]
        fkjBall = cmds.parent(fkjBall, fkjWristOrAnkle)[0]
    fkjWristOrAnkle = cmds.parent(fkjWristOrAnkle, fkjElbowOrKnee)[0]
    fkjElbowOrKnee = cmds.parent(fkjElbowOrKnee, fkjShoulderOrHip)[0]

    # constrain def joints to ikj/fkj joints and set up channel to slide between them on each def joint
    parconShoulderOrHip = cmds.parentConstraint(ikjShoulderOrHip, fkjShoulderOrHip, shoulderOrHipJoint)[0]
    fkjWeight, ikjWeight = cmds.parentConstraint(parconShoulderOrHip, query=True, weightAliasList=True)
    cmds.addAttr(shoulderOrHipJoint, longName='ikFk', keyable=True, minValue=0, maxValue=1)
    cmds.setDrivenKeyframe('%s.%s' % (parconShoulderOrHip, ikjWeight), value=1, currentDriver='%s.ikFk' % shoulderOrHipJoint, driverValue=0)
    cmds.setDrivenKeyframe('%s.%s' % (parconShoulderOrHip, ikjWeight), value=0, currentDriver='%s.ikFk' % shoulderOrHipJoint, driverValue=1)
    cmds.setDrivenKeyframe('%s.%s' % (parconShoulderOrHip, fkjWeight), value=1, currentDriver='%s.ikFk' % shoulderOrHipJoint, driverValue=1)
    cmds.setDrivenKeyframe('%s.%s' % (parconShoulderOrHip, fkjWeight), value=0, currentDriver='%s.ikFk' % shoulderOrHipJoint, driverValue=0)

    parconElbowOrKnee = cmds.parentConstraint(ikjElbowOrKnee, fkjElbowOrKnee, elbowOrKneeJoint)[0]
    fkjWeight, ikjWeight = cmds.parentConstraint(parconElbowOrKnee, query=True, weightAliasList=True)
    cmds.addAttr(elbowOrKneeJoint, longName='ikFk', keyable=True, minValue=0, maxValue=1)
    cmds.setDrivenKeyframe('%s.%s' % (parconElbowOrKnee, ikjWeight), value=1, currentDriver='%s.ikFk' % elbowOrKneeJoint, driverValue=0)
    cmds.setDrivenKeyframe('%s.%s' % (parconElbowOrKnee, ikjWeight), value=0, currentDriver='%s.ikFk' % elbowOrKneeJoint, driverValue=1)
    cmds.setDrivenKeyframe('%s.%s' % (parconElbowOrKnee, fkjWeight), value=1, currentDriver='%s.ikFk' % elbowOrKneeJoint, driverValue=1)
    cmds.setDrivenKeyframe('%s.%s' % (parconElbowOrKnee, fkjWeight), value=0, currentDriver='%s.ikFk' % elbowOrKneeJoint, driverValue=0)

    parconWristOrAnkle = cmds.parentConstraint(ikjWristOrAnkle, fkjWristOrAnkle, wristOrAnkleJoint)[0]
    fkjWeight, ikjWeight = cmds.parentConstraint(parconWristOrAnkle, query=True, weightAliasList=True)
    cmds.addAttr(wristOrAnkleJoint, longName='ikFk', keyable=True, minValue=0, maxValue=1)
    cmds.setDrivenKeyframe('%s.%s' % (parconWristOrAnkle, ikjWeight), value=1, currentDriver='%s.ikFk' % wristOrAnkleJoint, driverValue=0)
    cmds.setDrivenKeyframe('%s.%s' % (parconWristOrAnkle, ikjWeight), value=0, currentDriver='%s.ikFk' % wristOrAnkleJoint, driverValue=1)
    cmds.setDrivenKeyframe('%s.%s' % (parconWristOrAnkle, fkjWeight), value=1, currentDriver='%s.ikFk' % wristOrAnkleJoint, driverValue=1)
    cmds.setDrivenKeyframe('%s.%s' % (parconWristOrAnkle, fkjWeight), value=0, currentDriver='%s.ikFk' % wristOrAnkleJoint, driverValue=0)

    if ballJoint and toeJoint:

        parconBall = cmds.parentConstraint(ikjBall, fkjBall, ballJoint)[0]
        fkjWeight, ikjWeight = cmds.parentConstraint(parconBall, query=True, weightAliasList=True)
        cmds.addAttr(ballJoint, longName='ikFk', keyable=True, minValue=0, maxValue=1)
        cmds.setDrivenKeyframe('%s.%s' % (parconBall, ikjWeight), value=1, currentDriver='%s.ikFk' % ballJoint, driverValue=0)
        cmds.setDrivenKeyframe('%s.%s' % (parconBall, ikjWeight), value=0, currentDriver='%s.ikFk' % ballJoint, driverValue=1)
        cmds.setDrivenKeyframe('%s.%s' % (parconBall, fkjWeight), value=1, currentDriver='%s.ikFk' % ballJoint, driverValue=1)
        cmds.setDrivenKeyframe('%s.%s' % (parconBall, fkjWeight), value=0, currentDriver='%s.ikFk' % ballJoint, driverValue=0)

        parconToe = cmds.parentConstraint(ikjToe, fkjToe, toeJoint)[0]
        fkjWeight, ikjWeight = cmds.parentConstraint(parconToe, query=True, weightAliasList=True)
        cmds.addAttr(toeJoint, longName='ikFk', keyable=True, minValue=0, maxValue=1)
        cmds.setDrivenKeyframe('%s.%s' % (parconToe, ikjWeight), value=1, currentDriver='%s.ikFk' % toeJoint, driverValue=0)
        cmds.setDrivenKeyframe('%s.%s' % (parconToe, ikjWeight), value=0, currentDriver='%s.ikFk' % toeJoint, driverValue=1)
        cmds.setDrivenKeyframe('%s.%s' % (parconToe, fkjWeight), value=1, currentDriver='%s.ikFk' % toeJoint, driverValue=1)
        cmds.setDrivenKeyframe('%s.%s' % (parconToe, fkjWeight), value=0, currentDriver='%s.ikFk' % toeJoint, driverValue=0)

    # parent ikj/fkj joints to def joints parent
    cmds.parent(ikjShoulderOrHip, parent)
    cmds.parent(fkjShoulderOrHip, parent)

    # create pole vector control group and constrain IK to it
    pvLoc = ob.resolveXYZPosition(polevec.getLimbPoleVectorCtrlPosition(ikjShoulderOrHip, ikjElbowOrKnee, ikjWristOrAnkle))
    grp = cmds.group(empty=True, name=ik.replace('ik', 'pv') + '_internal')
    ob.matchWSPos(grp, pvLoc)
    cmds.poleVectorConstraint(grp, ik)


def convertToVerts (objects):
    "Accepts a list of objects and/or components and returns a filtered list of only polygon vertices, if any."

    try:
        return cmds.filterExpand(objects, expand=True, selectionMask=31)
    except TypeError:
        print 'rig.convertToVerts: TypeError: please pass in valid, existing Maya objects to filter'

def convertToVerts_sel ():
    "Runs convertToVerts on current selection list."

    return convertToVerts(cmds.ls(selection=True))



def RigIKFKSpine (spineDefJoints, numIKCtrls=4):
    "Adds IK spline ability to an existing set of FK spinal column joints. Pass in a list of spine joint names with hierarchy top joint first."

    scene.selectTool('select')
    # duplicate spine joints to IK and FK versions and store in lists
    spineJoints = []
    fkjSpineJoints = []
    iksSpineJoints = []
    ikjSpineJoints = []
    for joint in spineDefJoints:
        spineJoints.append(joint)
        fkjSpineJoints.append(duplicateJointInWorld(joint, name=joint.replace('def', 'fkj'))) # controlled by FK controls
        iksSpineJoints.append(duplicateJointInWorld(joint, name=joint.replace('def', 'iks'))) # controlled by IK spline
        ikjSpineJoints.append(duplicateJointInWorld(joint, name=joint.replace('def', 'ikj'))) # controlled by iks joints and IK controls
    fkjSpineJoints = chainJoints(reversed(fkjSpineJoints))
    iksSpineJoints = chainJoints(reversed(iksSpineJoints))
    ikjSpineJoints = chainJoints(reversed(ikjSpineJoints))

    # make IK spline on the new iks spine joints
    ikHandle, endEffector, curve = cmds.ikHandle(startJoint=iksSpineJoints[0], endEffector=iksSpineJoints[-1], solver='ikSplineSolver', createCurve=True, simplifyCurve=True, rootOnCurve=True, twistType='linear', parentCurve=True, numSpans=3, rootTwistMode=False)
    ikHandle = cmds.rename(ikHandle, 'iks_spine')
    curve = cmds.rename(curve, 'ikc_spine')

    # parentConstraint the spine def joints to the new ikj and fkj joints and add channels to the def joints to control each
    for defj, ikj, fkj in zip(spineJoints, ikjSpineJoints, fkjSpineJoints):
        parcon = cmds.parentConstraint(ikj, fkj, defj)[0]
        fkjWeight, ikjWeight = cmds.parentConstraint(parcon, query=True, weightAliasList=True)
        cmds.addAttr(defj, longName='ikFk', keyable=True, minValue=0, maxValue=1)
        cmds.setDrivenKeyframe('%s.%s' % (parcon, ikjWeight), value=1, currentDriver='%s.ikFk' % defj, driverValue=0)
        cmds.setDrivenKeyframe('%s.%s' % (parcon, ikjWeight), value=0, currentDriver='%s.ikFk' % defj, driverValue=1)
        cmds.setDrivenKeyframe('%s.%s' % (parcon, fkjWeight), value=1, currentDriver='%s.ikFk' % defj, driverValue=1)
        cmds.setDrivenKeyframe('%s.%s' % (parcon, fkjWeight), value=0, currentDriver='%s.ikFk' % defj, driverValue=0)

    # set up for finding the positions along the curve where the new IK controls should go
    basePos = ob.getWSPos(spineJoints[0])
    tipPos = ob.getWSPos(spineJoints[-1])
    baseTipVec = gmath.subtractVectors(tipPos, basePos)
    scaledVec = gmath.scaleVector(baseTipVec, 1.0 / (numIKCtrls - 1))

    # create at the correct locations the internal controls (empty groups) that will control the IK spline curve's CVs
    internalCtrls = []
    for i in range(numIKCtrls):
        vec = gmath.addVectors(basePos, gmath.scaleVector(scaledVec, i))
        grp = ob.groupAtTransform(ob.pointOnCurveAtAxisValue(curve, vec[1], axis='y'), name='intctrl_ikjSpine_%0.2d' % (i + 1))
        internalCtrls.append(grp)

    # cluster the splineIK's curve's CVs so the IK spine controls that were just created will have something to grab onto
    clusters = []
    for cv in cmds.ls('%s.cv[*]' % curve, flatten=True):
        clusters.append(cmds.cluster(cv, relative=True)[1])

    pat_piv_ikSpine = 'piv_ikSpine_%0.2d' # pattern for creating ikSpine cluster control pivot nodes

    # the following 3 blocks constrain the IK spine's splineIK curve's CV clusters to the new IK spine controls

    # constrain first CV cluster
    grp = ob.groupAtTransform(internalCtrls[0], name=pat_piv_ikSpine % (0, ))
    cmds.pointConstraint(internalCtrls[0], grp)
    cmds.pointConstraint(grp, clusters[0])

    # constrain all but first and last CV cluster
    num = 1
    for cluster in clusters[1:-1]:
        origin = cmds.getAttr('%s.origin' % cluster)[0]
        grp = ob.groupAtTransform(origin, name=pat_piv_ikSpine % (num, ))
        closestInternalCtrls = ob.sortByDistance(origin, internalCtrls)
        d0 = gmath.vectorDistance(grp, closestInternalCtrls[0])
        d1 = gmath.vectorDistance(grp, closestInternalCtrls[1])
        cmds.pointConstraint(closestInternalCtrls[0], grp, weight=d1/(d0+d1), maintainOffset=True)
        cmds.pointConstraint(closestInternalCtrls[1], grp, weight=d0/(d0+d1), maintainOffset=True)
        cmds.pointConstraint(grp, cluster)
        num += 1

    # constrain last CV cluster
    grp = ob.groupAtTransform(internalCtrls[-1], name=pat_piv_ikSpine % (len(internalCtrls) - 1, ))
    cmds.pointConstraint(internalCtrls[-1], grp)
    cmds.pointConstraint(grp, clusters[-1])

    # the following block of code adds toggleable stretchiness to the spine

    # create curveInfo node for ikc_spine to enable reading length
    crvinf = cmds.arclen(curve, constructionHistory=True)
    crvinf = cmds.rename(crvinf, 'crvinf_spineCurve')
    # create multiplyDivide node for solving scale factor of spline curve as it changes length
    muldiv = cmds.createNode('multiplyDivide', name='muldiv_spineCurve')
    cmds.setAttr('%s.operation' % muldiv, 2) # division
    # connect up curveInfo and multiplyDivide nodes to solve scale factor of spline curve
    copyAttrValue('%s.arcLength' % crvinf, '%s.input2X' % muldiv)
    cmds.connectAttr('%s.arcLength' % crvinf, '%s.input1X' % muldiv)
    # create attribute for toggling the scaling of joints along spline curve for 'stretchy' spine
    cmds.addAttr(curve, longName='stretchy', keyable=True, attributeType='bool', defaultValue=True)
    # create and hook up condition node to allow for toggling spine stretchiness
    cond = cmds.createNode('condition', name='cond_stretchySpine')
    cmds.connectAttr('%s.%s' % (curve, 'stretchy'), '%s.firstTerm' % (cond, )) # bone scale factor
    cmds.setAttr('%s.secondTerm' % (cond, ), 1) # non-scaled bones
    cmds.connectAttr('%s.outputX' % (muldiv, ), '%s.colorIfTrueR' % (cond, )) # to scale or not conditional
    for joint in iksSpineJoints:
        cmds.connectAttr('%s.outColorR' % (cond, ), '%s.scaleX' % joint) # connect scale factor to each joint

    # create IK handles on ikj joints
    ik_ikjs = []
    for firstJoint, secondJoint in py.tweenPairs(ikjSpineJoints):
        ik = cmds.ikHandle(startJoint=firstJoint, endEffector=secondJoint, name='ik_%s' % firstJoint, solver='ikRPsolver')[0]
        ik_ikjs.append(ik)
        print ik

    # point constrain new IK handles to iks joints
    for ik, (firstJoint, secondJoint) in zip(ik_ikjs, py.tweenPairs(iksSpineJoints)):
        cmds.pointConstraint(secondJoint, ik)

    # tie scale of iks joints to ikj joints directly
    for iks, ikj in zip(iksSpineJoints, ikjSpineJoints):
        cmds.connectAttr('%s.scaleX' % iks, '%s.scaleX' % ikj)

    # TODO: FINISH THIS? We decided to go a different and far simpler route with this, so I'm leaving it for now :)


class CurveControlType (object):
    "Holds properties of a type of curve control for use in generating curve controls of said type."

    def __init__ (self, name='unnamed curve control type', points=None, colorHint=None, numPoints=32, defaultCurve=False):
        self.name = name # name of the style (shape) of this curve - e.g. 'star' or 'hand' or 'circle'
        self.colorHint = colorHint
        self.numPoints = numPoints
        self.curve = None
        if defaultCurve:
            # overrides any passed in points
            self.setDefaultCurvePoints()
        else:
            self.setCurvePoints(points)
        if createCurve:
            self.generateCurve()

    def cleanInputPoints (self, points):
        if points:
            for i in range(len(points)):
                points[i] = ob.resolveXYZPosition(points[i], asTuple=True)
            lastPoint = points[-1]
            while len(points) < self.numPoints:
                points.append(lastPoint)
            while len(points) > self.numPoints:
                points = points[:-1]
        else:
            points = [(0, 0, 0) for i in range(self.numPoints)]
        return points

    def setDefaultCurvePoints (self):
        "Returns a series of XYZ vectors (as tuples) that can be used to evenly space curve edit points along a unit circle."
        self.points = []
        for i in range(self.numPoints):
            theta = (i * 360.0 / (self.numPoints - 1)) * math.pi / 180.0 # subtracting 1 point closes the circle
            self.points.append((math.cos(theta), 0, math.sin(theta)))

    def setCurvePoints (self, points):
        "Pass in a series of positions, either as 3-element lists or tuples, or as Maya nodes from which to derive XYZ positions."
        self.points = self.cleanInputPoints(points)


class CurveControlTypeCollection (object):
    "Holds a collection of CurveControlType instances for use by CurveControl instances in modifying their shape/properties."

    def __init__ (self):
        pass


class CurveControl (CurveControlType):
    "Creates a Maya curve for use as a control in animation rigs, and based on properties from a CurveControlType instance."

    def __init__ (self, createCurve=True):
        super(CurveControl, self).__init__(name='unnamed curve control', points=None, colorHint=None, numPoints=32, defaultCurve=False)

    def createWire (self):
        pass

    def setCurvePoints (self):
        pass

    def generateCurve (self):
        self.curve = cmds.curve(degree=1, point=self.points, knot=range(len(self.points)))
        # TODO: tag curve with some data to help it reconnect with and interact with these Python classes again later, maybe?

    def updateCurve (self):
        if self.curve:
            if self.points:
                shape = cmds.listRelatives(self.curve, shapes=True)[0]
                for i in range(len(self.points)):
                    x, y, z = self.points[i]
                    cmds.setAttr('%s.controlPoints[%d].xValue' % (shape, i), x)
                    cmds.setAttr('%s.controlPoints[%d].yValue' % (shape, i), y)
                    cmds.setAttr('%s.controlPoints[%d].zValue' % (shape, i), z)


'''
I want to work with a Maya curve
I want the curve to be able to connect to a python instance that manages how it looks, is oriented, etc
I want the curve instance to be of a type, such that I can edit my curve, save it back as the type, see all of that type update, etc
I want the types to be part of a collection of curve types so I can get that list, browse it, test out each, save/load all when I load a tool, etc
the biggest problem is that the Maya curve is not natively connected to python in any way, so later, I must reconnect it somehow
I want to include data on the curve node to help it find its way again - things like type of curve (e.g. 'star'), orientation, scale, etc
I need to figure out the delineation between what CurveControlType does and what CurveControl does, and how they communicate
'''


def validateSide (side, l='l', r='r'):
    if side.lower() in ('l', 'lf', 'left'):
        return l
    if side.lower() in ('r', 'rt', 'right'):
        return r
    return None


class RigObject (object):
    "Handles the physical representation of a RigPart - the expression of the idea as a node in Maya."

    def __init__ (self, ob=None, obType=None, parent=None):
        self.ob = ob
        self.obType = obType
        self.parent = parent


class RigObject_joint (RigObject):
    def __init__ (self, ob=None, obType=None, parent=None):
        super(RigObject_joint, self).__init__(ob, obType, parent)



class RigPart (object):
    "Complete description of an atomic element of a rig."

    def __init__ (self, name=None, side='l', opposite=False, rigOb=None, curveCtrl=None, namePat=None):
        self.name = name
        self.side = validateSide(side)
        self.opposite = opposite

        self.rigOb = rigOb # instance of RigOb class
        self.curveCtrl = curveCtrl # instance of CurveControl class
        self.namePat = namePat # instance of naming.Pattern class


class RigParts (object):
    "Collection of RigParts that share some commonality, whether it's simply all parts of a character, or some subset."

    def __init__ (self):
        self.parts = {}

    def addRigPart (self, name, rigPart):
        self.parts[name] = rigPart



def makeControls ():
    ringParts_def_body = ['root', 'hips', 'backbone', 'armBase', 'neck', 'head', 'position', 'settings']
    ringParts_fkj_limb = ['%s_shoulder', '%s_elbow', '%s_wrist', '%s_hip', '%s_knee', '%s_ankle', '%s_ball']
    #ringParts_ikj_limb = ['%s_wrist']

    for part in ringParts_def_body:
        circ = cmds.circle(name='ctrl_%s' % part, radius=1, normal=(0, 1, 0))[0]
        grp = ob.zero(circ)
        ob.matchWSPos(grp, 'def_%s' % part)
        if cmds.objExists('def_%s' % part):
            cmds.parentConstraint('ctrl_%s' % part, 'def_%s' % part, maintainOffset=True)

    cmds.parent('zero_ctrl_head', 'ctrl_neck')
    cmds.parent('zero_ctrl_neck', 'ctrl_armBase')
    cmds.parent('zero_ctrl_armBase', 'ctrl_backbone')
    cmds.parent('zero_ctrl_backbone', 'ctrl_root')
    cmds.parent('zero_ctrl_hips', 'ctrl_root')
    cmds.parent('zero_ctrl_root', 'ctrl_position')
    cmds.parent('zero_ctrl_settings', 'ctrl_position')

#    ob.scaleCircle('ctrl_hips', 0.62)
#    ob.scaleCircle('ctrl_backbone', 0.52)
#    ob.scaleCircle('ctrl_armBase', 0.58)
#    ob.scaleCircle('ctrl_neck', 0.26)
#    ob.scaleCircle('ctrl_head', 0.45)

    for part in ringParts_fkj_limb:
        for side in ('l', 'r'):
            sidepart = part % side
            circ = cmds.circle(name='ctrl_%s' % sidepart, radius=1, normal=(1, 0, 0))[0]
            grp = ob.zero(circ)
            ob.parentZeroUnparent(grp, 'fkj_%s' % sidepart)
            if cmds.objExists('fkj_%s' % sidepart):
                cmds.parentConstraint('ctrl_%s' % sidepart, 'fkj_%s' % sidepart, maintainOffset=True)

    for side in ('l', 'r'):
        cmds.parent('zero_ctrl_%s_wrist' % side, 'ctrl_%s_elbow' % side)
        cmds.parent('zero_ctrl_%s_elbow' % side, 'ctrl_%s_shoulder' % side)
        cmds.parent('zero_ctrl_%s_ball' % side, 'ctrl_%s_ankle' % side)
        cmds.parent('zero_ctrl_%s_ankle' % side, 'ctrl_%s_knee' % side)
        cmds.parent('zero_ctrl_%s_knee' % side, 'ctrl_%s_hip' % side)

#    for part in ringParts_ikj_limb:
#        for side in ('l', 'r'):
#            sidepart = part % side
#            circ = cmds.circle(name='ctrl_%s' % sidepart, radius=1, normal=(1, 0, 0))[0]
#            grp = ob.zero(circ)
#            ob.parentZeroUnparent(grp, 'ikj_%s' % sidepart)
#            if cmds.objExists('ikj_%s' % sidepart):
#                cmds.parentConstraint('ctrl_%s' % sidepart, 'ikj_%s' % sidepart, maintainOffset=True)

    circ = cmds.circle(name='ctrl_l_clavicle', radius=1, normal=(0, 0, 1))[0]
    grp = ob.zero(circ)
    ob.matchWSPos(grp, 'def_l_clavicle')
    cmds.setAttr('%s.rx' % grp, 180)

    circ = cmds.circle(name='ctrl_r_clavicle', radius=1, normal=(0, 0, 1))[0]
    grp = ob.zero(circ)
    ob.matchWSPos(grp, 'def_r_clavicle')

    cmds.parent('zero_ctrl_l_shoulder', 'ctrl_l_clavicle')
    cmds.parent('zero_ctrl_r_shoulder', 'ctrl_r_clavicle')

