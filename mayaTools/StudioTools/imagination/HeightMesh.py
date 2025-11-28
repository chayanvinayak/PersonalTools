#   Python Module for raycasting in Maya
#
#	Copyright (C) 2012 Disney Online Studios
#	written by Andy Kelts
#   Andrew.Kelts@disney.com
import sys
path = sys.path
new_path = "Z:/Art_Tools/maya/python/imagination/renderTool"
if not (new_path in path):
    sys.path.append(new_path)
try:
    import tileMapTransfer
    reload(tileMapTransfer)
except:
    print("\n\nHeightmap API not loaded\n\n")
sys.path.remove(new_path)
    
    
try:
    import maya.OpenMaya as om
    import maya.cmds as cmds
except (ImportError):
    print 'Maya module(s) not found - This module will not function properly.'
from math import fmod, ceil
import time

def getColorList():
    colorList = [ ]
    for i in range(2):
        for j in range(2):
            for k in range(2):
                colorList.append((float(i), float(j), float(k)))
    return colorList

def colorizeByFace(object=None):
    if not object:
        return
    colorList = getColorList()
    for i in range(cmds.polyEvaluate(object, face=True)):
        face = '%s.f[%s]' % (object, i)
        vfs = cmds.filterExpand(cmds.polyListComponentConversion([face], tvf=True), sm=70)
        colorCount = [0, 0, 0, 0, 0, 0, 0, 0]
        colorMax = 0
        for vf in vfs:
            vc = tuple(cmds.polyColorPerVertex(vf, query=True, rgb=True))
            for i in range(len(colorList)):
                if colorList[i] == vc:
                    colorCount[i] += 1
                    if colorCount[i] > colorCount[colorMax]:
                        colorMax = i
        cmds.polyColorPerVertex(face, rgb=colorList[colorMax])

def getBBoxList(bbox=None):
    if not bbox:
        return None
    cPoint = bbox.center()
    return [(cPoint.x - (bbox.width() / 2.0)) * .01, (cPoint.y - (bbox.height() / 2.0)) * .01, (cPoint.z - (bbox.depth() / 2.0)) * .01,
            (cPoint.x + (bbox.width() / 2.0)) * .01, (cPoint.y + (bbox.height() / 2.0)) * .01, (cPoint.z + (bbox.depth() / 2.0)) * .01]

def getBBoxByPoints(mesh):
    om.MGlobal.selectByName(mesh)
    sList = om.MSelectionList()
    #Assign current selection to the selection list object
    om.MGlobal.getActiveSelectionList(sList)
    item = om.MDagPath()
    sList.getDagPath(0, item)
    item.extendToShape()
    fnMesh = om.MFnMesh(item)
    vCount = fnMesh.numVertices()
    if vCount > 1:
        pos1 = om.MPoint()
        fnMesh.getPoint(0, pos1, om.MSpace.kWorld)
        pos2 = om.MPoint()
        fnMesh.getPoint(1, pos2, om.MSpace.kWorld)
        bbox = om.MBoundingBox(pos1, pos2)
    for i in range(2, vCount):
        pos = om.MPoint()
        fnMesh.getPoint(i, pos, om.MSpace.kWorld)
        bbox.expand(pos)
    return bbox
        
def getInBBox(bbox=None, point=(0, 0)):
    cPoint = bbox.center()
    mPoint = om.MPoint(point[0] * 100, cPoint.y, point[1] * 100, 1)
    return bbox.contains(mPoint)

def rayIntersectGrid(meshes=[], bboxes=[], gridUnits=(10, 10), height=1000, divisions=1, colorByFace=False):

    om.MGlobal.clearSelectionList()
    
    rayDir = om.MFloatVector(0, -1, 0)
    worldSpace = om.MSpace.kWorld
    maxParam = 999999
    tolerance = 0.0001
    sortHits = True
    
    units = ((gridUnits[0] * divisions) / 2.0, (gridUnits[1] * divisions) / 2.0)
    vPoints = om.MFloatPointArray()
    vColors = om.MColorArray()
    vList = om.MIntArray()
    points = []
    colors = []
    for z in range(0, gridUnits[1] * divisions + 1):
        row = []
        for x in range(0, gridUnits[0] * divisions + 1):
            row.append(0)
        points.append(row)
        colors.append(row)
        
    # Generate point array
    for i in range(len(meshes)):
        fnMesh = meshes[i]
        for z in range(0, gridUnits[1] * divisions + 1):
            for x in range(0, gridUnits[0] * divisions + 1):
                xz = ((x - units[0]) / float(divisions), (units[1] - z) / float(divisions))
                if not getInBBox(bboxes[i], xz):
                    continue
                raySource = om.MFloatPoint(xz[0] * 100, height, xz[1] * 100, 1.0)
                faceIds = None
                triIds = None
                idsSorted = False
                testBothDirections = False
                accelParams = None
                hitPoints = om.MFloatPointArray()
                hitRayParams = om.MFloatArray()
                hitFaces = om.MIntArray()
                hitTris = None
                hitBarys1 = None
                hitBarys2 = None
                hit = fnMesh.allIntersections(raySource, rayDir, faceIds, triIds, idsSorted, worldSpace, maxParam, testBothDirections, accelParams, sortHits, hitPoints, hitRayParams, hitFaces, hitTris, hitBarys1, hitBarys2, tolerance)
                if hitPoints.length() > 0:
                    if colors[z][x] == 0:
                        colors[z][x] = 1
                        points[z][x] = hitPoints[0].y
                    elif hitPoints[0].y > points[z][x]:
                        points[z][x] = hitPoints[0].y
        om.MGlobal.clearSelectionList()
    
    # Generate point, color lists
    i = 0
    for z in range(0, gridUnits[1] * divisions + 1):
        # print points[z]
        for x in range(0, gridUnits[0] * divisions + 1):
            xz = ((x - units[0]) / float(divisions), (units[1] - z) / float(divisions))
            vPoints.append(xz[0] * 100, points[z][x], xz[1] * 100, 1)
            if colors[z][x] == 0:
                vColors.append(1, 0, 0, 1)
            else:
                vColors.append(0, 1, 0, 1)
            vList.append(i)
            i += 1
            
    om.MGlobal.clearSelectionList()
    om.MGlobal.selectByName('MetaplaceHeightData')
    sList = om.MSelectionList()
    om.MGlobal.getActiveSelectionList(sList)
    item = om.MDagPath()
    sList.getDagPath(0, item)
    item.extendToShape()
    fnMesh = om.MFnMesh(item)
    fnMesh.setPoints(vPoints, worldSpace)
    fnMesh.setVertexColors(vColors, vList)
    if colorByFace:
        colorizeByFace('MetaplaceHeightData')

def createHeightMesh(size=(10, 10), divisions=1):
    if cmds.objExists('old_MetaplaceHeightData'):
        cmds.delete('old_MetaplaceHeightData')
    if cmds.objExists('MetaplaceHeightData'):
        cmds.rename('MetaplaceHeightData', 'old_MetaplaceHeightData')
        cmds.move(-20.0, 'old_MetaplaceHeightData', r=True, ws=True, y=True)
    mesh = cmds.polyPlane(w=size[0], h=size[1], sx=size[0] * divisions, sy=size[1] * divisions, n='MetaplaceHeightData', ch=True)
    cmds.rename(mesh[1], 'MetaplaceHeightDataPlane')
        
def heightMeshGenerate(divisions, centered=False, geo=[], colorByFace=False):
    print "Geometry : "
    print geo
    now = time.time()
    units = cmds.currentUnit(q=True, l=True)
    cmds.currentUnit(l='m')
    if geo == []:
        sel = cmds.ls(selection=True, l=True)
    else:
        sel = geo
        
        
    om.MGlobal.clearSelectionList()    
    for mesh in geo:
        om.MGlobal.selectByName(mesh)
        
    meshes = []
    for mesh in sel:
        om.MGlobal.selectByName(mesh)
        sList = om.MSelectionList()
        #Assign current selection to the selection list object
        om.MGlobal.getActiveSelectionList(sList)
        item = om.MDagPath()
        sList.getDagPath(0, item)
        item.extendToShape()
        meshes.append(om.MFnMesh(item))
    bbox = [getBBoxByPoints(s) for s in sel]
    xz = (0, 0)
    for b in bbox:
        bl = getBBoxList(b)
        nxz = (int(ceil(max(abs(bl[0]), abs(bl[3]))) * 2), int(ceil(max(abs(bl[2]), abs(bl[5]))) * 2))
        xz = (max(nxz[0], xz[0]), max(nxz[1], xz[1]))
    # print('Bounding Boxes calculated in ' + str(time.time() - now) + ' seconds.')
    createHeightMesh(xz, divisions)
    rayIntersectGrid(meshes, bbox, xz, 1000, divisions, colorByFace)
    try:
        if cmds.objExists('MetaplaceHeightData') and cmds.objExists('old_MetaplaceHeightData'):        
            
            tileMapTransfer.transferColorMap('old_MetaplaceHeightData', 'MetaplaceHeightData')
    except:
        print sys.exc_info()
    cmds.currentUnit(l=units)
    print('Height mesh generated in ' + str(time.time() - now) + ' seconds.')
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
