import pymel.core

try:
    import maya.cmds as cmds
except ImportError:
    print 'WARNING: maya.cmds module not found - some functionality may be broken.'

import gmath
import ob

reload(gmath)
reload(ob)


# character part default names
PROP_CONSTRAINTPOINT = 'piv_prop'
PAT_PROPHAND = 'zero_piv_%s_ikArmPosPropHand'


def attachProp (propAttachNode, propNode):
    '''
    Pass in a prop attach node (e.g. an HPJ joint), and a prop node,
    (typically a top-level transform of a referenced prop).  Prop
    node is constrained to prop attach node, sans maintainOffset, and
    attributes are [created if absent, then] connected to form a
    persistent link that will persist across file saves and loads,
    and can be easily rediscovered by tools later.
    '''
    # convert inputs to pymel objects
    propAttachNode = pymel.core.PyNode(propAttachNode)
    propNode = pymel.core.PyNode(propNode)
    # add 'props' attr to prop attach node if absent
    if not propAttachNode.hasAttr('props'):
        propAttachNode.addAttr('props', multi=True)
    # add 'propParent' attr to prop node if absent
    if not propNode.hasAttr('propParent'):
        propNode.addAttr('propParent')
    # get number of props already attached, so we can 'append' past that
    index = propAttachNode.props.get(size=True)
    # create persistent connection from prop attach node to prop node
    propAttachNode.props[index] >> propNode.propParent

def getAttachedProps (propAttachNode):
    '''
    Follows 'props' node connections and returns a list of
    any and all prop nodes it finds as pymel nodes, else [].
    '''
    # get prop attach node as a pymel object
    propAttachNode = pymel.core.PyNode(propAttachNode)
    try:
        return propAttachNode.props.listConnections()
    except:
        return []

def detachProp (propNode):
    propNode = pymel.core.PyNode(propNode)
    propAttachNode = propNode.propParent.listConnections()[0]


class Prop (object):

    def __init__ (self, path, charPart):
        self.path = path
        self.pat_propName = 'prop%s'
        self.name_ref = self.path.split('/')[-1].split('.')[0]
        if ':' in charPart:
            self.ns_char = charPart.split(':')[0] + ':'
        else:
            self.ns_char = ''

    def reference (self):
        sel = cmds.ls(selection=True)
        num = 0
        while cmds.objExists(self.pat_propName % str(num)):
            num += 1
        self.name_prop = self.pat_propName % str(num)
        self.ref_prop = cmds.file(
                self.path,
                type='mayaBinary',
                reference=True,
                namespace=self.name_ref,
                groupReference=True,
                groupName=self.name_prop,
                options='v=0',
                preserveReferences=True,
                loadReferenceDepth='all',
                )
        self.grp_prop = cmds.ls(self.name_prop)[0]
        self.refNode = cmds.referenceQuery(self.ref_prop, referenceNode=True)
        self.ns_prop = cmds.listRelatives(self.grp_prop, children=True)[0].split(':')[0] + ':'
        cmds.move(0, 0, 0, '%s.scalePivot' % self.grp_prop, '%s.rotatePivot' % self.grp_prop)
        cmds.select(sel)

    def unreference (self):
        sel = cmds.ls(selection=True)
#        cmds.file(self.ref_prop, unloadReference=True)
        cmds.file(self.ref_prop, removeReference=True)
        cmds.delete(self.grp_prop)
        self.name_prop = None
        self.grp_prop = None
        self.refNode = None
        self.ns_prop = None
        cmds.select(sel)

    def constrain (self, constrainTo=PROP_CONSTRAINTPOINT):
        sel = cmds.ls(selection=True)
        cmds.parentConstraint('%s%s' % (self.ns_char, constrainTo), self.grp_prop)
        cmds.select(sel)

    def constrainHands (self, pat_propHand=PAT_PROPHAND, pat_target='ctrl_%s_ikArmTarget', char_sides='lr', prop_sides='lr'):
        sel = cmds.ls(selection=True)
        for char_side, prop_side in zip(char_sides, prop_sides):
            handTarg =  self.ns_prop + pat_target % prop_side
            if cmds.objExists(handTarg):
                propHand = self.ns_char + pat_propHand % char_side
                if cmds.objExists(propHand):
                    cmds.parentConstraint(handTarg, propHand)
                else:
                    print 'prop hand not found in char for side: %s - skipping' % char_side
            else:
                print 'no hand target in prop for side: %s - skipping' % prop_side
        cmds.select(sel)



def toggleHeroProp(path, charPart=None, propObject=None):
    if propObject:
        oldPath = propObject.path
        if cmds.objExists(propObject.grp_prop):
            propObject.unreference()
            if oldPath == path:
                return None
    if not charPart:
        try:
            charPart = cmds.ls(selection=True, flatten=True)[0]
        except:
            raise Exception('Please select any part of one character before attempting to reference a prop.')
    prop = Prop(path, charPart)
    prop.reference()
    prop.constrain()
    prop.constrainHands()
    return prop

