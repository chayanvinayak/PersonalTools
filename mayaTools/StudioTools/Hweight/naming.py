import re

import axis

axes = axis.AXES


class Name (object):
    '''
    Stores a string name for reuse by reference.
    '''

    def __init__ (self, name):
        self.name = name

    def __repr__ (self):
        return self.name

    def __str__ (self):
        return self.name


class Names (object):
    '''
    Stores Name instances for purposes of reuse.
    '''

    def __init__ (self):
        self.__dict__['names'] = {}

    def hasName (self, name):
        return name in self.names

    def addName (self, varName, name):
        if not self.hasName(name):
            self.names[varName] = Name(name)

    def delName (self, name):
        if self.hasName(name):
            del self.names[name]

    def __setattr__ (self, varName, name):
        self.__dict__['names'][varName] = Name(name)

    def __getattr__ (self, varName):
        if varName in self.__dict__['names']:
            return self.__dict__['names'][varName]

    def __getitem__ (self, item):
        if item in self.__dict__['names']:
            return self.__dict__['names'][item]


def format (string, dic):
    '''
    Replaces curly-brace-surrounded words in string with
    matching key values from supplied dict.  This is an
    extremely simplified version of Python 2.6's format
    command, which works in earlier versions of Python.
    '''
    for key in dic:
        string = string.replace('{%s}' % key, dic[key])
    return string


class Pattern (object):

    def __init__ (self, pattern_center, pattern_side):
        """
        Use patterns like 'jnt_[side]_[name]' and 'jnt_[name]'
        - with keys matching future dict properties - in brackets.
        """
        self.patterns = {'center':pattern_center, 'side':pattern_side}

    def isSide (self, props):
        """
        Callback for getName (override as necessary) - receives
        props list, must decide from it if part is side or center.
        """
        if 'side' in props:
            if props['side']:
                return True
        return False

    # TODO: handle formatting side properly? (e.g. resolve 'left', 'lf', 'L', etc., to 'l')

    def getName (self, props):
        """
        Pass in dict of object's properties containing keys that
        match replaceable, bracketed strings in instance pattern.
        """
        pattern = self.patterns['side' if self.isSide(props) else 'center']
        name = pattern # name is working copy of pattern; we'll replace bracketed terms in name with their matching prop values
        terms = [term[1:-1] for term in re.findall('\[[^\]]*\]', name)] # get list of bracketed terms from name, sans brackets
        if not terms: # no bracketed terms to replace, we're done; return unadulterated pattern (should never happen, really)
            return name
        for term in terms:
            if props[term]:
                name = name.replace('[%s]' % term, props[term]) # replace bracketed term with its matching prop value
            else:
                return None # fail on unmatched term
        if set(name).intersection(set('[]')): # fail on remaining bracketed terms
            return None
        return name


class Convention (object):

    def __init__ (self):
        self.patterns = {}

    def createPattern (self, name, pattern_center, pattern_side):
        if name not in self.patterns:
            self.patterns[name] = Pattern(pattern_center, pattern_side)

    def addPattern (self, name, pattern):
        if name not in self.patterns:
            self.patterns[name] = pattern

    def getName (self, name, props):
        return self.patterns[name].getName(props)

