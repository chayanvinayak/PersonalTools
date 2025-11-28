import sys
import maya.OpenMaya as OpenMaya
import maya.OpenMayaMPx as OpenMayaMPx

nodeName = "CVGkNode"
nodeId = OpenMaya.MTypeId(0x102fff)

idCallback = None

def remove(self):
    if idCallback !=None:
        OpenMaya.MEventMessage.removeCallback(idCallback)
    
class CVG(OpenMayaMPx.MPxNode):
    #print "Class defined"
    global idCallback
    idCallback = None
         
    def __init__(self):
        OpenMayaMPx.MPxNode.__init__(self)    
        print "__init__"        
        if self.idCallback==None :
            self.idCallback = OpenMaya.MEventMessage.addEventCallback("SelectionChanged",self.callbackFunc)        
            idCallback = self.idCallback 
    def __del__(self):
        print "Kaboom.."
        try:
            OpenMaya.MEventMessage.removeCallback(self.idCallback)
        except:
            print str(self.idCallback) + "already destroyed."
    
    def remove(self):
        OpenMaya.MEventMessage.removeCallback(self.idCallback)
    

    def callbackFunc(self,*args):
        print "Called"

    def compute(self, plug, dataBlock):
        print "compute"
 


def nodeCreator():
    nodePtr = OpenMayaMPx.asMPxPtr(CVG())
    return nodePtr 

def nodeInitializer():
    print "nodeInitializer"
    
def initializePlugin(mobject):
    mplugin = OpenMayaMPx.MFnPlugin(mobject,"Chayan Vinayak","1.0")
    try:
        mplugin.registerNode(nodeName, nodeId, nodeCreator, nodeInitializer)        
    except:
        sys.stderr.write("Failed to register node: %s" % nodeName)
        raise

def uninitializePlugin(mobject):
    mplugin = OpenMayaMPx.MFnPlugin(mobject)
    try:
        mplugin.deregisterNode(nodeId)
    except:
        sys.stderr.write("Failed to deregister node: %s" % nodeName)
        raise
