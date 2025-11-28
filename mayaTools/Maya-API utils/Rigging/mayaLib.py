import maya.OpenMaya as OpenMaya
import maya.OpenMayaAnim as OpenMayaAnim
import maya.cmds as cmds
import sys
import vector
import math
import importlib  # for reload() a module in Python3

import mayaUtils as mu
importlib.reload(mu)
importlib.reload(vector)

sceneListOfDagNode = []
sceneListOfDependNode = []


def List(nodeType=None):
    global sceneListOfDagNode
    global sceneListOfDependNode
    sceneListOfDagNode = []
    sceneListOfDependNode = []
    # alternatively we can also pass type to MItDag()
    # dagIterator = OpenMaya.MItDag( OpenMaya.MItDag.kDepthFirst,OpenMaya.MFn.kLight )
    dagIterator = OpenMaya.MItDag()
    while(not dagIterator.isDone()):
        # Obtain the current item.
        currentObj = dagIterator.currentItem()
        # Make our dag node function set operate on the current object.
        mFnDagNode_item = OpenMaya.MFnDagNode(currentObj)
        # mFnDagNode_item.setObject(currentObj)
        # Extract the dag node information to print.
        # name = mFnDagNode_item.name()
        type = currentObj.apiTypeStr()
        if not nodeType == None and type == nodeType and mFnDagNode_item not in sceneListOfDagNode:
            sceneListOfDagNode.append(mFnDagNode_item)
        elif nodeType == None and mFnDagNode_item not in sceneListOfDagNode:
            sceneListOfDagNode.append(mFnDagNode_item)

        # DG Iterator is created inside DagIterator is because
        # MItDependencyGraph() needs an object to iterate.
        # Here we are finging out DG nodes attached to Dag nodes one by one
        dgIterator = OpenMaya.MItDependencyGraph(currentObj)
        while(not dgIterator.isDone()):
            currentObj = dgIterator.currentItem()
            mFnDependNode_item = OpenMaya.MFnDependencyNode(currentObj)
            type = currentObj.apiTypeStr()
            if not nodeType == None and type == nodeType and mFnDependNode_item not in sceneListOfDependNode:
                sceneListOfDependNode.append(mFnDependNode_item)
            elif nodeType == None and mFnDependNode_item not in sceneListOfDependNode:
                sceneListOfDependNode.append(mFnDependNode_item)
            dgIterator.next()
        dagIterator.next()

    return sceneListOfDagNode, sceneListOfDependNode


def FindInScene(name, nodeType=None, searchScene=True):
    
    # searchScene = when true iterates the scene graph to find MDagPath and mObj of the items
    #               Setting this true is usefull to search objects that are newly created.
    #               (this feature is to optimize the scene search so that this function does not
    #                iterates the scene every time it has to find any object)

    

    global sceneListOfDagNode
    global sceneListOfDependNode
    if searchScene:
        sceneListOfDagNode = []
        sceneListOfDependNode = []
    if not sceneListOfDagNode == None and len(sceneListOfDagNode) > 0:
        for node in sceneListOfDagNode:
            if node.name() == name or node.fullPathName() == name or node.partialPathName().replace('|', "") == name:
                # to check if MFnDagNode() is still valid in the scene
                try:
                    dagPath = OpenMaya.MDagPath()
                    node.getPath(dagPath)
                    return node, dagPath
                except:
                    pass

        for node in sceneListOfDependNode:
            if node.name() == name or node.absoluteName() == name:
                try:
                    # to check if MFnDagNode() is still valid in the scene
                    node.setLocked(False)
                    print ("Dependency node: no dagpath returned")
                    return node, None
                except:
                    pass
    else:
        # If not found we all iterate through the scene
        # so that we dont iterate over scene again and again
        # even if we already have an object in the collected list
        #
        if nodeType == None:
            sceneListOfDagNode, sceneListOfDependNode = List()
            return FindInScene(name, nodeType, False)
        else:
            sceneListOfDagNode, sceneListOfDependNode = List(nodeType=nodeType)
            return FindInScene(name, nodeType, False)

    return None, None


def CreateNode(name, type=None, mObj_parent=None):
    mFnDagNode = OpenMaya.MFnDagNode()
    mFnDependNode = OpenMaya.MFnDependencyNode()
    mObj = OpenMaya.MObject()
    mDagPath = OpenMaya.MDagPath()
    try:
        # 1280262996 - typeId of Locator
        # 1246710094 - typeId of Joint
        # 1481003597 - typeId of Transform

        typeId = 1280262996
        if not type == None:
            if type == 'kJoint':
                typeId = 1246710094
            elif type == 'kTransform':
                typeId = 1481003597
            elif isinstance(type, int):
                typeId = type
        try:
            if mObj_parent:
                mObj = mFnDagNode.create(
                    OpenMaya.MTypeId(typeId), name, mObj_parent)
            else:
                mObj = mFnDagNode.create(OpenMaya.MTypeId(typeId), name)

            # sometime name is not assigned to the node
            if name not in mFnDagNode.partialPathName():
                OpenMaya.MFnDependencyNode(mObj).setName(name)

            mFnDagNode.getPath(mDagPath)
            return mDagPath, mObj
        except:
            mObj = mFnDependNode.create(OpenMaya.MTypeId(typeId), name)
            return None, mObj
    except:
        print (sys.exc_info())
        return None, None


def SetJointLabel(side, label, mObj_joint):
    # Step 1 b: set joint attribute
    mFnDependNode = OpenMaya.MFnDependencyNode(mObj_joint)
    mPlug = mFnDependNode.findPlug("side")
    if side.lower()[0] == "l":
        mPlug.setDouble(1)
    elif side.lower()[0] == 'r':
        mPlug.setDouble(2)
    else:
        mPlug.setDouble(0)

    mPlug = mFnDependNode.findPlug("type")
    mPlug.setDouble(18)

    mPlug = mFnDependNode.findPlug("otherType")
    mPlug.setString(label)


def GetRotation(mObj):
    mFnTransform = None
    if str(type(mObj)) == "<class 'maya.OpenMaya.MDagPath'>":
        mFnTransform = OpenMaya.MFnTransform(mObj)
    else:
        mFnTransform = OpenMaya.MFnTransform(mObj)
        mDagPath = OpenMaya.MDagPath()
        mFnTransform.getPath(mDagPath)
        mFnTransform = OpenMaya.MFnTransform(mDagPath)
    mEuler_rotation = OpenMaya.MEulerRotation()
    mFnTransform.getRotation(mEuler_rotation)
    return mEuler_rotation


def SetRotation(mObj, rotation):
    # rotation can be Euler or Quaternion
    mFnTransform = None
    if str(type(mObj)) == "<class 'maya.OpenMaya.MDagPath'>":
        mFnTransform = OpenMaya.MFnTransform(mObj)
    else:
        mFnTransform = OpenMaya.MFnTransform(mObj)
        mDagPath = OpenMaya.MDagPath()
        mFnTransform.getPath(mDagPath)
        mFnTransform = OpenMaya.MFnTransform(mDagPath)
    mFnTransform.setRotation(rotation)


def GetTranslation(mObj, space=None):
    mFnTransform = None
    if str(type(mObj)) == "<class 'maya.OpenMaya.MDagPath'>":
        mFnTransform = OpenMaya.MFnTransform(mObj)
    else:
        mFnTransform = OpenMaya.MFnTransform(mObj)
        mDagPath = OpenMaya.MDagPath()
        mFnTransform.getPath(mDagPath)
        mFnTransform = OpenMaya.MFnTransform()
        mFnTransform.setObject(mDagPath)

    if space == None:
        mVector_translation = mFnTransform.getTranslation(
            OpenMaya.MSpace.kWorld)
    else:
        mVector_translation = mFnTransform.getTranslation(space)
    return mVector_translation


def SetTranslation(mObj, x, y=None, z=None, space=None):
    mDagPath = None
    mFnTransform = None
    if not "mdagpath" in str(type(mObj)).lower():
        mFnTransform = OpenMaya.MFnTransform(mObj)
        mDagPath = OpenMaya.MDagPath()
        mFnTransform.getPath(mDagPath)
    else:
        mDagPath = mObj

    try:
        mFnTransform = OpenMaya.MFnTransform(mDagPath)
    except:
        try:
            mFnTransform = OpenMaya.MFnTransform(mDagPath.node())
        except:
            mDagPath.pop()
            mFnTransform = OpenMaya.MFnTransform(mDagPath.node())
            print (mDagPath.fullPathName())
    if space == None:
        if str(type(x)) == "<class 'maya.OpenMaya.MVector'>":
            mFnTransform.setTranslation(x, OpenMaya.MSpace.kWorld)
        else:
            mFnTransform.setTranslation(
                OpenMaya.MVector(x, y, z), OpenMaya.MSpace.kWorld)
    else:
        if str(type(x)) == "<class 'maya.OpenMaya.MVector'>":
            mFnTransform.setTranslation(x, space)
        else:
            mFnTransform.setTranslation(OpenMaya.MVector(x, y, z), space)


def GetScale(mObj):
    mFnTransform = None
    if str(type(mObj)) == "<class 'maya.OpenMaya.MDagPath'>":
        mFnTransform = OpenMaya.MFnTransform(mObj)
    else:
        mFnTransform = OpenMaya.MFnTransform(mObj)
        mDagPath = OpenMaya.MDagPath()
        mFnTransform.getPath(mDagPath)
        mFnTransform = OpenMaya.MFnTransform(mDagPath)

    mDoubleArray_scale = OpenMaya.MScriptUtil()
    mDoubleArray_scale.createFromList([0.0, 0.0, 0.0], 3)
    mDoubleArray_scalePtr = mDoubleArray_scale.asDoublePtr()

    mFnTransform.getScale(mDoubleArray_scalePtr)
    scale = [0, 0, 0]
    scale[0] = OpenMaya.MScriptUtil().getDoubleArrayItem(
        mDoubleArray_scalePtr, 0)
    scale[1] = OpenMaya.MScriptUtil().getDoubleArrayItem(
        mDoubleArray_scalePtr, 1)
    scale[2] = OpenMaya.MScriptUtil().getDoubleArrayItem(
        mDoubleArray_scalePtr, 2)
    return scale


def SetScale(mObj, x, y, z):
    mFnTransform = OpenMaya.MFnTransform(mObj)
    mDagPath = OpenMaya.MDagPath()
    mFnTransform.getPath(mDagPath)
    mFnTransform = OpenMaya.MFnTransform()
    mFnTransform.setObject(mDagPath)

    scaleDoubleArray = OpenMaya.MScriptUtil()
    scaleDoubleArray.createFromList([x, y, z], 3)
    scaleDoubleArrayPtr = scaleDoubleArray.asDoublePtr()
    mFnTransform.setScale(scaleDoubleArrayPtr)


def CopyTransforms(mDagPath_source, mDagPath_target, mSpace=None, showLog=False):
    mFnTransform_source = OpenMaya.MFnTransform(mDagPath_source)
    mFnTransform_target = OpenMaya.MFnTransform(mDagPath_target)

    if mSpace == None:
        mSpace = OpenMaya.MSpace.kTransform

    # Translation
    translations = mFnTransform_source.getTranslation(mSpace)
    mFnTransform_target.setTranslation(translations, mSpace)

    # Rotation
    rotation = OpenMaya.MQuaternion()
    mFnTransform_source.getRotation(rotation, mSpace)
    mFnTransform_target.setRotation(rotation, mSpace)

    # Joint Orientation
    isOrientation = False
    orientation = OpenMaya.MQuaternion()
    try:
        mFnIKJoint_source = OpenMayaAnim.MFnIkJoint(mDagPath_source)
        mFnIKJoint_source.getOrientation(orientation)
        isOrientation = True
    except:
        pass

    # if target is also joint then copy orientation to orientation
    # if target is not a joint that add rotation and orientation
    # and set it as rotation (as there is no orientation attribute
    # for any other object)
    if isOrientation:
        try:
            mFnIKJoint_target = OpenMayaAnim.MFnIkJoint(mDagPath_target)
            mFnIKJoint_target.setOrientation(orientation)
        except:
            # Two quaternions are multiplied to add up the rotations
            transformRot = OpenMaya.MQuaternion()
            mFnTransform_target.getRotation(
                transformRot, OpenMaya.MSpace.kTransform)
            mFnTransform_target.setRotation(
                transformRot * orientation, OpenMaya.MSpace.kTransform)

    if showLog:
        print ("Source Translation")
        print (str(translations.x) + " : " +
               str(translations.y) + " : " + str(translations.z))

        eulerRot = rotation.asEulerRotation()
        print ("Source Rotation")
        print (str(eulerRot.x) + " : " +
               str(eulerRot.y) + " : " + str(eulerRot.z))

        eulerOrient = orientation.asEulerRotation()
        print ("Source Orientation")
        print (str(eulerOrient.x) + " : " +
               str(eulerOrient.y) + " : " + str(eulerOrient.z))

    #scale = mFnTransform_source.getScale(OpenMaya.MSpace.kObject)
    mDoubleArray_scale = OpenMaya.MScriptUtil()
    mDoubleArray_scale.createFromList([0.0, 0.0, 0.0], 3)
    mDoubleArray_scalePtr = mDoubleArray_scale.asDoublePtr()
    mFnTransform_source.getScale(mDoubleArray_scalePtr)
    scale = [0, 0, 0]
    scale[0] = OpenMaya.MScriptUtil().getDoubleArrayItem(
        mDoubleArray_scalePtr, 0)
    scale[1] = OpenMaya.MScriptUtil().getDoubleArrayItem(
        mDoubleArray_scalePtr, 1)
    scale[2] = OpenMaya.MScriptUtil().getDoubleArrayItem(
        mDoubleArray_scalePtr, 2)

    #mFnTransform_source.setScale(scale, OpenMaya.MSpace.kObject)
    scaleDoubleArray = OpenMaya.MScriptUtil()
    scaleDoubleArray.createFromList(scale, 3)
    scaleDoubleArrayPtr = scaleDoubleArray.asDoublePtr()
    mFnTransform_target.setScale(scaleDoubleArrayPtr)


def LookAtRotation(mVector_self_pos, mVector_lookat_pos):
    # Return a quaternion rotation vector
    # Quaternion rotation needed to lookAt given position
    # (in other words how much rotation does an object need to lookAt a position)

    # Source: https://lesterbanks.com/2014/04/creating-aim-transformation-maya-python-api/
    eyeAim = OpenMaya.MVector().yAxis
    eyeUp = -OpenMaya.MVector().xAxis

    targetPivotPOS = mVector_lookat_pos
    eyePivotPOS = mVector_self_pos

    aimVector = targetPivotPOS - eyePivotPOS

    eyeU = aimVector.normal()
    worldUp = OpenMaya.MGlobal.upAxis()

    eyeV = worldUp
    eyeW = (eyeU ^ eyeV).normal()

    eyeV = eyeW ^ eyeU

    quaternion = OpenMaya.MQuaternion()

    quaternionU = OpenMaya.MQuaternion(eyeAim, eyeU)
    quaternion = quaternionU

    upRotated = eyeUp.rotateBy(quaternion)

    mul = upRotated * eyeV
    angle = 0
    try:
        angle = math.acos(mul)
    except:
        pass
    quaternionV = OpenMaya.MQuaternion(angle, eyeU)

    if not eyeV.isEquivalent(upRotated.rotateBy(quaternionV), 1.0e-5):
        angle = (2 * math.pi) - angle
        quaternionV = OpenMaya.MQuaternion(angle, eyeU)
    quaternion *= quaternionV

    return quaternion


def LookAtQuat(mVector_self_pos, mVector_lookat_pos):
    u = mVector_self_pos.normal()
    v = mVector_lookat_pos.normal()

    norm_u_norm_v = 1.0  # math.sqrt((u * u) * (v * v))
    real_part = norm_u_norm_v + (u * v)
    w = OpenMaya.MVector()

    if real_part < (1.0e-6 * norm_u_norm_v):
        #  If u and v are exactly opposite, rotate 180 degrees
        #  * around an arbitrary orthogonal axis. Axis normalisation
        #  * can happen later, when we normalise the quaternion. 
        
        real_part = 0.0
        if abs(u.x) > abs(u.z):
            w = OpenMaya.MVector(-u.y, u.x, 0)
        else:
            w = OpenMaya.MVector(0, -u.z, u.y)
    else:
        # Otherwise, build quaternion the standard way.
        w = u ^ v

    quaternion = OpenMaya.MQuaternion()
    quaternion.x = real_part
    quaternion.y = w.x
    quaternion.z = w.y
    quaternion.w = w.z
    quaternion = quaternion.normal()
    print ("Quaternion : ", quaternion.x,
           quaternion.y, quaternion.z, quaternion.w)
    euler = quaternion.asEulerRotation()
    print ("Euler : ", euler.x * (180.0/math.pi), euler.y *
           (180.0/math.pi), euler.z * (180.0/math.pi))
    return quaternion


def AimToObject(mDagPath_eye, mDagPath_destination):
    mVector_eye_pos = GetTranslation(mDagPath_eye.node())
    mVector_destination_pos = GetTranslation(mDagPath_destination.node())

    mFnDependNode = OpenMaya.MFnDependencyNode(mDagPath_eye.node())
    mPlug = mFnDependNode.findPlug("jointOrientX")
    mPlug.setDouble(0)
    mPlug = mFnDependNode.findPlug("jointOrientY")
    mPlug.setDouble(0)
    mPlug = mFnDependNode.findPlug("jointOrientZ")
    mPlug.setDouble(0)
    #SetTranslation(mDagPath_eye, mVector_eye_pos)

    # mDagPath_eyeLoc, mObj_eyeLoc = CreateNode("eyeLoc")
    # mFnTransform_eye = OpenMaya.MFnTransform(mDagPath_eyeLoc)
    # mFnTransform_eye.setName("eyeLoc")
    # mFnTransform_eye.setTranslation(mVector_eye_pos, OpenMaya.MSpace.kWorld)

    # mDagPath_destLoc, mObj_destLoc = CreateNode("destLoc")
    # mFnTransform_dest = OpenMaya.MFnTransform(mDagPath_destLoc)
    # mFnTransform_dest.setName("destLoc")
    # mFnTransform_dest.setTranslation(mVector_destination_pos, OpenMaya.MSpace.kWorld)

    selectedObjects = OpenMaya.MSelectionList()
    OpenMaya.MGlobal.getActiveSelectionList(selectedObjects)

    OpenMaya.MGlobal.clearSelectionList()
    OpenMaya.MGlobal.selectByName(mDagPath_destination.fullPathName())
    OpenMaya.MGlobal.selectByName(mDagPath_eye.fullPathName())
    constraint = cmds.aimConstraint(
        mo=False, worldUpType="scene", aimVector=(1, 0, 0), upVector=(0, 0, 1))

    #OpenMaya.MGlobal.clearSelectionList ()
    # OpenMaya.MGlobal.selectByName(mDagPath_eye.fullPathName())

    mEuler_rotation = OpenMaya.MEulerRotation()
    mFnTransform_eye = OpenMaya.MFnTransform(mDagPath_eye)
    mFnTransform_eye.getRotation(mEuler_rotation)

    mFnDependNode = OpenMaya.MFnDependencyNode(mDagPath_eye.node())
    mPlug = mFnDependNode.findPlug("jointOrientX")
    mPlug.setDouble(mEuler_rotation.x)
    mPlug = mFnDependNode.findPlug("jointOrientY")
    mPlug.setDouble(mEuler_rotation.y)
    mPlug = mFnDependNode.findPlug("jointOrientZ")
    mPlug.setDouble(mEuler_rotation.z)

    #mFnDependNode = OpenMaya.MFnDependencyNode(mDagPath_eye.node())
    #mPlug = mFnDependNode.findPlug("jointOrientX")
    # mPlug.setDouble(mEuler_rotation.x)
    # mPlug = mFnDependNode.findPlug("rotateX")
    # mPlug.setDouble(0.0)

    #mPlug = mFnDependNode.findPlug("jointOrientY")
    # mPlug.setDouble(mEuler_rotation.y)
    # mPlug = mFnDependNode.findPlug("rotateY")
    # mPlug.setDouble(0.0)

    #mPlug = mFnDependNode.findPlug("jointOrientZ")
    # mPlug.setDouble(mEuler_rotation.z)
    # mPlug = mFnDependNode.findPlug("rotateZ")
    # mPlug.setDouble(0.0)

    # mDagModifier = OpenMaya.MDagModifier()
    # mDagModifier.deleteNode(mObj_eyeLoc)
    # mDagModifier.deleteNode(mObj_destLoc)
    # mDagModifier.doIt()

    cmds.delete(constraint)
    #cmds.makeIdentity(apply = True,t = False,r = True, s = False, n = False, pn = True)

    OpenMaya.MGlobal.setActiveSelectionList(selectedObjects)

    print (mDagPath_eye.partialPathName() + " -> " +
           mDagPath_destination.partialPathName())


def SetLookAtRotation(mDagPath_self, mDagPath_parent):
    # Rotates Child object to make it look at Parent
    mVector_parent_pos = GetTranslation(mDagPath_parent.node())
    mVector_self_pos = GetTranslation(mDagPath_self.node())
    quaternion = LookAtRotation(mVector_self_pos, mVector_parent_pos)
    #quaternion = LookAtQuat(mVector_self_pos, mVector_parent_pos)
    mFn_child = OpenMaya.MFnTransform(mDagPath_self)
    mFn_child.setRotation(quaternion)
    print (mDagPath_self.partialPathName() +
           " -> " + mDagPath_parent.partialPathName())
    # #mFn_child.setRotateOrientation(quaternion, OpenMaya.MSpace.kWorld, False)
    # euler = quaternion.asEulerRotation()
    # cmds.select( mDagPath_self.fullPathName().strip("|") )
    # cmds.manipPivot(o=(euler.x, euler.y, euler.z))


def CreateCurve(mPointArray_points, mobj_parent=False, deg=3, swapPoints=True):
    mFnNurbsCurve = OpenMaya.MFnNurbsCurve()
    # to create continuous curve we have to bring last point to the first place
    if mPointArray_points.length() > 2 and swapPoints == True:
        lastElement = OpenMaya.MPoint(
            mPointArray_points[mPointArray_points.length() - 1])
        mPointArray_points.remove(mPointArray_points.length() - 1)
        mPointArray_points.insert(lastElement, 0)

    # list_points = []
    # for i in range(mPointArray_points.length()):
    #     val = mPointArray_points[i]
    #     print val.x
    #     list_points.append((val.x, val.y, val.z))

    # cmds.curve( d= 1, p=list_points)
    print(mPointArray_points.length())
    mFnNurbsCurve.createWithEditPoints(mPointArray_points, deg, OpenMaya.MFnNurbsCurve.kOpen, False, False, mobj_parent)
    mDagPath = OpenMaya.MDagPath()
    mFnNurbsCurve.getPath(mDagPath)
    mObj = mFnNurbsCurve.object()
    return mDagPath, mObj


def MovePivot(mDagPath_obj, mPoint_pos):
    # Setting the pivot point
    mFnTransform = OpenMaya.MFnTransform()
    try:
        mFnTransform.setObject(mDagPath_obj)
    except:
        mDagPath_obj.pop()
        mFnTransform.setObject(mDagPath_obj)

    # To move the pivot completely we will have to move rotate pivot and scale pivot ( translation pivot is the same as translate pivot )
    mFnTransform.setScalePivot(mPoint_pos, OpenMaya.MSpace.kWorld, True)
    mFnTransform.setRotatePivot(mPoint_pos, OpenMaya.MSpace.kWorld, True)


def SetParent(child, parentP):
    mFnDagNode_parent = OpenMaya.MFnDagNode()

    mFnDagNode_parent

    if isinstance(child, str) or isinstance(child, bytes):
        # We need MObject, MSelectionList and MFnDagNode ( Dag Node function set for this )
        mSelectionList = OpenMaya.MSelectionList()
        mSelectionList.add(child)
        mDagPath_child = OpenMaya.MDagPath()
        # get dependency node of parent and child from 0,1 place of selection list respectively
        mSelectionList.getDagPath(0, mDagPath_child)
        child = mDagPath_child.node()

    elif "mdagpath" in str(type(child)).lower():
        child = child.node()

    if isinstance(parentP, str) or isinstance(parentP, bytes):
        # We need MObject, MSelectionList and MFnDagNode ( Dag Node function set for this )
        mSelectionList = OpenMaya.MSelectionList()
        mSelectionList.add(parentP)
        parentP = OpenMaya.MObject()
        mSelectionList.getDependNode(0, parentP)
        mFnDagNode_parent = OpenMaya.MFnDagNode(parentP)

    elif "mfndagnode" in str(type(parentP)).lower():
        parentP.addChild(child)
        return

    elif "mdagpath" in str(type(parentP)).lower():
        mFnDagNode_parent = OpenMaya.MFnDagNode(parentP.node())

    try:
        # SET CHILD
        mFnDagNode_parent.addChild(child)
    except:
        return False


def RotationAlongVector(mVector):
    # Returns MVector() containing euler angles
    # for rotation along given mVector
    vec_x = OpenMaya.MVector(1.0, 0.0, 0.0)
    vec_y = OpenMaya.MVector(0.0, 1.0, 0.0)
    vec_z = OpenMaya.MVector(0.0, 0.0, 1.0)

    # vector.Angle(vec_1,  vec_2,  up-vector)
    return OpenMaya.MVector(vector.Angle(vec_x, mVector, vec_y), vector.Angle(vec_y, mVector, vec_x), vector.Angle(vec_z, mVector, vec_y))


def CreatePointOnCurveInfo(mObj_inputCurve=None, normalize=False):
    mDagPath_scroller, mObj_scroller = CreateNode(
        "curve_scroller", type=1313882953)
    mFnDependNode_scroller = OpenMaya.MFnDependencyNode(mObj_scroller)
    if normalize:
        mPlug = mFnDependNode_scroller.findPlug("turnOnPercentage")
        mPlug.setDouble(1)

    if mObj_inputCurve:
        mDGModifier = OpenMaya.MDGModifier()
        mFnDependNode_curve = OpenMaya.MFnDependencyNode(mObj_inputCurve)
        mPlug_loft_worldSpace = mFnDependNode_curve.findPlug("worldSpace")
        mPlug_scroller_inputCurve = mFnDependNode_scroller.findPlug(
            "inputCurve")
        mDGModifier.connect(mPlug_loft_worldSpace.elementByLogicalIndex(
            0),  mPlug_scroller_inputCurve)
        mDGModifier.doIt()

    return mDagPath_scroller, mObj_scroller


def CreatePointOnSurfaceInfo():
    mDagPath_scroller, mObj_scroller = CreateNode(
        "curve_scroller", type=1313887049)
    mFnDependNode_scroller = OpenMaya.MFnDependencyNode(mObj_scroller)
    mPlug = mFnDependNode_scroller.findPlug("turnOnPercentage")
    mPlug.setDouble(1)
    return mDagPath_scroller, mObj_scroller


def ConnectWithCurve(mDagPathArray_locs, mDagPath_curve):
    mFnNurbsCurve = OpenMaya.MFnNurbsCurve(mDagPath_curve)
    paramU = OpenMaya.MScriptUtil()
    paramUPtr = paramU.asDoublePtr()

    mFnTransform = OpenMaya.MFnTransform()
    mVector_wPos = OpenMaya.MVector()
    for i in range(mDagPathArray_locs.length()):
        mFnTransform.setObject(mDagPathArray_locs[i])
        mVector_wPos = mFnTransform.getTranslation(OpenMaya.MSpace.kWorld)
        mPoint_wPos = OpenMaya.MPoint(
            mVector_wPos.x, mVector_wPos.y, mVector_wPos.z)
        mDagPath_scroller, mObj_scroller = CreatePointOnCurveInfo(
            mObj_inputCurve=mDagPath_curve.node())
        mFnNurbsCurve.getParamAtPoint(
            mPoint_wPos, paramUPtr, 0.001, OpenMaya.MSpace.kObject)
        paramUVal = paramU.getDouble(paramUPtr)

        mFnDependNode_scroller = OpenMaya.MFnDependencyNode(mObj_scroller)
        mPlug = mFnDependNode_scroller.findPlug("parameter")
        mPlug.setDouble(paramUVal)

        mDGModifier = OpenMaya.MDGModifier()
        mFnDependNode_loc = OpenMaya.MFnDependencyNode(
            mDagPathArray_locs[i].node())
        mPlug_loc_translate = mFnDependNode_loc.findPlug("translate")

        mPlug_scroller_position = mFnDependNode_scroller.findPlug("position")
        mDGModifier.connect(mPlug_scroller_position,  mPlug_loc_translate)
        mDGModifier.doIt()

        # connectAttr -f curve_scroller.position |Locator_eye|Left_eye_0.translate;


def OrientSelectedJointChain():
    selectedObjects = mu.GetSelected()
    mIt = OpenMaya.MItDag(OpenMaya.MItDag.kDepthFirst, OpenMaya.MFn.kJoint)
    mIt.reset(selectedObjects[0].node(), OpenMaya.MItDag.kBreadthFirst)

    mObjs_childParent = []
    mDagPaths_childParent = []
    mVectorPos_childParent = []

    # Collect information of Joints and parents
    while(not mIt.isDone()):
        mObj_current = mIt.currentItem()
        mFnDagNode = OpenMaya.MFnDagNode(mObj_current)
        # if not root node/ has some parent node
        if (not mFnDagNode.parent(0).apiTypeStr() == 'kWorld'):
            mDagPath_child = OpenMaya.MDagPath()
            mFnDagNode.getPath(mDagPath_child)

            mDagPath_parent = OpenMaya.MDagPath()
            mFnDagNode_parent = OpenMaya.MFnDagNode(mFnDagNode.parent(0))
            mFnDagNode_parent.getPath(mDagPath_parent)

            mObj_child = mObj_current
            mObj_parent = mFnDagNode.parent(0)

            mVector_child_pos = GetTranslation(mDagPath_child.node())
            mVector_parent_pos = GetTranslation(mDagPath_parent.node())

            mObjs_childParent.append([mObj_child, mObj_parent])
            mDagPaths_childParent.append([mDagPath_child, mDagPath_parent])
            mVectorPos_childParent.append(
                [mVector_child_pos, mVector_parent_pos])
        mIt.next()

    # mObjs_childParent.reverse()
    # mDagPaths_childParent.reverse()
    # mVectorPos_childParent.reverse()
    _setOrientation(mObjs_childParent, mDagPaths_childParent,
                    mVectorPos_childParent)
    print("Joints Oriented")

def BreakConnection(name, channels=["translateX","translateY","translateZ"]):
    for channel in channels:
        try:
            obj = OpenMaya.MSelectionList().add(name + '.' + channel).getDependNode(0)
            dependFn = OpenMaya.MFnDependencyNode(obj)
            del obj
            del dependFn
        except:
            print("Couldn't delete - " + name + "." + channel)

def _setOrientation(mObjs_childParent, mDagPaths_childParent, mVectorPos_childParent):
    # Set joint orientation of child to its parent
    #

    for i in range(len(mObjs_childParent)):
        mObj_child = mObjs_childParent[i][0]
        mObj_parent = mObjs_childParent[i][1]

        mDagPath_child = mDagPaths_childParent[i][0]
        mDagPath_parent = mDagPaths_childParent[i][1]

        mFnDagNode = OpenMaya.MFnDagNode(mObj_child)
        mObjArray_grandChildren = OpenMaya.MObjectArray()
        mVectorArray_grandChildren_worldPos = OpenMaya.MVectorArray()

        mVector_child_pos = mVectorPos_childParent[i][1]
        mVector_parent_pos = mVectorPos_childParent[i][0]

        # collect children and their world positions
        for j in range(mFnDagNode.childCount()):
            mObjArray_grandChildren.append(mFnDagNode.child(j))
            mVectorArray_grandChildren_worldPos.append(
                GetTranslation(mFnDagNode.child(j)))
            mV = OpenMaya.MVector()
            mFnTransform = OpenMaya.MFnTransform(mFnDagNode.child(j))

            mV = GetTranslation(mFnDagNode.child(j), OpenMaya.MSpace.kWorld)
            print ("Before", mFnTransform.name(), mV.x, mV.y, mV.z)

        #SetLookAtRotation(mDagPath_grandChild, mDagPath_parent)
        AimToObject(mDagPath_child, mDagPath_parent)
        #cmds.makeIdentity(mDagPath_grandChild.fullPathName().strip("|"), apply = True,t = False ,r = True, s = False, n = False, pn = True)

        # set world positions of children back to default
        # as rotation of parent changes world position
        for j in range(mObjArray_grandChildren.length()):
            mFnDagNode_grandChild = OpenMaya.MFnDagNode(
                mObjArray_grandChildren[j])
            mDagPath_grandChild = OpenMaya.MDagPath()
            mFnDagNode_grandChild.getPath(mDagPath_grandChild)
            mFnTransform = OpenMaya.MFnTransform(mDagPath_grandChild)
            mFnTransform.setTranslation(
                mVectorArray_grandChildren_worldPos[j], OpenMaya.MSpace.kWorld)
            mV = OpenMaya.MVector()
            mV = mFnTransform.getTranslation(OpenMaya.MSpace.kWorld)
            mv = mVectorArray_grandChildren_worldPos[j]
            print ("Set to", mv.x, mv.y, mv.z)
            print ("After", mFnTransform.name(), mV.x, mV.y, mV.z)


def InsertJointsBetween(numJoints, mDagPath_parentJnt, mDagPath_childJnt):

    # This function inserts desired number of (equi-distant) joints between two joints
    # numJoints = number of joints that you want to insert
    # mDagPath_parentJnt = parent joint / starting joint
    # mDagPath_childJnt = childJnt/ ending joint


    parentJnt_pos = GetTranslation(mDagPath_parentJnt.node())
    childJnt_pos = GetTranslation(mDagPath_childJnt.node())
    p = parentJnt_pos
    print (p.x, p.y, p.z)
    p = childJnt_pos
    print (p.x, p.y, p.z)
    mDagPath_parent_of_new_joint = mDagPath_parentJnt
    mDagPathArray_newJnts = OpenMaya.MDagPathArray()

    for i in range(numJoints):
        mDagPath_newJnt, mObj_newJnt = CreateNode(mDagPath_parentJnt.partialPathName(
        ) + "_" + str(i), type='kJoint', mObj_parent=mDagPath_parentJnt.node())
        SetParent(mDagPath_newJnt, mDagPath_parent_of_new_joint)
        t = 1.0 / (numJoints + 1) * (i + 1)
        mDagPathArray_newJnts.append(mDagPath_newJnt)
        jnt_position = vector.Lerp(parentJnt_pos, childJnt_pos, t)
        SetTranslation(
            mObj_newJnt, jnt_position[0], jnt_position[1], jnt_position[2])
        mDagPath_parent_of_new_joint = mDagPath_newJnt

    SetParent(mDagPath_childJnt, mDagPath_parent_of_new_joint)
    SetTranslation(mDagPath_childJnt, childJnt_pos.x,
                   childJnt_pos.y, childJnt_pos.z)
    return mDagPathArray_newJnts
