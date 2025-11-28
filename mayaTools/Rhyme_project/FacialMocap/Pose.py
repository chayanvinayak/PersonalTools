# To auto load plugins in a folder add these lines in maya.env file located 
# at C:\Users\Valued Customer\Documents\maya\2022
# CVGPLUGINS = C:\gitRepo\mayaTools\Maya-API utils\IKFK_BlendNode
# MAYA_PLUG_IN_PATH = %REDSHIFT_PLUG_IN_PATH%;%CVGPLUGINS%
#
# Pose:  this node stores an array of the matrix values
#		that will be used to read translation, scale and rotation
#		of the controllers which create a pose eg: eye_blink pose


import sys
import maya.OpenMaya as OpenMaya
import maya.OpenMayaMPx as OpenMayaMPx
import math

nodeName = "Pose"
nodeId = OpenMaya.MTypeId(0x00136588)

class Pose(OpenMayaMPx.MPxNode):
	kAuthor = "Chayan Vinayak"
	kVersion = '1.0'
	
	name = OpenMaya.MObject()
	inMatrix = OpenMaya.MObject()
	outMatrix = OpenMaya.MObject()

	
	# 1. Constructor
	def __init__(self):
		OpenMayaMPx.MPxNode.__init__(self)

	def compute(self, plug, dataBlock):
		if plug != self.outMatrix:
			return OpenMaya.kUnknownParameter
		arrayDataHandle_inMatrix = dataBlock.inputArrayValue(Pose.inMatrix)
		arrayDataHandle_outMatrix = dataBlock.outputArrayValue(Pose.outMatrix)
		try:
			plugIndex = plug.logicalIndex()
			self.ConnectInOutPlug(arrayDataHandle_inMatrix, arrayDataHandle_outMatrix, plugIndex)
			dataBlock.setClean(plug)
		except:
			self.ConnectInOutPlugArray(arrayDataHandle_inMatrix, arrayDataHandle_outMatrix)
			dataBlock.setClean(plug)

	def ConnectInOutPlug(self, arrayDataHandle_inMatrix, arrayDataHandle_outMatrix, plugIndex):
		arrayDataHandle_outMatrix.set(arrayDataHandle_inMatrix.builder())
		pass
		# arrayDataHandle_inMatrix.jumpToArrayElement(plugIndex)
		# arrayDataHandle_outMatrix.jumpToArrayElement(plugIndex)

		# dataHandle_inMatrix = arrayDataHandle_outMatrix.inputValue()
		# dataHandle_outMatrix = arrayDataHandle_outMatrix.outputValue()

		# mFloatMatrix = dataHandle_inMatrix.asFloatMatrix()
		# dataHandle_outMatrix.setMFloatMatrix(mFloatMatrix)
		#dataHandle_outMatrix.copyWritable(dataHandle_inMatrix)
		#matrix = arrayDataHandle_inMatrix.inputValue().asMatrix()
		#arrayDataHandle_outMatrix.outputValue().setMMatrix(matrix)
		#arrayDataHandle_outMatrix.copyWritable(arrayDataHandle_inMatrix.inputValue())
		
	def ConnectInOutPlugArray(self, arrayDataHandle_inMatrix, arrayDataHandle_outMatrix):
		arrayDataHandle_outMatrix.set(arrayDataHandle_inMatrix.builder())
		# for i in range(arrayDataHandle_outMatrix.elementCount()):
		# 	self.ConnectInOutPlug(arrayDataHandle_inMatrix, arrayDataHandle_outMatrix, i)

def nodeCreator():
	nodePrt = OpenMayaMPx.asMPxPtr(Pose())
	return nodePrt

def nodeInitializer():
	mAttr = OpenMaya.MFnMatrixAttribute()
	tAttr = OpenMaya.MFnTypedAttribute()

	Pose.inMatrix = mAttr.create('inMatrix', 'inMat', OpenMaya.MFnMatrixAttribute.kDouble)
	mAttr.setArray(1)
	mAttr.setUsesArrayDataBuilder(1)
	mAttr.setDisconnectBehavior(OpenMaya.MFnAttribute.kNothing)
	mAttr.setWritable(True)
	mAttr.setStorable(True)
	mAttr.setReadable(True)
	mAttr.setKeyable(True)
	mAttr.setCached(True)

	Pose.outMatrix = mAttr.create('outMatrix', 'outMat', OpenMaya.MFnMatrixAttribute.kDouble)
	mAttr.setArray(1)
	mAttr.setUsesArrayDataBuilder(1)
	mAttr.setDisconnectBehavior(OpenMaya.MFnAttribute.kNothing)
	mAttr.setWritable(False)
	mAttr.setStorable(False)
	mAttr.setReadable(True)
	#mAttr.setCached(True)
	# Name of the pose will be stored here which is only used associate it with UI.
	# therefore we will hide it from the user and use it only to connect UI elements with
	# a particular Pose
	Pose.name = tAttr.create("name", "name", OpenMaya.MFnData.kString)
	#tAttr.setHidden(1)
	tAttr.setWritable(True)
	tAttr.setStorable(True)
	tAttr.setReadable(True)
	tAttr.setKeyable(True)
	#tAttr.setCached(True)

	Pose.addAttribute(Pose.name)
	Pose.addAttribute(Pose.inMatrix)
	Pose.addAttribute(Pose.outMatrix)

	Pose.attributeAffects(Pose.inMatrix, Pose.outMatrix)

def initializePlugin(mobject):
	mplugin = OpenMayaMPx.MFnPlugin(mobject, Pose.kAuthor, Pose.kVersion, '2018')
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