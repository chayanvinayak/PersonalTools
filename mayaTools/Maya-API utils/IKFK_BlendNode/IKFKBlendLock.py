import sys
import maya.OpenMaya as OpenMaya
import maya.OpenMayaMPx as OpenMayaMPx

import IKFKBlendNode as IKFKBl
import importlib
importlib.reload(IKFKBl)
# To generate .pyc file
#import py_compile
#py_compile.compile(r'C:\gitRepo\mayaTools\Maya-API utils\IKFK_BlendNode\IKFKBl.py')


def initializePlugin(mobject):
    mplugin = OpenMayaMPx.MFnPlugin(mobject, IKFKBl.kAuthor, IKFKBl.kVersion, '2018')
    try:
        mplugin.registerNode(IKFKBl.nodeName, IKFKBl.nodeId, IKFKBl.nodeCreator, IKFKBl.nodeInitializer)
    except:
        sys.stderr.write("Failed to register node: %s" % IKFKBl.nodeName)
        raise

# Uninitialize the script plug-in
def uninitializePlugin(mobject):
    mplugin = OpenMayaMPx.MFnPlugin(mobject)
    try:
        mplugin.deregisterNode(IKFKBl.nodeId)
    except:
        sys.stderr.write("Failed to deregister node: %s" % IKFKBl.nodeName)
        raise