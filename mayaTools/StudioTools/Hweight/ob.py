import re, inspect

try:
    import maya.cmds as cmds
except ImportError:
    print 'WARNING: maya.cmds module not found - some functionality may be broken.'

try:
    import maya.mel as mel
except ImportError:
    print 'WARNING: maya.mel module not found - some functionality may be broken.'

import res
import gmath

reload(gmath)


def multiselect (targetFunc, targetArg='target'):
    '''
    Decorator to add operate-on-selection and multi-object support
    to functions that accept a target=None keyword argument.

    Decorated function:
    Accepts string or list/tuple thereof in 'target' keyword argument.
    Operates on selection list if target is not a valid object name/object list.
    Returns ordered list of return values from function call on each valid object.

    Example:

    @multiselect
    def getPos (target=None):
        return cmds.xform(target, query=True, worldSpace=True, translation=True)

    getPos now operates on selection list or a passed object name/object list
    '''

    # get passed-in function's name for use in error message(s)
    origFuncName = targetFunc.__name__

    # get function signature
    argspec, _varargs, _keywords, _defaults = inspect.getargspec(targetFunc)
    # create local copies of various parts of function signature for closure
    # TODO: figure out of this needs to pass through _varargs and _keywords
    if _defaults:
        argnames = list(argspec)
        # create a dict of target function's listed keyword args and their values
        kwargspec = dict([arg for arg in zip(argspec[-len(_defaults):],_defaults)])
        # remove target function's listed keyword args from listed argument list
        argspec = [arg for arg in argspec[:-len(_defaults)]]
    else:
        kwargspec = {}

    def selectionFunc (*args, **kwargs):
        # we've obliterated the function signature, so now we
        # must error manually on too-few positional arguments
        if len(args) < len(argspec):
            errorParts = (origFuncName, len(argspec), '' if len(argspec) == 1 else 's', len(args))
            raise TypeError, '%s() takes exactly %d argument%s (%d given)' % errorParts

        # we must manually overlap the positional argument values into
        # the keyword arguments, as we've circumvented Python's ability
        if len(args) > len(argspec):
            for arg, val in zip(argnames[len(argspec):], args[len(argspec):]):
                kwargs[arg] = val

        # if len(args) > len(argspec) + len(kwargspec):
        # TODO: remove args assigned over to kwargs above from args; args leftovers used in call to targetFunc later
        # TODO: if args still holds values and _varargs is None, error out appropriately

        # we don't need args; convert everything to kwargs!
        superkwargs = {} # to hold ALL THE ARGS
        superkwargs.update(kwargspec) # first add the defaults
        superkwargs.update(kwargs) # then overwrite defaults with any passed-in values
        superkwargs.update(dict(zip(argspec, args))) # finally add in positional args
        kwargs = superkwargs # replace kwargs with the new, full kwargs list

        # extract target arg value from kwargs if it exists
        _items = kwargs[targetArg] if targetArg in kwargs else None

        # if items is empty or None, use selected objects
        if not _items:
            _items = cmds.ls(selection=True, flatten=True)

        # use Maya's ls to filter list to only existing objects
        _items = cmds.ls(_items)

        # return list of results of calling targetFunc on each target
        results = []
        for _item in _items:
            # insert current item into appropriate kwarg
            if targetArg in kwargs:
                kwargs[targetArg] = _item
            # call user's function on the current item and store result
            results.append(targetFunc(**kwargs))

        # return ordered results of function calls on each object
        return results

    # return the decorated function
    return selectionFunc


# helpful default attribute constants
T = ['tx', 'ty', 'tz']
R = ['rx', 'ry', 'rz']
S = ['sx', 'sy', 'sz']
V = ['v']

TR = T+R
TS = T+S
TV = T+V
RS = R+S
RV = R+V
SV = S+V

TRS = TR+S
TRV = TR+V
TSV = TS+V
RSV = RS+V

TRSV = TRS+V


@multiselect
def lockAndHideAttrs (target=None, attrs=None):
    # TODO: this seems like it should take attrs first, but that doesn't work with multiselect as it stands currently
    for attr in attrs:
        obAttr = '%s.%s' % (target, attr)
        if cmds.objExists(obAttr):
            try:
                cmds.setAttr(obAttr, lock=True, keyable=False, channelBox=False)
            except:
                print 'could not lock and hide %s - skipping' % obAttr
        else:
            print '%s not found for lock and hide - skipping' % obAttr


def getParent (node):
    parent = cmds.listRelatives(node, parent=True)[0]
    if parent:
        return parent
    else:
        return None

def locator (name=None, position=(0,0,0), scale=1):
    "Simpler than spaceLocator, and allows passing in a position for .translation, rather than some internal values."
    x, y, z = position
    if name is not None:
        loc = cmds.spaceLocator(name=name)
    else:
        loc = cmds.spaceLocator()
    cmds.move(x, y, z, loc, absolute=True, worldSpace=True)
    cmds.setAttr('%s.s' % loc[0], scale, scale, scale)
    return loc[0]

def isA (ob, obType):
    "Returns whether or not provided object is of specified type."
    if cmds.objExists(ob):
        if cmds.objectType(ob) == obType:
            return True
    return False

def areSome (obs, obsType):
    "Returns whether or not provided objects are ALL of specified type."
    return all(filter(lambda ob:isA(ob, obType)), obs)

def isTransform (node):
    "Returns whether or not provided transform is a transform."
    return isa(node, 'transform')

def areTransforms (nodes):
    return areSome(nodes, 'transform')

def isJoint (node):
    "Returns whether or not provided transform is a joint."
    return isA(node, 'joint')

def areJoints (nodes):
    return areSome(nodes, 'joint')

def isCurve (node):
    "Returns whether or not provided transform is a curve."
    # TODO: This is messy - descends into transform, doesn't check for bad object types, etc
    shape = cmds.listRelatives(node, shapes=True)[0]
    return isA(shape, 'nurbsCurve')

def vectorAim (transform, offsetVector, aimVector, **aimConstraintKwargs):
    """
    Aims a transform along a relative aimVector. Uses an aimConstraint
    (immediately deleted) to do the aiming.  Pass in any keyword args
    (save aimVector) that you want to pass on to the aimConstraint,
    such as worldUpType.
    """
    aimTarget = createPositionGroup(gmath.addVectors(transform, offsetVector))
    cmds.delete(cmds.aimConstraint(aimTarget, transform, aimVector=aimVector, **aimConstraintKwargs))
    cmds.delete(aimTarget)

def getWSPos (transform):
    "Get the worldspace position of the passed in Maya node."
    return cmds.xform(transform, query=True, worldSpace=True, translation=True)

def setWSPos (transform, xyz):
    "Move specified Maya node (transform) to specified worldspace position, or location of specified Maya transform."
    xyz = resolveXYZPosition(xyz)
    cmds.xform(transform, worldSpace=True, translation=xyz)

def getWSRot (transform):
    "Get the worldspace rotation of the passed in Maya node."
    return cmds.xform(transform, query=True, worldSpace=True, rotation=True)

def setWSRot (transform, xyz):
    "Rotate the specified Maya node (transform) to specified worldspace rotation, or rotation of specified Maya transform."
    xyz = resolveXYZRotation(xyz)
    cmds.xform(transform, worldSpace=True, rotation=xyz)

def getWSPosRot (transform):
    return (getWSPos(transform), getWSRot(transform))

def setWSPosRot (transform, posRot):
    setWSPos(transform, posRot[0])
    setWSRot(transform, posRot[1])

try:
    copyWSPosRot_vars
except:
    # HACK: not sure how else to retain vars after reload
    copyWSPosRot_vars = {}

@multiselect
def copyWSPosRot (target=None):
    copyWSPosRot_vars[target] = getWSPosRot(target)
    print 'copied position of %s' % target

@multiselect
def pasteWSPosRot (target=None):
    if cmds.objExists(target):
        if target in copyWSPosRot_vars:
            setWSPosRot(target, copyWSPosRot_vars[target])
            print 'pasted copied position of %s' % target
        else:
            print 'no copied position for %s - skipping' % target
    else:
        print 'no object %s - skipping' % target


def getWSPosMirror (pos, axis=0):
    if not axis in [0, 1, 2]:
        return None
    pos = resolveXYZPosition(pos)
    if axis == 0:
        return [-pos[0], pos[1], pos[2]]
    elif axis == 1:
        return [pos[0], -pos[1], pos[2]]
    else:
        return [pos[0], pos[1], -pos[2]]

@multiselect
def zeroOut (target=None, translation=True, rotation=True):
    "Simply set the translation and rotation values of the specified Maya node (target) to 0."
    channels = {'t':translation, 'r':rotation}
    for channel in channels:
        for axis in 'xyz':
            if channels[channel]:
                try:
                    cmds.setAttr('%s.%s%s' % (target, channel, axis), 0)
                except:
                    print "can't zero out %s.t%s - skipping" % (target, axis)
    return target

def parentZeroUnparent (transform, parentTransform, matchTranslation=True, matchRotation=True):
    """
    Parents first Maya node (transform) under second, zeroes out
    translation and rotation, then parents back to original parent.
    """
    sel = cmds.ls(selection=True)
    cmds.select(clear=True)
    try:
        parent = cmds.listRelatives(transform, parent=True)
        name = transform
        # TODO: fails to parent if there's already a child node with that name
        transform = cmds.parent(transform, parentTransform)[0]
        zeroOut(transform, matchTranslation, matchRotation)
        if parent:
            cmds.parent(transform, parent[0])
        else:
            cmds.parent(transform, world=True)
        # rename if name has changed (skipping any | chars)
        if transform != name:
            name = re.search('\w*$', transform)
            if name:
                transform = cmds.rename(transform, name.group())
    except:
        print 'failed to parentZeroUnparent %s to %s' % (transform, parentTransform)
    cmds.select(sel)
    return transform

def createPositionGroup (position=None, rotation=None, name=None, matchTranslation=True, matchRotation=True):
    """
    Creates empty node in the world.
    Optional arguments include position, rotation, name.
    Position and rotation arguments are resolved to XYZ values,
    and can be Maya objects, lists/tuples of 3 numbers, None, etc.
    The match args allow for more automated usages.
    """
    grp = cmds.group(empty=True, world=True, name=name or '')
    position = resolveXYZPosition(position)
    rotation = resolveXYZRotation(rotation)
    if matchTranslation:
        cmds.xform('|'+grp, worldSpace=True, translation=position)
    if matchRotation:
        cmds.xform('|'+grp, worldSpace=True, rotation=rotation)
    return grp

def createChildGroup (transform, name=None, matchTranslation=True, matchRotation=True):
    """
    Creates empty group under specified transform.
    Optional arguments match translation and rotation by default.
    Returns tuple of new group and original transform name strings.
    """
    translation = resolveXYZPosition(transform)
    rotation = resolveXYZRotation(transform)
    grp = createPositionGroup(translation, rotation, name, matchTranslation, matchRotation)
    # we don't specify parent= in cmds.group call, as this zeroes to transform's origin
    grp = cmds.parent('|'+grp, transform)[0]
    return (zeroOut(grp, matchTranslation, matchRotation)[0], transform)

def createSiblingGroup (transform, name=None, matchTranslation=True, matchRotation=True):
    """
    Creates empty group sibling to specified transform.
    Optional arguments match translation and rotation by default.
    Returns tuple of new group and original transform name strings.
    """
    dad = cmds.listRelatives(transform, parent=True)
    grp, tf = createChildGroup(transform, name, matchTranslation, matchRotation)
    if dad:
        grp = cmds.parent(grp, dad[0])[0]
    else:
        grp = cmds.parent(grp, world=True)[0]
    return (grp, transform)

def createParentGroup (transform, name=None, matchTranslation=True, matchRotation=True):
    """
    Creates empty group parent of specified transform.
    Optional arguments match translation and rotation by default.
    Returns tuple of new group and original transform name strings.
    """
    grp, tf = createSiblingGroup(transform, name, matchTranslation, matchRotation)
    transform = cmds.parent(transform, grp)[0]
    return (grp, transform)

def createWorldGroup (transform, name=None, matchTranslation=True, matchRotation=True):
    """
    Creates empty group in world.
    Optional arguments match translation and rotation by default.
    Must specify a transform (to avoid, use cmds.group(world=True)).
    Returns tuple of new group and original transform name strings.
    """
    grp, tf = createChildGroup(transform, name, matchTranslation, matchRotation)
    grp = cmds.parent(grp, world=True)[0]
    return (grp, transform)


def createZeroedPiv (basename, prefix='piv'):
    grp = createPositionGroup(name='%s_%s' % (prefix, basename))
    return zero(grp)[0]

def createMatchedWSZeroedPiv (
        transform,
        basename,
        matchTranslation=True,
        matchRotation=True,
        piv_prefix='piv_',
        zero_prefix='zero_',
        ):
    grp = createPositionGroup(
            position = transform,
            rotation = transform,
            name = '%s%s' % (piv_prefix, basename),
            matchTranslation = matchTranslation,
            matchRotation = matchRotation)
    # TODO: figure out why you can't make the same piv name twice without the second screwing with the first
    return zero(grp, prefix=zero_prefix)[0]


def matchControlledNodeTransforms (controller, controlledNode, targetNode, translation=True, rotation=True, useConstraintMatching=True):
    """
    Moves controlled node's controller to align controlled
    node with target node. Matches (optionally) translation
    and rotation. Temporary proxies (empty groups) serve to
    do the work of solving the proper positioning.

    Allows things like positioning an IK control such that
    its IK end joint comes into alignment with its FK
    counterpart; in this case the world-space delta between
    the joints would drive the controller's repositioning.
    """
    sels = cmds.ls(selection=True, flatten=True)
    mover, transform = createSiblingGroup(controller)
    movee, transform = createSiblingGroup(controlledNode)
    cmds.parentConstraint(movee, mover, maintainOffset=True)
    # TODO - shouldn't constrain or parent - should use worldspace values
    if (useConstraintMatching):
        cmds.delete(cmds.parentConstraint(targetNode, movee))
    else:
        parentZeroUnparent(movee, targetNode)
    if translation:
        x, y, z = cmds.getAttr('%s.t' % mover)[0]
        cmds.setAttr('%s.t' % controller, x, y, z)
    if rotation:
        x, y, z = gmath.cap180XYZ(cmds.getAttr('%s.r' % mover)[0])
        cmds.setAttr('%s.r' % controller, x, y, z)
    cmds.delete(mover, movee)
    cmds.select(sels)


@multiselect
def zero (target=None, prefix='zero_'):
    """
    Calls createParentGroup on specified Maya target.
    Names new, zeroing group after target, with prefix.
    """
    # FIXME: this has stopped working on selections
    grp = cmds.group(empty=True, world=True, name='%s%s' % (prefix, target))
    grp = cmds.parent(grp, target)[0]
    zeroOut(grp)
    dad = cmds.listRelatives(target, parent=True)
    if dad:
        grp = cmds.parent(grp, dad)[0]
    else:
        grp = cmds.parent(grp, world=True)[0]
    target = cmds.parent(target, grp)[0]
#    return createParentGroup(target, prefix + target.split('|')[-1])
    return (grp, target)


def zero_joint (joint):
    "Subtracts rotations in specific joint's rotate channel from its jointOrient channel and zeroes out rotations."
    if joint:
        if cmds.objectType(joint) == 'joint':
            jr = cmds.getAttr('%s.rotate' % j)[0]
            jo = cmds.getAttr('%s.jointOrient' % j)[0]
            x, y, z = [y - x for x, y in zip(jr, jo)]
            cmds.setAttr('%s.jointOrient' % j, x, y, z)
            cmds.setAttr('%s.rotate' % j, 0, 0, 0)

def zero_joint_sel ():
    "Calls zero_joint on selected Maya nodes."
    for j in cmds.ls(selection=True, flatten=True):
        zero_joint(j)

def parentToWorld (node):
    "Parents node to world where possible and returns name of node, including any name changes (e.g. after resolving name collisions)."
    if node:
        if cmds.objExists(node):
            if cmds.listRelatives(node, parent=True):
                return cmds.parent(node, world=True)[0]
            else:
                return node

try:
    constraintTypes = {
            'parent':cmds.parentConstraint,
            'point':cmds.pointConstraint,
            'orient':cmds.orientConstraint,
            'scale':cmds.scaleConstraint,
            'poleVector':cmds.poleVectorConstraint,
            }
except NameError:
    print "%s: Could not define constraint types - constraint functionality will not function correctly." % __name__

def createConstraint (drivers, driven, constraintType='parent', selectOnExit=False, maintainOffset=True):
    if constraintType in constraintTypes:
        constraintType = constraintTypes[constraintType]
    else:
        raise Exception('Unknown constraint type: %s\nAllowed constraint types: %s' % (constraintType, ', '.join(constraintTypes)))
    if constraintType == constraintTypes['poleVector']:
        # poleVectorConstraint can't take a maintainOffset keyword argument, grumble grumble
        constraint = constraintType(drivers, driven)[0]
    else:
        constraint = constraintType(drivers, driven, maintainOffset=maintainOffset)[0]
    return constraint

def createConstraintSwitch (driver1, driver2, driven, switchAttrName, constraintType='parent', selectOnExit=False, maintainOffset=False):
    constraint = createConstraint((driver1, driver2), driven, constraintType, selectOnExit, maintainOffset)
    weightAliases = constraintTypes[constraintType](constraint, query=True, weightAliasList=True)
    cmds.addAttr(constraint, longName=switchAttrName, minValue=0, maxValue=1, defaultValue=0, keyable=True, hidden=False)
    switchAttr = '%s.%s' % (constraint, switchAttrName)
    cmds.setDrivenKeyframe('%s.%s' % (constraint, weightAliases[0]), currentDriver=switchAttr, driverValue=0, value=1)
    cmds.setDrivenKeyframe('%s.%s' % (constraint, weightAliases[1]), currentDriver=switchAttr, driverValue=0, value=0)
    cmds.setDrivenKeyframe('%s.%s' % (constraint, weightAliases[0]), currentDriver=switchAttr, driverValue=1, value=0)
    cmds.setDrivenKeyframe('%s.%s' % (constraint, weightAliases[1]), currentDriver=switchAttr, driverValue=1, value=1)
    if selectOnExit:
        cmds.select(constraint)
    return constraint

def createCtrlDrivenConstraintSwitch (driver1, driver2, driven, switchAttrName, control, constraintType='parent', selectOnExit=False, maintainOffset=False):
    constraint = createConstraintSwitch(driver1, driver2, driven, switchAttrName, constraintType, selectOnExit, maintainOffset)
    if not cmds.objExists('%s.%s' % (control, switchAttrName)):
        cmds.addAttr(control, longName=switchAttrName, minValue=0, maxValue=1, defaultValue=0, keyable=True, hidden=False)
    cmds.connectAttr('%s.%s' % (control, switchAttrName), '%s.%s' % (constraint, switchAttrName))
    return constraint

def createCtrlDrivenConstraintSwitchDrivenPiv (driver1, driver2, switchAttrName, control, pivBasename, position, constraintType='parent', selectOnExit=True, maintainOffset=False):
    # TODO: resolve the fact that we're passing in "position," but higher up the chain we're working on a transform
    piv, zero = createMatchedWSZeroedPiv(position, pivBasename)
    constraint = createCtrlDrivenConstraintSwitch(driver1, driver2, zero, switchAttrName, control, constraintType, selectOnExit, maintainOffset)
    return (piv, zero, constraint)

def createCtrlDrivenConstraintSwitchArray (drivers, driven, control, constraintType='parent', selectOnExit=False, maintainOffset=True):
    for driver in drivers:
        cmds.addAttr(control, longName=driver, minValue=0, maxValue=1, defaultValue=0, keyable=True, hidden=False)
    constraint = createConstraint(drivers, driven, constraintType, selectOnExit, maintainOffset)
    weightAliases = cmds.parentConstraint(constraint, query=True, weightAliasList=True)
    for attr, weight in zip(drivers, weightAliases):
        cmds.connectAttr('%s.%s' % (control, attr), '%s.%s' % (constraint, weight))
    if selectOnExit:
        cmds.select(constraint)
    return constraint

def createVisSwitch (object0, object1, ctrl, attr):
    """
    Uses setDrivenKey to allow ctrl.attr (or ctrl if attr not specified)
    to drive a switch in visibility between two objects. The attr should
    be an int or float channel with min and max values of 0 and 1. When
    the channel is anywhere between 0 and 1, both objects are visible,
    with only the appropriate object visible at either range extent.
    If attr does not exist on ctrl, it is created, if ctrl exists.
    """
    # ensure lists
    object0 = cmds.ls(object0)
    object1 = cmds.ls(object1)
    # create ctrl.attr if it doesn't exist
    ctrlAttr = '%s.%s' % (ctrl, attr)
    if not cmds.objExists(ctrlAttr):
        cmds.addAttr(ctrl, longName=attr, minValue=0, maxValue=1, defaultValue=0, keyable=True, hidden=False)
    # set the vis-switching driven keys
    for driven, dv, v in (object1, 0, 0), (object1, 0.01, 1), (object0, 0.99, 1), (object0, 1, 0):
        for drivenOb in driven:
            cmds.setDrivenKeyframe(
                    '%s.v' % drivenOb,
                    currentDriver = ctrlAttr,
                    inTangentType = 'linear',
                    outTangentType = 'linear',
                    driverValue = dv,
                    value = v,
                    )

def snapEdgeVerts (targetMesh, snappingMesh, tolerance=0.005):
    """
    Snaps points of snappingMesh to points of targetMesh,
    if points are within tolerance distance in worldspace.
    NOTE: brute force and *SLOW*
    """
    for ps in cmds.ls('%s.vtx[*]' % targetMesh, flatten=True):
        for pd in cmds.ls('%s.vtx[*]' % snappingMesh, flatten=True):
            if gmath.vectorDistance(ps, pd) < tolerance:
                setWSPos(pd, ps)
                break

def sortByDistance (node, transforms):
    "Pass in Maya node or XYZ position, and a group (list/tuple) of same; returns transforms list sorted in distance order, closest first."
    return [trans for trans in sorted(transforms, key=lambda t: gmath.vectorDistance(node, t))]

def template (node):
    "Sets the template attribute of a transform to True to make it unselectable."
    cmds.setAttr('%s.template' % node, True)

def listAllMeshes():
    return [str(cmds.listRelatives(ob, parent=True)[0]) for ob in cmds.ls(type='mesh')]

def selectAllMeshes ():
    cmds.select(clear=True)
    for mesh in listAllMeshes():
        cmds.select(mesh, add=True) # selecting list of strings from listAllMeshes was failing, so we'll just add them all in

def isXYZIterable (n):
    "Checks whether or not passed in value is a list or tuple of 3 numbers, as in a stored XYZ position."
    try:
        iter(n)
    except:
        return False
    if len(n) != 3:
        return False
    for i in n:
        if type(i) is not int and type(i) is not float:
            return False
    return True

def resolveXYZPosition (n):
    "Takes an iterable of 3 numbers for X, Y, and Z, or a Maya node from which to derive it, checks/returns it, or return (0, 0, 0)."
    if not n:
        return (0,0,0)
    if isXYZIterable(n):
        return n
    try:
        # FIXME - this can error out; figure out why
        if isValidPointObjectName(n):
            position = cmds.pointPosition(n, world=True)
            if isXYZIterable(position):
                return position
    except:
        pass
    if cmds.objExists(n):
        position = getWSPos(n)
        if isXYZIterable(position):
            return position
    return (0,0,0)

def resolveXYZRotation (n):
    if not n:
        return (0,0,0)
    if isXYZIterable(n):
        return n
    if cmds.objExists(n):
        rotation = getWSRot(n)
        if isXYZIterable(rotation):
            return rotation
    return (0,0,0)

def isValidComponentName (name, compList='cv e ep vtx f vtxFace uv'):
    '''
    Returns True if name is a valid Maya component name, else False.

    Matches (all valid names in Maya):
        a.cv[0]                       - standard component name
        |a.f[3]                       - preceding pipe
        ||||a.e[0]                    - preceding pipes
        a|b|c.e[0]                    - object hierarchy
        |||a|b|||||c.e[0]             - repeating pipes
        locator1.vtx[*]               - star component
        locator1.uv[23:45]            - range component (no range validation)
        a:b:c.cv[23]                  - any number of reference names
        a:b:c|d:e|f|g:h.vtx[8]        - complex reference nestings
        |||a:b:c||d:e|f||||g:h.vtx[2] - ridiculous reference nestings
    '''
    if name:
        if re.search('^(\|*([A-Za-z_][0-9A-Za-z_]*)(:[A-Za-z_][0-9A-Za-z_]*)*)*\.(%s)\[(\*|\d+(:\d+)?)\]$' % '|'.join(compList.split()), name):
            return True
    return False

def isValidVertName (name):
    return isValidComponentName(name, compList='vtx')

def isValidEdgeName (name):
    return isValidComponentName(name, compList='e')

def isValidFaceName (name):
    return isValidComponentName(name, compList='f')

def isValidPointObjectName (name):
    "Returns whether or not passed in string is a valid single vertex, control vertex, or edit point name."
    return isValidComponentName(name, compList='cv ep vtx')

def stringifySelectedCurve ():
    # print out data of selected curve for use in recreating it, centered in the world
    curve = cmds.ls(selection=True)[0] # presumes you've selected a curve - don't let it down!
    curvepos = cmds.xform(curve, query=True, worldSpace=True, translation=True)
    print "%s_data = '''" % curve
    for cv in cmds.ls('%s.cv[*]' % curve, flatten=True):
        print ' '.join(['%f' % f for f in [a - b for a, b in zip(cmds.pointPosition(cv), curvepos)]])
    print "'''"
    print 'xmirr = 1 # -1 to mirror in x'
    print "cmds.curve(degree=1, name='%s', point=[(x*xmirr,y,z) for x,y,z in zip(*[iter([float(f) for l in %s_data.split('\\n') if l for f in l.split()])]*3)])" % (curve, curve)

@multiselect
def getComponentNumFromName (target=None):
    # TODO: look at returning numbers from non-existant names
    if isValidComponentName(target):
        return int(re.search('\[(\d*)\]', target).groups(0)[0])
    return None

@multiselect
def component2mesh (target=None):
    if isValidComponentName(target):
        return re.search('^\w*', target).groups(0)[0]
    return None

def mesh2verts (mesh):
    return cmds.ls('%s.vtx[*]' % mesh, flatten=True)

def mesh2edges (mesh):
    return cmds.ls('%s.e[*]' % mesh, flatten=True)

def mesh2faces (mesh):
    return cmds.ls('%s.f[*]' % mesh, flatten=True)

def edge2verts (edge, flatten=True):
    return cmds.ls(cmds.polyListComponentConversion(edge, fromEdge=True, toVertex=True), flatten=flatten)

def edge2faces (edge, flatten=True):
    return cmds.ls(cmds.polyListComponentConversion(edge, fromEdge=True, toFace=True), flatten=flatten)

def face2verts (face, flatten=True):
    return cmds.ls(cmds.polyListComponentConversion(face, fromFace=True, toVertex=True), flatten=flatten)

def face2edges (face, flatten=True):
    return cmds.ls(cmds.polyListComponentConversion(face, fromFace=True, toEdge=True), flatten=flatten)

def vert2edges (vert, internal=False, flatten=True):
    return cmds.ls(cmds.polyListComponentConversion(vert, fromVertex=True, toEdge=True, internal=internal), flatten=flatten)

def vert2faces (vert, flatten=True):
    return cmds.ls(cmds.polyListComponentConversion(vert, fromVertex=True, toFace=True), flatten=flatten)

def vert2SurroundingVerts (vert):
    return list(set(face2verts(vert2faces(cmds.ls(vert)))) - set(cmds.ls(vert)))


class Matrix (object):
    "Extremely weak excuse for a matrix class stores position, rotation, and scale values, each as a length-3 tuple."
    def __init__ (self, position=None, rotation=None, scale=None):
        self.setPosition(position)
        self.setRotation(rotation)
        self.setScale(scale)

    def getPosition (self):
        return self.position

    def setPosition (self, position):
        self.position = resolveXYZPosition(position)

    def getRotation (self):
        return self.rotation

    def setRotation (self, rotation):
        if isXYZIterable(rotation):
            self.rotation = rotation
        else:
            self.rotation = (0, 0, 0)

    def getScale (self):
        return self.scale

    def setScale (self, scale):
        if isXYZIterable(scale):
            self.scale = scale
        else:
            self.scale = (1, 1, 1)


def matrixReparent (matrix, sourceNode, targetNode):
    # TODO: Finish this!
    """
    Takes Matrix instance and source/target Maya nodes.
    Returns matrix under target with same pos/rot/scale
    as supplied matrix under source.
    """
    self.vec = resolveXYZPosition(pos)

def scaleCircle (circle=None, scale=1):
    if not circle:
        circle = cmds.ls(selection=True)[0]
    if isCurve(circle):
        eps = cmds.ls('%s.ep[*]' % circle, flatten=True)
        for ep in eps:
            scaledUnitVec = gmath.scaleVector(gmath.unitizeVector(cmds.pointPosition(ep, local=True)), scale)
            cmds.xform(ep, translation=scaledUnitVec)


def pointOnCurveAtAxisValue (curve, axisValue, axis='x', threshold=0.001):
    """
    Takes a curve and a value along an axis.
    Returns point on curve that's closest along that axis.
    Closest point along axis is NOT closest point on curve.
    """
    selList = cmds.ls(selection=True)
    axis = 'xyz'.index(axis)

    cmds.select('%s.u[0]' % curve)
    curveStart = cmds.ls(selection=True)[0]
    curveStartU = float(re.search('\[(.*)\]', curveStart).group(1))
    curveStartPos = cmds.pointPosition()

    cmds.select('%s.u[99999]' % curve)
    curveEnd = cmds.ls(selection=True)[0]
    curveEndU = float(re.search('\[(.*)\]', curveEnd).group(1))
    curveEndPos = cmds.pointPosition()

    lowerPos = curveStartPos
    upperPos = curveEndPos
    lowerVal = curveStartPos[axis]
    upperVal = curveEndPos[axis]
    if curveStartPos[axis] > curveEndPos[axis]:
        lowerPos = curveEndPos
        upperPos = curveStartPos
        lowerVal = curveEndPos[axis]
        upperVal = curveStartPos[axis]

    if axisValue <= lowerVal:
        cmds.select(selList, replace=True)
        return lowerPos

    if axisValue >= upperVal:
        cmds.select(selList, replace=True)
        return upperPos

    currentU = curveStartU
    currentPos = curveStartPos
    step = (curveEndU - curveStartU) / 2.0

    i = 0
    while abs(currentPos[axis] - axisValue) > threshold:
        i += 1
        currentU += step
        step *= 0.5
        cmds.select('%s.u[%f]' % (curve, currentU))
        currentPos = cmds.pointPosition()
        if step > 0:
            if (axisValue - currentPos[axis]) < 0:
                step *= -1
        if step < 0:
            if (currentPos[axis] - axisValue ) < 0:
                step *= -1

    cmds.select(selList, replace=True)
    return currentPos
