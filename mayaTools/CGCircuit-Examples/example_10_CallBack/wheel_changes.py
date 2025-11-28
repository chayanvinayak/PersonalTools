import sys
import maya.OpenMaya as OpenMaya
import maya.OpenMayaMPx as OpenMayaMPx

# 1. change the name of the node to CVGKNode
nodeName = "CVGKNode"
nodeId = OpenMaya.MTypeId(0x100fff)

# 2. Replace "CVG" with "CVG" 
class CVG(OpenMayaMPx.MPxNode):
    inRadius = OpenMaya.MObject()
    inTranslate = OpenMaya.MObject()
    outRotate = OpenMaya.MObject()

    def __init__(self):
		OpenMayaMPx.MPxNode.__init__(self)    

    def compute(self, plug, dataBlock):
		# 3. Empty Compute function
		pass
      

def nodeCreator():
    nodePtr = OpenMayaMPx.asMPxPtr(CVG())
    return nodePtr

def nodeInitializer():
	# 4. we will empty out nodeInitializer() as we dont need any attribute in this node.
    
    
def initializePlugin(mobject):
	# 5. I will add author's name and version number.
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




