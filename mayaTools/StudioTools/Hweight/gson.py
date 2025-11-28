import re
import string

try:
    import json
except ImportError:
    try:
        import simplejson as json
    except:
        # json module added in Python 2.6 (unavailable in Maya 2008/Python 2.5)
        print 'WARNING: could not import json module - some functionality will be unavailable'


def getJSONFile (filepath):
    f = open(filepath)
    data = json.loads(f.read())
    f.close()
    return data

def putJSONFile (filepath, data):
    f = open(filepath, 'w')
    f.write(json.dumps(data))
    f.close()


class Blob (dict):

    def __init__ (self, *args, **kwargs):
        super(dict, self).__init__(*args, **kwargs)
        self.update(*args, **kwargs)

    def __getattr__ (self, key):
        return self[key]

    def __setattr__ (self, key, val):
        self[key] = val

    def dumps (self):
        return json.dumps(self)

    def pretty (self):
        print json.dumps(self, indent=4)


def compare (reference, target, **kwargs):
    '''
    Treat reference object as a schema by which to evaluate the contents of target object.
    '''
    # TODO: make this work
    if 'path' in kwargs:
        path = kwargs['path']
    else:
        path = ''
    diffs = []
    if type(reference) == dict:
        for key in reference.keys():
            if key in target:
                print 'comparing %s' % key
                diffPaths = compare(reference[key], target[key], path=path + '.%s' % key if path else path)
                if diffPaths:
                    for diff in diffPaths:
                        diffs += path
    return diffs


def search (GSONObject, paths, **kwargs):
    '''
    Allows searching of nested dict structures via string patterns.
    Returns a sorted list of tuples in (path, object) format.
        Path returned is in search's "paths" argument format.
    Returns an empty list if none found.

    SAMPLE DICT (REFER TO THIS FOR ALL THE PATH/WILDCARD EXAMPLES BELOW)
    {'a1': {'a2': {'a3': {}, 'b3': {}}, 'b2': {'a3': {}, 'b3': {'a4': {}, 'b4': {}, 'c4': {}}, 'c3': {}}}}

    SAMPLE DICT, TIDIED
    {
        "a1": {
            "a2": {
                "a3": {},
                "b3": {}
            },
            "b2": {
                "a3": {},
                "b3": {
                    "a4": {},
                    "b4": {},
                    "c4": {}
                },
                "c3": {}
            }
        }
    }

    PATH LEVEL WILDCARDS

    * match anything
        a1/*/b3 returns a1/b2/b3 and a1/a2/b3

    PATH LEVEL OPERATORS

    / descend path
        a1/b2/c3 returns a1/b2/c3
    & search branching
        a1/a2&b2/b3 returns a1/a2/b3 and a1/b2/b3
    ^ first key
        a1/b2/^ returns a1/b2/a3
    $ last key
        a1/b2/$ returns a1/b2/c3
    > all but first key
        a1/b2/> returns a1/b2/b3 and a1/b2/c3
    < all but last key
        a1/b2/< returns a1/b2/a3 and a1/b2/b3
    ! invert match
        must be first character of term
        a1/!b2/a3 returns a1/a2/b3
        a1/b2/!b returns a1/b2/a3 and a1/b2/c3
        a1/2&!b/a returns a1/a2/a3 and a1/c2/a3
            ! doesn't negate other terms
            terms are separate match items (AND)

    REGEX NOTES AND SPECIAL OPERATORS

    path components are unbound regex terms by default
    a1/b2/.* is really .*a1.*/.*b2.*/.*
    ^a1$/^b2$/.* - manual edge-binding of a1 and b2

    = turns on path term edge-binding
        must be first character of path term
            (before !)
        =a1/b2/c3 resolves to a1/b2/c3
        a1/=b2/c3 resolves to .*a1.*/b2/c3
    ~ turns off path term edge-binding
        must be first character of path term
        =a1/~b2/=c3 resolves to a1/.*b2.*/c3
        =a1/b2/~c3 resolves to a1/b2/.*c3.*
    '''

    if type(paths) != list:
        paths = [paths]

    if 'pathTrail' in kwargs:
        pathTrail = kwargs['pathTrail']
    else:
        pathTrail = ''

    foundPaths = []

    for path in paths:

        # shift first element from path pattern
        pathParts = [x for x in path.split('/') if x]
        pathParts.reverse()
        nextLevel = pathParts.pop()
        pathParts.reverse()
        path = '/'.join(pathParts)

        if 'bindRegex' in kwargs:
            bindRegex = kwargs['bindRegex']
        else:
            bindRegex = False
        if nextLevel[0] in '=~':
            bindRegex = {'=':True, '~':False}[nextLevel[0]]
            nextLevel = nextLevel[1:]

        if len(nextLevel):

            # we'll use these sorted keys several times
            # TODO: seems it can error out here with no keys if fed wrong inputs
            gsonKeys = sorted(GSONObject.keys())

            # create a list of user-specified keys
            if nextLevel == '*':
                userKeys = gsonKeys
            elif nextLevel == '?':
                userKeys = gsonKeys
                path = '?'
            elif nextLevel == '^':
                userKeys = [gsonKeys[0]]
            elif nextLevel == '$':
                userKeys = [gsonKeys[-1]]
            elif nextLevel == '<':
                userKeys = gsonKeys[:-1]
            elif nextLevel == '>':
                userKeys = gsonKeys[1:]
            else:
                userKeys = []
                splitKeys = nextLevel.split('&')
                for gsonKey in gsonKeys:
                    for splitKey in splitKeys:
                        invert = False
                        if splitKey[0] == '!':
                            splitKey = splitKey[1:]
                            invert = True
                        if bindRegex:
                            splitKey = '^%s$' % splitKey
                        if (re.search(splitKey, gsonKey) is not None) != invert:
                            userKeys.append(gsonKey)
                            break

            for userKey in userKeys:
                if nextLevel == '?':
                    if GSONObject[userKey] == {}:
                        path = None
                    elif type(GSONObject[userKey]) != dict:
                        path = None
                if path:
                    newPathTrail = pathTrail + '/' + userKey if pathTrail else userKey
                    for dictPath in search(GSONObject[userKey], path, pathTrail=newPathTrail, bindRegex=bindRegex):
                        foundPaths.append(dictPath)
                else:
                    foundPaths.append((pathTrail+'/'+userKey if pathTrail else userKey, userKey, GSONObject[userKey]))

    uniqueFoundPaths = []
    for foundPath in foundPaths:
        if foundPath not in uniqueFoundPaths:
            uniqueFoundPaths.append(foundPath)

    return uniqueFoundPaths


class Dict (dict):
    '''
    dict subclass with integrated GSON search and hierarchy creation abilities.
    Pass a dict to have its dict hierarchy recursively regrown into the local
    instance. Non-dict values at any key/level are copied over outright.
    '''
    def __init__ (self, initDict=None):
        if initDict:
            self.growHierFromHier(initDict)

    def search (self, pathstr, **kwargs):
        return search(self, pathstr, **kwargs)

    def searchFlatHier (self, pathstr):
        '''
        Like search, but structures results as a dict wherein the keys are the
        GSON paths walked to the data, and the values are the data. Useful for
        saving out information in a more compact form. When read back in, the
        keys can be used by search to re-resolve the original paths.
        '''
        # TODO: new concept; test into the ground!
        return Dict(dict([(path, ref) for path, name, ref in self.search(pathstr)]))

    def growHierarchy (self, pathstr):
        '''
        Follows provided GSON path string as far as it can, creating any
        remaining path elements necessary (as new GSON dicts) to build out the
        entire, specified path. Returns a list of GSON references starting with
        the original dict object, and ending with the newest (terminal) object.
        pathstr must be a valid, absolute GSON path (no operators/wildcards).
        '''
        # TODO: new concept; test into the ground!
        # TODO: possibly allow wildcards, e.g. for creating hierarchy leaves in many places (via callbacks?)

        pathElements = [p for p in pathstr.split('/') if p]
        lev = self
        walkedPath = [lev]
        for elem in pathElements:
            if elem in lev:
                lev = lev[elem]
            else:
                lev[elem] = Dict()
                lev = lev[elem]
            walkedPath.append(lev)
        return walkedPath

    def growHierFromFlat (self, flatHier):
        '''
        Regrows the original hierarchy from flattened-hier search results.
        '''
        # TODO: new concept; test into the ground!
        # TODO: this last-path-part-as-key thing is trouble; fix it here and in related methods
        # TODO: argument to stop overwriting?
        for pathstr in flatHier:
            pathparts = [x for x in pathstr.split('/') if x]
            path, name = '/'.join(pathparts[:-1]), pathparts[-1]
            self.growHierarchy(path)[-1][name] = flatHier[pathstr]

    def growHierFromHier (self, hier):
        '''
        Similar to a dict update, but spiders the input dict hierarchy and
        recreates it in the local instance as a series of GSON Dict instances.
        NOTE: grown hierarchy shares references with input hier (NOT a copy).
        '''
        # TODO: new concept; test into the ground!
        # TODO: argument to stop overwriting?
        # TODO: copy leaf objects in lieu of pointers?
        for key in hier:
            if type(hier[key]) == dict:
                self[key] = Dict()
                self[key].growHierFromHier(hier[key])
            else:
                self[key] = hier[key]

    def deepCopy (self):
        '''
        Uses JSON functionality to cheaply and accurately create a deep copy.
        '''
        # TODO: allow for a skipPaths argument?
        return Dict(json.loads(self.dumps()))

    def compare (self, otherDict):
        '''
        Compares the current GSON instance to the passed-in instance.
        '''
        # TODO: all of this, and soon!
        pass

    def dumps (self, **kwargs):
        '''
        Returns a JSON dumps on the local instance.
        Passes keyword args to dumps (e.g. indent or sort_keys).
        '''
        return json.dumps(self, **kwargs)

    def loads (self, jsonString, **kwargs):
        '''
        Does a JSON loads of the input JSON string, then recursively recreates
        it as a series of GSON dicts in the current instance.
        Passes keyword args to loads.
        '''
        data = json.loads(jsonString, **kwargs)
        self.growHierFromHier(data)

    def pretty (self, **kwargs):
        '''
        Returns a prettified string of the current GSON object.
        Passes keyword args to dumps. It's an error to pass 'indent' arg.
        '''
        return self.dumps(indent=True, **kwargs)

    def prettyPrint (self, **kwargs):
        '''
        Simply prints out the results of prettifying the current GSON object.
        Passes keyword args to pretty. It's an error to pass 'indent' arg.
        '''
        print self.pretty(**kwargs)

    def __setattr__ (self, key, attr):
        self[key] = attr

    def __getattr__ (self, attr):
        if attr in self:
            return self[attr]

