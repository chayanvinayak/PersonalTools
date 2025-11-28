try:
    import maya.cmds as cmds
except ImportError:
    print 'WARNING: maya.cmds module not found - some functionality may be broken.'

try:
    import maya.mel as mel
except ImportError:
    print 'WARNING: maya.mel module not found - some functionality may be broken.'

import gmath
import ob
try:
    # TODO: not rolled out to the team yet
    import ui
except:
    pass

reload(gmath)
reload(ob)
try:
    # TODO: not rolled out to the team yet
    reload(ui)
except:
    pass


def getWorldSpaceIKRPPVPosition (ik, distScale=1.0, locator=False):
    """
    Pass in an IK and receive a worldspace position along the line
    down which the rotation plane's rotate disc arrow points.
    By default position is 1 unit away. Optionally creates a locator.
    """
    if cmds.ikHandle(ik, query=True, solver=True) != 'ikRPsolver':
        raise TypeError, "Can only get IK rotation plane of an ikRPsolver"
    startJoint = cmds.ikHandle(ik, query=True, startJoint=True)
    startJointPos = ob.getWSPos(startJoint)
    poleVec = cmds.getAttr('%s.poleVector' % ik)[0]
    position = gmath.addVectors(startJointPos, gmath.scaleVector(gmath.unitizeVector(poleVec), distScale))
    if locator:
        loc = cmds.spaceLocator()[0]
        cmds.xform(loc, worldSpace=True, translation=position)
        # TODO: return the locator somehow?
    return position


def getLimbPoleVectorCtrlPosition (A, B, C, distScale=1.0, locator=False):
    """
    Pass in vectors (length 3 lists/tuples), or Maya nodes
    for base, mid, and tip joints in a 2-limb IK system (i.e.
    an arm or leg).
    Receive PV position out from A<->C line in direction of
    B at distance of |A-C|, times optional scaling arg value.
    """

    A = ob.resolveXYZPosition(A)
    B = ob.resolveXYZPosition(B)
    C = ob.resolveXYZPosition(C)

    # extend AB by 1 unit
    vecAB = gmath.subtractVectors(B, A) # get A->B vector
    unitAB = gmath.unitizeVector(vecAB) # unitize
    offAB = gmath.addVectors(unitAB, B) # offset to B

    # extend BC by 1 unit
    vecCB = gmath.subtractVectors(B, C) # get C->B vector
    unitCB = gmath.unitizeVector(vecCB) # unitize
    offCB = gmath.addVectors(unitCB, B) # offset to B

    # find midpoint of 1-unit extensions
    midP = gmath.averageVectors((offAB, offCB))

    # shoot B through P to a distance of AC
    vecBP = gmath.subtractVectors(midP, B) # get B->P vector
    unitBP = gmath.unitizeVector(vecBP) # unitize
    distAC = gmath.vectorDistance(A, B) + gmath.vectorDistance(B, C) # get distance of A->B->C
    scaledBP = gmath.scaleVector(unitBP, distAC * distScale) # scale BP up to AC distance (plus user-supplied scale, if any)
    offBP = gmath.addVectors(scaledBP, B) # offset to B

    if locator:
        # create locator that we'll place at the best location
        loc = cmds.spaceLocator()[0]
        # move guide locator into position and return it
        cmds.xform(loc, worldSpace=True, translation=offBP)
        return loc

    return offBP

def createLimbPoleVectorCtrl_ui ():
    "creates a very simple UI for helping find proper positions of pole vector controls for arm and leg IKs based on joint positions."

    win = cmds.window(title="PoleVec'er")
    cmds.columnLayout(adjustableColumn=True, columnAttach=('both', 0))
    a = ui.tfbg_selGrab('Shoulder')
    b = ui.tfbg_selGrab('Elbow')
    c = ui.tfbg_selGrab('Wrist')
    cmds.columnLayout(adjustableColumn=True, columnAttach=('both', 0))
    form = cmds.formLayout()
    def setDefaults (labelA, labelB, labelC, textA, textB, textC):
        ui.tfbg_setLabel(a, labelA)
        ui.tfbg_setLabel(b, labelB)
        ui.tfbg_setLabel(c, labelC)
        ui.tfbg_setText(a, textA)
        ui.tfbg_setText(b, textB)
        ui.tfbg_setText(c, textC)
    btnLeftArm = cmds.button(label='Left Arm', command=lambda crap: setDefaults('Left Arm', 'Left Elbow', 'Left Wrist', 'def_l_shoulder', 'def_l_elbow', 'def_l_wrist'))
    btnRightArm = cmds.button(label='Right Arm', command=lambda crap: setDefaults('Right Arm', 'Right Elbow', 'Right Wrist', 'def_r_shoulder', 'def_r_elbow', 'def_r_wrist'))
    btnLeftLeg = cmds.button(label='Left Leg', command=lambda crap: setDefaults('Left Leg', 'Left Knee', 'Left Ankle', 'def_l_hip', 'def_l_knee', 'def_l_ankle'))
    btnRightLeg = cmds.button(label='Right Leg', command=lambda crap: setDefaults('Right Leg', 'Right Knee', 'Left Ankle', 'def_r_hip', 'def_r_knee', 'def_r_ankle'))
    cmds.setParent('..')
    cmds.formLayout(form, e=True,
            attachForm=(
                (btnLeftArm, 'left', 0),
                (btnRightLeg, 'right', 0)),
            attachPosition=(
                (btnLeftArm, 'right', 0, 25),
                (btnRightLeg, 'left', 0, 75),
                (btnRightArm, 'left', 0, 25),
                (btnRightArm, 'right', 0, 50),
                (btnLeftLeg, 'left', 0, 50),
                (btnLeftLeg, 'right', 0, 75)))
    cmds.setParent('..')
    cmds.button(label='Create', command=lambda crap: getLimbPoleVectorCtrlPosition(ui.tfbg_getText(a), ui.tfbg_getText(b), ui.tfbg_getText(c), locator=True))
    cmds.setParent('..')
    cmds.window(win, edit=True, widthHeight=(290, 144))
    cmds.showWindow(win)

