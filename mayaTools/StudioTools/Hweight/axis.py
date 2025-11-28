import py
import ob

reload(py)
reload(ob)


class Axis (tuple):
    """
    Allows for adding properties to vector tuple.
    """
    pass


class Axes (object):
    '''
    Defines properties of a 3-space cartesian system in terms
    of directions relevant to, e.g., character or vehicle
    rigging and animation. Removes the need to remember axes by
    unmemorable letters. Tools written entirely under this
    system gain the ability to rebuild things along any axis
    without any code modification, simply by redefining axes.
    '''

    # perceptual direction setup (DO NOT EDIT)
    DIRNAMES = 'left right up down forward backward'.split()
    DIRALIAS = {
            'up':('u','up'),
            'down':('d','dn','down'),
            'left':('l','lf','left'),
            'right':('r','rt','right'),
            'forward':('f','fw','forward'),
            'backward':('b','bk','backward'),
            }
    DIROPPS = dict([(direc, o) for direc, o in py.divSeq(DIRNAMES, reflect=True)])
    DIRVECS = {'xpos':(1,0,0), 'xneg':(-1,0,0), 'ypos':(0,1,0), 'yneg':(0,-1,0), 'zpos':(0,0,1), 'zneg':(0,0,-1)}

    def __init__ (self,
            x='left',
            y='up',
            z='forward',
            lAffix='l',
            rAffix='r',
            ):
        self.axes = {}
        self.defineAxes(x, y, z)
        self.defineSideAffixes(lAffix, rAffix)

    def __getattr__ (self, attr):
        '''
        Allows for many ways to express perceptual
        axis directions, like d, dn, down, and DN.
        '''
        direc = self.getDirFromAlias(attr)
        if direc:
            return getattr(self, direc)

    def getDirFromAlias (self, alias):
        '''
        Maps abbreviated versions of perceptual directions
        to their longer names (e.g. 'bk' returns 'backward').
        '''
        alias = alias.lower()
        for direc in self.DIRALIAS:
            if alias in self.DIRALIAS[direc]:
                return direc

    def validateDirections (self, x, y, z):
        '''
        Mostly for internal use by class instance.
        Raises various errors if input directions are invalid.
        '''
        dirs = set([n.lower() for n in x, y, z])

        # check uniquity of user-specified directions
        if len(dirs) != 3:
            raise ValueError, 'must provide unique names for xyz directions, got (%s)' % ', '.join((x, y, z))

        # check existence of user-specified directions
        for direc in dirs:
            if direc not in self.DIROPPS:
                raise KeyError, 'direction "%s" not in recognized list (%s)' % (direc, ', '.join(self.DIROPPS))

        # check uniquity of user-specified axes
        for direc in self.DIROPPS:
            if direc in dirs:
                if self.DIROPPS[direc] in dirs:
                    raise ValueError, 'cannot specify both "%s" and "%s" (same axis)' % (direc, self.DIROPPS[direc])

    def defineAxes (self, x='left', y='up', z='forward'):
        '''
        Set which direction each of the 3 POSITIVE axes denotes.

        Example:
        (x='left', y='up', z='forward')

        Valid values:
        'left' or 'right', 'up' or 'down', 'forward' or 'backward'

        You may use any value for any axis, e.g. x may be 'up'
        or 'left' or 'forward', but it is an error to use both
        directions from a single axis. If x is 'up,' neither y
        nor z may be 'down'.
        '''

        # raise errors on invalid input
        self.validateDirections(x, y, z)

        # set direction and its opposite for each axis
        for axis, direc in zip('xyz', (x,y,z)):
            setattr(self, axis, {
                    'pos':
                        {
                        'dir':direc,
                        'vec':self.DIRVECS['%spos' % axis],
                        },
                    'neg':
                        {
                        'dir':self.DIROPPS[direc],
                        'vec':self.DIRVECS['%sneg' % axis],
                        },
                })

            # set this direction's positive direction
            p = Axis(self.DIRVECS['%spos' % axis])
            p.axis = axis
            p.sign = '+'
            p.direc = direc
            p.name = '+%s' % axis
            setattr(self, direc, p)

            # set this direction's negative direction
            n = Axis(self.DIRVECS['%sneg' % axis])
            n.axis = axis
            n.sign = '-'
            n.direc = self.DIROPPS[direc]
            n.name = '-%s' % axis
            setattr(self, self.DIROPPS[direc], n)

            # make it easy to get the opposite direction
            p.opp = n
            n.opp = p

    def defineSideAffixes (self, left='l', right='r'):
        '''
        Affixes (i.e. prefixes, infixes, suffixes) are logical
        atoms of a word. Side affixes are used when a side-based
        item needs to build up its name with the appropriate word
        or letter, as in ik_r_arm, or left_hip_joint.
        '''
        self.lAffix = self.leftAffix = 'l'
        self.rAffix = self.rightAffix = 'r'

    def isXOfOrigin (self, item, compareAxis):
        '''
        Mostly for internal use. Takes a length-3 sequence of numbers
        with all but one being 0. Compares signs to see if item is on
        the side of the specified axis.
        '''
        # TODO: make this work in relation to any vector, not just origin (?)
        a, i = [(a, i) for a, i in zip(compareAxis, ob.getWSPos(item)) if a][0]
        if a < 0:
            return i < 0
        if a > 0:
            return i > 0
        return False

    def isAbove (self, item):
        'Returns true if the passed item is left of the origin.'
        return self.isXOfOrigin(item, self.UP)

    def isBelow (self, item):
        'Returns true if the passed item is left of the origin.'
        return self.isXOfOrigin(item, self.DN)

    def isOnLeft (self, item):
        'Returns true if the passed item is left of the origin.'
        return self.isXOfOrigin(item, self.LF)

    def isOnRight (self, item):
        'Returns true if the passed item is right of the origin.'
        return self.isXOfOrigin(item, self.RT)

    def isInFront (self, item):
        'Returns true if the passed item is left of the origin.'
        return self.isXOfOrigin(item, self.FW)

    def isBehind (self, item):
        'Returns true if the passed item is left of the origin.'
        return self.isXOfOrigin(item, self.BK)


# FIXME: possible hack(?) - creates a singleton that all modules can share
AXES = Axes()

