import sys
import maya.OpenMaya as OpenMaya
import maya.OpenMayaMPx as OpenMayaMPx

nodeName = "CVGkNodeTest"
nodeId = OpenMaya.MTypeId(0x101fff)

class Cvg(OpenMayaMPx.MPxCommand):
    print "Class defined"
    status = OpenMaya.MObject()
    dagPath1 = OpenMaya.MDagPath()
    dagPath2 = OpenMaya.MDagPath()
    dagPath3 = OpenMaya.MDagPath()
    callBackId = ""
        
    def __init__(self):
        OpenMayaMPx.MPxCommand.__init__(self)    
        print "__init__"

    def doIt(self):
        if self.callBackId=="":
            self.idCallback = OpenMaya.MEventMessage.addEventCallback("SelectionChanged",self.callbackFunc)        
        
        
    def connectSelected(self):
        print "connectSelected"

    def compute(self, plug, dataBlock):
        print "compute"


def nodeCreator():
    return OpenMayaMPx.asMPxPtr(Cvg())

def nodeInitializer():
    print "nodeInitializer"
  
def initializePlugin(mobject):
    print "initializePlugin"
    mplugin = OpenMayaMPx.MFnPlugin(mobject)
    try:
        mplugin.registerNode(nodeName, nodeId, nodeCreator, nodeInitializer)
    except:
        sys.stderr.write("Failed to register node: %s" % nodeName)
        raise

def uninitializePlugin(mobject):
    print "uninitializePlugin"
    mplugin = OpenMayaMPx.MFnPlugin(mobject)
    try:
        mplugin.deregisterNode(nodeId)
    except:
        sys.stderr.write("Failed to deregister node: %s" % nodeName)
        raise




