# To auto load plugins in a folder add these lines in maya.env file located 
# at C:\Users\Valued Customer\Documents\maya\2022
# CVGPLUGINS = C:\gitRepo\mayaTools\Maya-API utils\IKFK_BlendNode
# MAYA_PLUG_IN_PATH = %REDSHIFT_PLUG_IN_PATH%;%CVGPLUGINS%
#
# FaceControlSet:  This node stores the matrix plugs of all the facial controls 


import sys
import maya.OpenMaya as OpenMaya
import maya.OpenMayaMPx as OpenMayaMPx
import math

nodeName = "FaceControlSet"
nodeId = OpenMaya.MTypeId(0x00136589)

class FaceControlSet(OpenMayaMPx.MPxNode):
	kAuthor = "Chayan Vinayak"
	kVersion = '1.0'
	
	ctrlMat = OpenMaya.MObject()

	# 1. Constructor
	def __init__(self):
		OpenMayaMPx.MPxNode.__init__(self)

def nodeCreator():
	nodePrt = OpenMayaMPx.asMPxPtr(FaceControlSet())
	return nodePrt

def nodeInitializer():
	tAttr = OpenMaya.MFnTypedAttribute()
	FaceControlSet.testAttr = tAttr.create('matrix', 'matrix', OpenMaya.MFnData.kMatrix)
	tAttr.setArray(1)
	tAttr.setUsesArrayDataBuilder(1)
	tAttr.setDisconnectBehavior(OpenMaya.MFnAttribute.kDelete)
	tAttr.setWritable(True)
	tAttr.setStorable(True)
	tAttr.setReadable(True)
	tAttr.setKeyable(True)
	tAttr.setCached(True)

	FaceControlSet.addAttribute(FaceControlSet.testAttr)

def initializePlugin(mobject):
	mplugin = OpenMayaMPx.MFnPlugin(mobject, FaceControlSet.kAuthor, FaceControlSet.kVersion, '2018')
	try:
		mplugin.registerNode(nodeName, nodeId, nodeCreator, nodeInitializer)
	except:
		sys.stderr.write("Failed to register node: %s" % nodeName)
		raise

# Uninitialize the script plug-in
def uninitializePlugin(mobject):
	mplugin = OpenMayaMPx.MFnPlugin(mobject)
	try:
		mplugin.deregisterNode(nodeId)
	except:
		sys.stderr.write("Failed to deregister node: %s" % nodeName)
		raise