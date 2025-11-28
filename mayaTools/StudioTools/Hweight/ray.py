#   Python Module for raycasting in Maya
#
#	Copyright (C) 2012 Disney Online Studios
#	written by Andy Kelts
#   Andrew.Kelts@disney.com

try:
    import maya.OpenMaya as om
    import maya.cmds as cmds
except (ImportError):
    print 'Maya module(s) not found - This module will not function properly.'

from math import fmod

def findIntersections(meshes, point, direction, doubleSided = False):
    "Casts ray from (point) in (direction) and returns all intersection points of multiple meshes."

    units = mc.currentUnit(q=True, l=True)
    mc.currentUnit(l='m')
    target = cmds.ls(meshes)
    raySource = om.MFloatPoint(point[0], point[1], point[2], 1.0)
    rayDir = om.MFloatVector(direction[0], direction[1], direction[2])
    faceIds = None
    triIds = None
    idsSorted = False
    testBothDirections = doubleSided
    worldSpace = om.MSpace.kWorld
    maxParam = 999999
    accelParams = None
    sortHits = True
    hitPoints = om.MFloatPointArray()
    hitRayParams = om.MFloatArray()
    hitFaces = om.MIntArray()
    hitTris = None
    hitBarys1 = None
    hitBarys2 = None
    tolerance = 0.0001
    returnPoints = []
    for mesh in target:
        om.MGlobal.clearSelectionList()
        om.MGlobal.selectByName(mesh)
        sList = om.MSelectionList()
        #Assign current selection to the selection list object
        om.MGlobal.getActiveSelectionList(sList)
        item = om.MDagPath()
        sList.getDagPath(0, item)
        item.extendToShape()
        fnMesh = om.MFnMesh(item)
        hit = fnMesh.allIntersections(raySource, rayDir, faceIds, triIds, idsSorted, worldSpace, maxParam, 
                                      testBothDirections, accelParams, sortHits, hitPoints, hitRayParams, 
                                      hitFaces, hitTris, hitBarys1, hitBarys2, tolerance)
        result = int(fmod(len(hitFaces), 2))
        #clear selection as may cause problem if the function is called multiple times in succession
        for i in range(0, hitPoints.length()):
            returnPoints.append((hitPoints[i].x, hitPoints[i].y, hitPoints[i].z))
    om.MGlobal.clearSelectionList()
    mc.currentUnit(l=units)
    return returnPoints