import re

import res
import hier

reload(hier)


class HierBones (hier.HierString):
    """
    Create a visual depiction of your hierarchy with spaced/tabbed names.
    These names are unimportant and should serve merely (mostly) as UIDs.
    Number of whitespace characters is non-critical, provided they match.
    Pre/post aligners for joint creation are specified around the joints.
    Use dashes around UIDs to separate their pre/post aligners from them.
    On either side of a dash-surrounded UID use a name or special symbol.
    If you use a name, it must be a name from elsewhere in the hierarchy.
    Align-hierarchy special symbols include: < (parent), > (first child).
    Align-direction symbols: fblrud (front, back, left, right, up, down).
    Other options: m (mirror - joint, and its children will be mirrored).
    It's an error if only one side of a name is dashed; use both or none.
    If a node doesn't need alignment, surround it with dashes or nothing.
    A node surrounded by dashes or nothing will be created world-aligned.

    Call getExampleHierBonesString method for an example.
    """

    def __init__ (self, hierStr):
        super(HierBones, self).__init__(hierStr)

        for node in self.hier:

            # split joint names from any surrounding alignments
            nameParts = node['node'].split('-')

            if len(nameParts) not in (1, 3):
                raise NameError, 'bad name "%s" - name must be surrounded by dashes, or nothing' % node['node']

            # create alignment keys, all set to None
            node['preAligner'] = None
            node['postAligner'] = None
            node['preOff'] = None
            node['postOff'] = None

            # extract name from nameParts and set pre/post aligners/offsets
            if len(nameParts) == 3:
                pre, name, post = nameParts
                node['node'] = name

                # TODO: axisize - currently presumes +Y up, +Z forward, +X left world/character setup
                alignOffs = {'u':(0,1,0), 'd':(0,-1,0), 'l':(-1,0,0), 'r':(1,0,0), 'b':(0,0,1), 'f':(0,0,-1)}

                # preAligner symbol '<' means parent
                if pre == '<':
                    node['preAligner'] = node['parent']
                elif pre in alignOffs:
                    node['preOffset'] = alignOffs[pre]

                # postAligner symbol '>' means first child
                if post == '>':
                    node['postAligner'] = node['children'][0]
                elif post in alignOffs:
                    node['preOffset'] = alignOffs[post]

            # no pre/post aligners; reassign name to node
            elif len(nameParts) == 1:
                node['node'] = nameParts[0]

    def getNodeJointName (self, node):
        '''
        Takes a node from self.hier and converts it to
        the string name used for the joint.
        '''
        # TODO: should use naming class eventually

    def getJointsPositions (self):
        '''
        Returns a dict with positions of joints or layout manips.
        '''

    def setJointsPositions (self, jointPos):
        '''
        Pass in a dict with joint names and xyz iterable positions.
        '''

    def createJoints (self):
        '''
        Create joints based on the names in the hierarchy.
        '''

    def parentJoints (self):
        '''
        Parents up all joints based on hier connections.
        '''

    def convertJointsToLayout (self):
        '''
        Convert joints back to layout manipulators for editing.
        '''
        for node in self.hier:
            print node

    def convertLayoutToJoints (self):
        '''
        Converts layout manipulators into joints.
        '''

    def getBoneHierInfo (self):
        '''
        Makes it a bit easier to view the hier dict by replacing the recursive
        references with string names of the nodes to which they point. Mostly
        for viewing/output purposes. Returns a list of pointers.
        '''
        info = []
        contentious = 'parent', 'children', 'preAligner', 'postAligner'
        for node in self.hier:
            simpleProps = [(key, node[key]) for key in node.keys() if key not in contentious]
            complexProps = [(key, node['node'] if 'node' in node else None) for key in node.keys() if key in contentious]
            info.append(dict(simpleProps + complexProps))
        return info

def getExampleHierBonesString ():
    return '''
    jntType = def ikj fkj jnt tmp
    mirror = m
    side = s
    -root->
        <-backbone->
            <-armBase->
                <-neck->
                    head
                clavicle m s*
                    wrist-shoulder->
                        <-elbow->
                            palm<-wrist->
                                palm tmp
                                finger
        hips
            ankle-hip-> m s*
                <-knee->
                    <-ankle->
                        <-ball->
                            toe
    '''

