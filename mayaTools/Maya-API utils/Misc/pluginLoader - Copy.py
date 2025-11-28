import sys
import maya.OpenMaya as OpenMaya
import maya.OpenMayaMPx as OpenMayaMPx

import wheel as w
def initializePlugin(mobject):
    mplugin = OpenMayaMPx.MFnPlugin(mobject)
    try:
        mplugin.registerNode(w.nodeName, w.nodeId, w.nodeCreator, w.nodeInitializer)
    except:
        sys.stderr.write("Failed to register node: %s" % w.nodeName)
        raise

# Uninitialize the script plug-in
def uninitializePlugin(mobject):
    mplugin = OpenMayaMPx.MFnPlugin(mobject)
    try:
        mplugin.deregisterNode(w.nodeId)
    except:
        sys.stderr.write("Failed to deregister node: %s" % w.nodeName)
        raise