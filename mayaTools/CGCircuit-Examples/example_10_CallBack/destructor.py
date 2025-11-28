import sys
import maya.OpenMaya as OpenMaya
import maya.OpenMayaMPx as OpenMayaMPx

nodeName = "CVGkNode"
nodeId = OpenMaya.MTypeId(0x102fff)

class CVG(OpenMayaMPx.MPxNode):
    print "Class defined"
    idCallback = None
         
    def __init__(self):
        OpenMayaMPx.MPxNode.__init__(self)    
        print "__init__"        
        if self.idCallback==None :
            self.idCallback = OpenMaya.MEventMessage.addEventCallback("SelectionChanged",self.callbackFunc)        

    def __del__(self):
        #OpenMayaMPx.MPxNode.__del__(self)   
        print "delete.."
        try:
            OpenMaya.MEventMessage.removeCallback(self.idCallback)
        except:
            print str(self.idCallback) + " : already destroyed."
    
    def remove(self):
        OpenMaya.MEventMessage.removeCallback(self.idCallback)
    
    def callbackFunc(self,*args):
        print "Callback Function"

    def compute(self, plug, dataBlock):
        print "compute"


def nodeCreator():
    nodePtr = OpenMayaMPx.asMPxPtr(CVG())
    return nodePtr 

def nodeInitializer():
    print "nodeInitializer"
    
def initializePlugin(mobject):
    print "initializePlugin"
    mplugin = OpenMayaMPx.MFnPlugin(mobject,"Chayan Vinayak","1.0")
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
