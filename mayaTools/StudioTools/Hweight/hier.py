import re

try:
    import maya.cmds as cmds
except ImportError:
    print 'WARNING: maya.cmds module not found - some functionality may be broken.'

import ui

reload(ui)


class HierString (object):
    """
    Provides functionality based on a visual representation of a hierarchy
    passed in as a whitespace-indented, multiline string.

    Here is an example of a multiline hierarchy string of cat taxonomy, which
    can be passed into and parsed by this class.

    hierarchy = '''
    safe = s
    Carnivora
        Felidae
            Leopardis
                Ocelot
                Lynx
                    Bobcat
                    Puma
                        Cougar
                        Cheetah
                    Felis
                        Jungle_cat
                        African_wild_cat
                        European_wild_cat
                        Domestic_cat s
            Panthera
                Tiger
                Leopard
                Lion
                Jaguar
        Canidae
    '''

    NAMES

    Spaces are not allowed in names, as this seeks to be an extremely small
    format, free of virtually all syntax. Spaces delimit names, flags, and
    identifiers. You are free to do what you want with the 'node' key in the
    hier list dict after parsing. In the example below, names like Jungle_cat
    could swap their underscores with spaces after instantiation (and thus,
    post-parsing).  Derived classes can do whatever they want in this fashion,
    provided parsing happens over a set of names that have no spaces.

    Names must be unique, as again, the entire concept here is to create the
    most compact format possible. If a structure needs to balloon with
    duplicate naming (e.g. left and right halves of a body), it might as well
    be a simple dictionary or JSON structure (or allow this restriction to
    inspire: define one half of the body and define mirror points via flags).

    INDENTATION

    Blank lines and any global left-side padding (e.g. indentation level due to
    where the multiline string sits) will be ignored. The class instance will
    contain a list of dictionaries in .hier, each pertaining to a line of the
    originally submitted hierarchy string in order, and each having 'parent'
    and 'children' keys, creating a kind of doubly-linked list which represents
    the hierarchy.

    Each dict will also have an indent key containing a count of the original
    indent level (e.g. 12 if there were 12 tabs or spaces preceding that
    element), and a level, indicating its level in the hierarchy (0-based).

    USERVARS

    Preceding the hierarchy lines in the multiline string, you may have any
    number of user variable lines. These are in the following forms:

        boolvar = flag
        multivar = flagA flagB flagC

    All of these names can be changed. boolvar and multivar are the names of
    the uservars here, and every node in the hierarchy will end up with these
    names as keys in its dictionary. The flags that follow, and their use in
    the hierarchy determine how the values are set on the nodes.

    If you assign only one flag, the variable becomes a boolean. If you assign
    several, space-separated flags, it becomes a multiple-choice uservar, with
    the first flag as the default value. If you don't use a bool flag anywhere
    in your hierarchy, all nodes will have that uservar set to False. If you
    don't use any multi flags, all nodes will have that flag set to the first
    flag in that uservar's list. If you add a bool flag after any element in
    the hierarchy string, that uservar will be set to True for its resulting
    node. If you list any of the flags from a multi uservar, it will be
    assigned to that node's uservar.

    USERVAR FLAG RECURSION

    If you add a * immediately after any flag in the hierarchy section, it
    becomes recursive, and will share its value with all of its children.  At
    any point (on any child), you may list the flag again, sans * to
    discontinue the recursion after that node. In the case of multi, if you
    list a different flag, sans *, that flag will be set on that node's
    uservar, and the recursion will terminate. If, while recursion is in
    effect, you use the same, or a different flag with a * postfix, recursion
    will continue, unaffected.

    IDENTIFIERS

    Any hierarchy line can end with an identifier. An identifier is simply a
    colon followed by any number of non-space characters. The first colon will
    be stripped, but it's possible to use, e.g. ::name, which will result in
    :name as the resolved identifier.
    """

    def __init__ (self, hierStr):
        self.hierStr = hierStr
        self.parse()

    # FIXME: hier should contain class instances that can be queried for properties, which return None if not there (instead of errors)

    def parse (self):
        # separate multiline input into lines; skip all-whitespace lines
        lines = [x.rstrip() for x in re.findall('[^\n\r]*', self.hierStr) if re.search('\S', x)]

        # extract/handle user variable lines
        firstHierLine = 0
        userVars = {}
        userVarsByFlag = {}
        for line in lines:
            if '=' in line:
                firstHierLine += 1 # first hierarchy line is after this uservar line
                lineParts = line.split() # tokenize the line
                userVar = lineParts[0] # uservar is the bit before the "="
                userVars[userVar] = {} # uservar dict
                userVars[userVar]['flags'] = lineParts[2:] # store flags; skip "=" char at index 1

                # flag count determines uservar type (1: bool, >1: multi)
                userVars[userVar]['type'] = 'bool' if len(userVars[userVar]['flags']) == 1 else 'multi'

                # create inverse dict of flags pointing back to uservars
                for flag in userVars[userVar]['flags']:
                    # get pointers back to uservar from flags
                    userVarsByFlag[flag] = userVars[userVar]
            else:
                break # no more user variable lines
        self.userVars = userVars

        # discard user variable lines
        lines = lines[firstHierLine:]

        # shrink indents
        indents = []
        for line in lines:
            indent = re.search('^\s*', line)
            if indent:
                indents.append(len(indent.group()))
            else:
                indents.append(0)
        levels = dict([(b, a) for a, b in enumerate(sorted(set(indents)))])
        for i in xrange(len(lines)):
            lines[i] = {'node':lines[i].strip(), 'indent':indents[i], 'level':levels[indents[i]], 'parent':None, 'children':[]}
        self.lines = lines
        self.indents = indents
        self.levels = levels

        # create hierarchy of pointers
        hier = lines
        # search backward from each node to find/connect with parent
        for i in xrange(1, len(hier)):
            for j in xrange(i-1, -1, -1):
                if hier[i]['level'] - hier[j]['level'] == 1:
                    hier[j]['children'].append(hier[i])
                    hier[i]['parent'] = hier[j]
                    break

        # for storing recursing userVars
        recurVars = {}

        # parse hierarchy string and set user variables
        for node in hier:

            # kill recursion on uservars at current node level or higher
            recurDel = []
            for recurVar in recurVars:
                if node['level'] <= recurVars[recurVar]['level']:
                    recurDel.append(recurVar)
            for recurVar in recurDel:
                del recurVars[recurVar]

            atoms = node['node'].split() # lex the line

            # extract any identifier (e.g. :target or :nameNode)
            if atoms[-1].startswith(':'):
                node['ident'] = atoms[-1][1:]
                atoms = atoms[:-1]
            # extract name portion; everything else as user flags
            name, userFlags = atoms[0], atoms[1:]
            # set the name portion back as the node name
            node['node'] = name
            # remove duplicate flags
            userFlags = list(set(userFlags))

            # create or terminate recursing values as appropriate
            for userFlag in userFlags:
                if userFlag.endswith('*'):
                    # strip the * from the flag
                    flag = userFlag.rstrip('*')
                    userFlags[userFlags.index(userFlag)] = flag
                    # begin flag recursion on uservar
                    recurVars[flag] = {
                            'flag':flag,
                            'level':node['level'], # recursion end level
                            }
                else:
                    # check if this flag's uservar is recursing
                    if userFlag in recurVars:
                        # kill the recursion
                        del recurVars[userFlag]

            # set the uservars values for the node
            for userVar in userVars:
                # loop through all the flags in the uservar
                for flag in userVars[userVar]['flags']:
                    # if the flag is in the current node's userflags
                    if flag in userFlags:
                        # assign either True for bool, or the given flag for multi
                        if userVarsByFlag[flag]['type'] == 'bool':
                            node[userVar] = True
                        else:
                            node[userVar] = flag
                    # if the flag is in recurvars
                    elif flag in recurVars:
                        # assign either True for bool, or the given flag for multi
                        if userVarsByFlag[flag]['type'] == 'bool':
                            node[userVar] = True
                        else:
                            node[userVar] = recurVars[flag]['flag']
                    # if the flag isn't anywhere
                    else:
                        # assign either False for bool, or the default flag for multi
                        if userVarsByFlag[flag]['type'] == 'bool':
                            node[userVar] = False
                        else:
                            node[userVar] = userVars[userVar]['flags'][0]

        self.hier = hier

    def getIdents (self):
        """
        Returns a dict of node dicts with identifier flags (see
        documentation on HierString). Keys are the ident names.
        Values are the related node dicts.
        """
        return dict([(node['ident'], node) for node in self.hier if 'ident' in node])

    def getBoolNodes (self, boolean, isTrue=True):
        """
        Returns a list of node dicts in a given bone hierarchy
        with the given boolean set to True, or optionally False.
        """
        return [node for node in self.hier if (node[boolean] and isTrue) or (not node[boolean] and not isTrue)]


class Hier (object):
    def __init__ (self):
        """creates the hierarchy's root level list"""
        self.parent = None # as elements are added and shuffled, this must be updated to reflect the parent instance
        self.children = [] # the children of this object are in here

    def add (self):
        """add new child to the element"""
        newchild = Hier()
        newchild.parent = self
        self.children.append(newchild)
        return newchild

    def getRoot (self):
        """returns the highest element in the hierarchy"""
        parent = self
        while parent.parent != None:
            parent = parent.parent
        return parent

    def getDepth (self):
        """returns the depth of the calling node"""
        parent = self
        depth = 0
        while parent.parent != None:
            depth += 1
            parent = parent.parent
        return depth

    def spider (self, callback=None):
        """recursive function that crawls from instance down through all children firing off callback for each"""
        callback(self)
        for child in self.children:
            child.spider(callback)

    def spiderAll (self, callback):
        """calls spider recursion with callback, but from the top node in the instance's hierarchy"""
        self.getRoot().spider(callback)

    def printTree (self, tabwidth=2):
        """example of spidering recursively down hierarchy while printing its nodes"""
        def callback (node):
            level = node.getDepth()
            print ' ' * tabwidth * level, node
        self.spider(callback)


class MayaHier (Hier):
    def __init__ (self, parent=None, window=True):
        super(MayaHier, self).__init__()
        if window:
            self.window = ui.Window('mayaHierWin', 'Maya Hier')
            self.createUI(self.window.window)
            self.window.show()
        else:
            self.createUI(parent)

    def add (self):
        super(MayaHier, self).add()
        self.sortBin = self.binList.add()
        return self.sortBin

    def createUI (self, parent=None):
        self.binList = ui.SortableBinList(parent)
