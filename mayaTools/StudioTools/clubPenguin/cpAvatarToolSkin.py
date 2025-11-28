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
import ob

reload(py)
reload(gmath)
reload(ob)


def findRelatedSkinCluster (mesh):
    return mel.eval('findRelatedSkinCluster %s' % mesh)

def findAllSkins ():
    "Returns list of only skins associated with meshes - simply ls'ing for type 'skinCluster' returns things like curve skins."

    skins = []
    for mesh in cmds.ls(type='mesh'):
        skin = findRelatedSkinCluster(mesh)
        if skin:
            skins.append(skin)
    return skins


class AvatarSkin (object):
    "Provides copy/paste and save/load weights functionality."

    def __init__ (self, mesh=None, unbind=False):
        self.setMesh(mesh)
        self.infsUnordered = True # keeps track of whether infs list is ordered or not
        if mesh:
            self.findAll()
        if unbind:
            # useful for copying skin info off a mesh,
            # then unbinding it for editing, etc
            self.unbind()

    def setMesh (self, mesh):
        "Set the mesh this instance will discover skin info about."
        self.mesh = mesh

    def findAll (self):
        "Runs all find operations to discover every skin-based thing it can related to a skinned mesh."
        self.findSkin()
        self.findMeshVerts()
        self.findMeshVertPositions()
        self.findSkinInfluences()
        self.findSkinWeights()

    def findSkin (self):
        "Discovers and stores internally skin for specified mesh, or a 0-length string if mesh is not a skin."
        self.skin = mel.eval('findRelatedSkinCluster %s' % self.mesh) #TODO: pythonize this

    def findMeshVerts (self):
        "Discovers and stores an internal, flattened list of the verts that comprise the specified mesh."
        self.verts = cmds.ls('%s.vtx[*]' % self.mesh, flatten=True)

    def findMeshVertPositions (self):
        "Finds and stores the positions in space of the found verts."
        if not self.verts:
            self.findMeshVerts()
        self.vertPos = []
        for vert in self.verts:
            self.vertPos.append(cmds.pointPosition(vert, world=True))

    def findSkinInfluences (self):
        "Gathers up a list of the bones that influence a mesh in alphabetical order."
        if self.skin:
            self.infs = cmds.skinCluster(self.skin, query=True, influence=True)
        self.infsUnordered = False

    def findSkinWeights (self):
        "Returns specified mesh's weights in a vertex-order list of lists in skinPercent's format."
        if self.infsUnordered:
            print 'Influence list out of order - cannot perform findSkinWeights routine'
            return
        self.skinWeights = []
        if self.skin:
            for vert in range(len(self.verts)):
                weights = cmds.skinPercent(self.skin, '%s.vtx[%d]' % (self.mesh, vert), query=True, value=True)
                infweights = [(inf, weight) for inf, weight in zip(self.infs, weights) if weight > 0]
                self.skinWeights.append({})
                for infweight in infweights:
                    inf, weight = infweight
                    # TODO: this [vert] index is a really ugly idea - fix it
                    self.skinWeights[vert][inf] = weight

    def applySkinWeight (self, vert, transformValues):
        "Allows for the reapplication of a single skin weight (i.e. for one vertex) from stored data."
        skin = self.skin
        if not skin:
            skin = self.findSkin(skin.mesh)
        cmds.skinPercent(skin, '%s.vtx[%d]' % (self.mesh, vert), transformValue=transformValues)

    def applySkinWeights (self, indexList=None):
        """
        Reapplies weights, usually gathered previously by findSkinWeights().
        Weights all local verts, or specified subset from indexList argument.
        indexList must be an int sequence of vert indices for instance skin.
        """
        # TODO: add in the idea of weight sets, fallbacks to use per vert on errors with current weight set(?)
        self.findSkin()
        
        indices = range(len(self.skinWeights))        
        if indexList:
            indices = [n for n in indices if n in indexList]
        for index in indices:          
            cmds.skinPercent(self.skin, '%s.vtx[%d]' % (self.mesh, index), transformValue=py.dictToList(self.skinWeights[index]))
        self.findAll()

    def applySkinWeightsByPositionToTargetSkinInfluence (self, targInst=None, numberOfVertInfluences=1, indexList=None):
        "Uses in-world distances to map the local skin instance's common influence weights to each of the target mesh skin's vertices."
        targInst = targInst or self
        target = Skin(targInst.mesh) # work on a copy - allows modifying self
        numberOfVertInfluences = max(1, numberOfVertInfluences)
        infsBoth = list(set(self.infs) & set(target.infs))
        if not infsBoth:
            return

        targverts = target.verts
        if indexList:
            targverts = [n for n in targverts if ob.getComponentNumFromName(n)[0] in indexList]

        if numberOfVertInfluences == 1:
            for tvert in targverts:
                closestVertIndex = sorted(zip(self.vertPos, self.skinWeights, range(len(self.vertPos))), key=lambda x: gmath.vectorDistance(tvert, x[0]))[0][2]
                target.skinWeights[ob.getComponentNumFromName(tvert)[0]] = self.skinWeights[closestVertIndex]

            targInst.skinWeights = target.skinWeights # copy temp instance data into target instance
            targInst.applySkinWeights()
            return

        for tvert in targverts:
            # sort verts of instance from nearest to farthest from current target skin vert
            # pack in the related info we'll need to pull back out of the sorted list later
            sortVerts = sorted(zip(self.vertPos, self.skinWeights, range(len(self.vertPos))), key=lambda x: gmath.vectorDistance(tvert, x[0]))

            # grab the closest n verts (the ones we care about reading influence info from)
            sortVerts = sortVerts[:numberOfVertInfluences]

            # now that we've culled all the unwanted elements from sortVerts, create a list of dicts with info on the remainder
            nearVerts = [{'dist':gmath.vectorDistance(tvert, vert[0]), 'skinWeights':vert[1], 'num':int(vert[2])} for vert in sortVerts]

            # come up with a component scale factor (amount of influence) for each vert in the n closest verts
            dists = [vert['dist'] for vert in nearVerts]
            totalDist = sum(dists)
            scales = [totalDist / (dist or 0.000001) for dist in dists]
            # unitize scale factors, though this probably doesn't matter, as we unitize the scaled results later
            unit = sum(scales)
            scales = [scale / (unit or 0.000001) for scale in scales]

            # pack the scales back into the nearVerts dicts
            for i in range(len(nearVerts)):
                nearVerts[i]['scale'] = scales[i]

            # get a unique list of infs from the skinWeights of all of the nearVerts
            infs = set([])
            for vert in nearVerts:
                infs |= set(vert['skinWeights'].keys())

            # scaledInfs holds infname:value for every possible influence for the current target vert
            # value will be added up from the properly scaled values of each nearVert's inf value
            # at the end, the infs in scaledInfs are unitized together to create a valid, cross-inf weight profile
            scaledInfs = {}
            # run through all infs that should have any influence on target vert
            for inf in infs:
                scaledInfs[inf] = 0
                # run through the nearVerts and if vert is affected by current inf, add that vert's scaled influence to scaledInfs totals
                for nearVert in nearVerts:
                    if inf in nearVert['skinWeights']:
                        scaledInfs[inf] += nearVert['skinWeights'][inf] * nearVert['scale']
            # sum up the influence amounts for each inf in preparation for unitizing across each inf
            infsTotal = sum([scaledInfs[x] for x in scaledInfs])
            # unitize each influence value and pack into a dictionary with its influence's name for use by skinPercent
            scaledInfs = dict([(inf, scaledInfs[inf] / infsTotal) for inf in scaledInfs])

            skinWeights = [(key, scaledInfs[key]) for key in scaledInfs]
            target.skinWeights[ob.getComponentNumFromName(tvert)[0]] = skinWeights

        targInst.skinWeights = target.skinWeights # copy temp instance data into target instance
        targInst.applySkinWeights()

    def skinTargetMeshToSkinInfluences (self, targetMesh, maximumInfluences=4):
        """
        Skins unskinned targetMesh to instance's influence list.
        Useful especially when replacing a mesh.
        Does NOT apply any kind of weighting; weights are default skinCluster values.
        """
        print '-------------------'
        print self.infs
        print '-------------------'
        print targetMesh
        sel = cmds.ls(selection=True)
        cmds.select(self.infs, targetMesh)
        skin = cmds.skinCluster(toSelectedBones=True, maximumInfluences=maximumInfluences, obeyMaxInfluences=False)[0]
 
        if sel:
            cmds.select(sel)
        return skin

    def remapInfluence (self, old, new):
        "Runs through all influences and replaces the old name with the new."
        if not old in self.infs:
            return
        if not new in self.infs:
            return
        for vert in range(len(self.skinWeights)):
            infweights = self.skinWeights[vert]
            if not old in infweights.keys():
                continue
            oldweight = infweights[old]
            newweight = 0
            if new in infweights.keys():
                newweight = infweights[new]
            infweights[new] = oldweight + newweight
            del infweights[old]
            self.applySkinWeight(self.mesh, vert, py.dictToList(infweights, tuples=True))

    def removeInfluences (self, influences):
        """
        Pass in a list of influences to remove from the current set.
        Weights will be reunitized across the remaining influences.
        This does NOT remove influences from the skin, but it may be
        used to modify the influence list, which may then be used to
        reskin the object, with the modified weights then reapplied.
        """
        for inf in influences:
            if inf not in self.infs:
                continue
            del self.infs[self.infs.index(inf)]
            for skinWeight in self.skinWeights:
                if inf in skinWeight:
                    del skinWeight[inf]
                    scale = 1 / sum([skinWeight[weight] for weight in skinWeight])
                    for weight in skinWeight:
                        skinWeight[weight] *= scale

    def unbind (self):
        """
        Detaches skin and kills history on it.
        """
        cmds.skinCluster(self.mesh, edit=True, unbind=True)

    def averageWeights (self, vertIndices):
        """
        Sets weight of numerically specified verts to the average weights
        of their surrounding vertices on a per vert basis, factoring in
        relative distance from each specified vert to each surrounding
        vert to determine relative influence.
        """
        newInfWeights = {}
        for i in vertIndices:
            vert = self.verts[i]
            newInfWeights[vert] = {}
            sverts = dict([[svert, {}] for svert in ob.vert2SurroundingVerts(vert)])
            for svert in sverts:
                sverts[svert]['weights'] = self.skinWeights[ob.getComponentNumFromName(svert)[0]]
                sverts[svert]['dist'] = gmath.vectorDistance(vert, svert)
            distTotal = sum([sverts[svert]['dist'] for svert in sverts])
            infWeights = {}
            for svert in sverts:
                sverts[svert]['scale'] = 1 - sverts[svert]['dist'] / distTotal
                for weight in sverts[svert]['weights']:
                    sverts[svert]['weights'][weight] = sverts[svert]['weights'][weight] * sverts[svert]['scale']
                    if weight in infWeights:
                        infWeights[weight] += sverts[svert]['weights'][weight]
                    else:
                        infWeights[weight] = sverts[svert]['weights'][weight]
            if cmds.skinCluster(self.skin, query=True, obeyMaxInfluences=True):
                maxInfs = cmds.skinCluster(self.skin, query=True, maximumInfluences=True)
                while len(infWeights) > maxInfs:
                    del infWeights[sorted(infWeights.keys(), key=lambda infWeight:infWeights[infWeight])[0]]
            newInfWeights[vert] = dict(zip(infWeights.keys(), gmath.unitizeList(infWeights.values())))
        for newInfWeight in newInfWeights:
            cmds.skinPercent(self.skin, newInfWeight, transformValue=py.dictToList(newInfWeights[newInfWeight], tuples=True))
        self.findSkinWeights()

    def matchSeamWeights (self, targetSkin, tolerance=0.001):
        """
        Finds position-matched verts (seams) and copies local weight values to target skin.
        """
        # TODO: add in ability to average weights by some amount (this is a tricky one!)
        self.findMeshVertPositions()
        targetSkin.findMeshVertPositions()
        for i in range(len(self.vertPos)):
            for j in range(len(targetSkin.vertPos)):
                if gmath.vectorDistance(self.vertPos[i], targetSkin.vertPos[j]) < tolerance:
                    targetSkin.skinWeights[j] = self.skinWeights[i]
        targetSkin.applySkinWeights()

    def writeWeightsToFile (self, filepath):
        """
        Writes out pos and weight data, one vert per line in the following format:
        x y z|inf1 val1|inf2 val2|inf3 val3...infn valn

        example:
        1.2 3.75 0.02|def_root 0.6|def_backbone 0.4
        """
        f = open(filepath, 'w')
        print self.skinWeights
        for vertpos, weights in zip(self.vertPos, self.skinWeights):
            x, y, z = vertpos
            
            for k, v in weights.iteritems():
                if k.startswith('anim:'):
                    newK = k.split(":")[1]
                    print newK
                    weights[newK] = weights[k]
                    del weights[k]
                else:
                    continue            
            
            #newWeights = []
            #for w in weights:
            #    newName = w.split(":")[1]
            #    print newName                
            #    newWeights.append((newName, weights[w]))
            #print newWeights          
            f.write('%s %s %s' % (x, y, z) + '|' + '|'.join(['%s %s' % (key, weights[key]) for key in weights]) + '\n')
            #f.write('%s %s %s' % (x, y, z) + '|' + '|'.join(['%s %s' % (key, newWeights[key]) for key in newWeights]) + '\n')
        f.close()

    def readWeightsFromFile (self, filepath):
        "Reads from a previously-written file back directly into the structure, ready for reapplication to the skin."
        f = open(filepath, 'r')
        self.skinWeights = []
        self.vertPos = []
        infs = set()
        for line in f:
            vertDat = line.rstrip().split('|')
            self.vertPos.append([float(x) for x in vertDat[0].split()])
            infWgts = vertDat[1:]
            weights = {}
            for infWgt in infWgts:
                inf, wgt = infWgt.split()
                infs.add(inf)
                weights[inf] = float(wgt)
            self.skinWeights.append(weights)
        self.infs = list(infs)
        self.infsUnordered = True
        
            #added by Matt    
    def readWeightsFromFileNameSpace (self, filepath, namespace):
        "Reads from a previously-written file back directly into the structure, ready for reapplication to the skin."
        f = open(filepath, 'r')
        self.skinWeights = []
        self.vertPos = []
        infs = set()
        for line in f:
            vertDat = line.rstrip().split('|')
            self.vertPos.append([float(x) for x in vertDat[0].split()])
            infWgts = vertDat[1:]
            weights = {}
            for infWgt in infWgts:
                inf, wgt = infWgt.split()
                inf = (namespace +":" + inf) #added
                infs.add(inf)
                weights[inf] = float(wgt)
            self.skinWeights.append(weights)
        self.infs = list(infs)
        self.infsUnordered = True     

def skinMeshFromWeightFile (mesh, weightFilePath):
    s = AvatarSkin()
    s.readWeightsFromFile(weightFilePath)
    s.skinTargetMeshToSkinInfluences(mesh)
    s.setMesh(mesh)
    s.findSkin()
    s.applySkinWeights()

def skinMeshFromWeightFileByVertPosition (mesh, weightFilePath):
    s = AvatarSkin()
    s.readWeightsFromFile(weightFilePath)
    s.skinTargetMeshToSkinInfluences(mesh)
    n = Skin(mesh)
    s.applySkinWeightsByPositionToTargetSkinInfluence(n)
 
def skinMeshFromWeightFileNameSpace (mesh, weightFilePath, namespace):
    
    s = AvatarSkin() # make an empty skin instance as a container    
    s.readWeightsFromFileNameSpace(weightFilePath, namespace)
    s.skinTargetMeshToSkinInfluences(mesh)
    s.setMesh((mesh)) # set your mesh
    s.findSkin()
    s.applySkinWeights()
    



