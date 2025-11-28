# To auto load plugins in a folder add these lines in maya.env file located 
# at C:\Users\Valued Customer\Documents\maya\2022
# CVGPLUGINS = D:\gitRepo\mayaTools\Rhyme_project\FacialMocap;C:\gitRepo\mayaTools\Maya-API utils\IKFK_BlendNode
# MAYA_PLUG_IN_PATH = %REDSHIFT_PLUG_IN_PATH%;%CVGPLUGINS%
#
# MocapDataReader:  plugin to interpolate two matrix and the output is a poseLerped matrix 


import sys
import maya.OpenMaya as OpenMaya
import maya.OpenMayaMPx as OpenMayaMPx
import math

nodeName = "MocapDataReader"
nodeId = OpenMaya.MTypeId(0x00136590)

class MocapDataReader(OpenMayaMPx.MPxNode):
	kAuthor = "Chayan Vinayak"
	kVersion = '1.0'

	enabled = OpenMaya.MObject()
	outputZeroAtZeroFrame = OpenMaya.MObject()
	currentFrame = OpenMaya.MObject()
	frameOffset = OpenMaya.MObject()
	filePath = OpenMaya.MObject()
	poseLerp = OpenMaya.MObject()
	poseRemapRange	 = OpenMaya.MObject()

	__tempLerp__ = OpenMaya.MFloatVector()
	fileData = ""
	framebyframeData = ""
	currentFilePath = ""
	
	# 1. Constructor
	def __init__(self):
		OpenMayaMPx.MPxNode.__init__(self)

	def readFile(self, filePath):
		try:
			fileHandle = open(filePath, 'r')
			self.fileData = fileHandle.read()
			fileHandle.close()
			if "\n" in self.fileData:
				self.framebyframeData = self.fileData.split("\n")
		except:
			print(sys.exc_info())


	def remapRange(self, start1, end1, start2, end2, value):
		# if value <= start1:
		# 	return start2
		# elif value >= end1:
		# 	return end2		
		t = (value - start1) / (end1 - start1)
		return start2 + (end2 - start2) * t


		
	def postConstructor(self):
		thisObj = self.thisMObject()
		fnNode = OpenMaya.MFnDependencyNode( thisObj )
		#fnNode.setName('jiggleShape#')
		
		# Connect time1.outTime to MoCapDataReader.currentFrame
		mPlug_currentFrame = fnNode.findPlug('currentFrame')
		timeDepNode = OpenMaya.MItDependencyNodes( OpenMaya.MFn.kTime )
		if not timeDepNode.isDone():
			timeObj = timeDepNode.thisNode()
			fnNode.setObject(timeObj)
			outTimePlug = fnNode.findPlug('outTime')
			dgMod = OpenMaya.MDGModifier()
			dgMod.connect(outTimePlug, mPlug_currentFrame)
			dgMod.doIt()
		else:
			print('Cannot find time node in the scene.')
			
	def compute(self, plug, dataBlock):
		if plug != self.poseLerp:
			return OpenMaya.kUnknownParameter

		enabled = dataBlock.inputValue(MocapDataReader.enabled).asBool()
		outputZeroAtZeroFrame = dataBlock.inputValue(MocapDataReader.enabled).asBool()
		if not enabled:
			return

		currentFrame = dataBlock.inputValue(MocapDataReader.currentFrame).asTime().value()
		frameOffset = dataBlock.inputValue(MocapDataReader.frameOffset).asInt()
		filePath = dataBlock.inputValue(MocapDataReader.filePath).asString()
		arrayDataHandle_poseLerp = dataBlock.outputArrayValue(MocapDataReader.poseLerp)
		arrayDataHandle_poseRemapRange	 = dataBlock.inputArrayValue(MocapDataReader.poseRemapRange	)

		if filePath != self.currentFilePath or not self.fileData:
			print("Read")
			self.readFile(filePath)
			self.currentFilePath = filePath

		currentFrame = int(currentFrame)
		offseted_frame = currentFrame - int(frameOffset)
		remapRangeMax = 1.0
		# Each line is data for a frame 
		# line contains the value of all the poses separated by ","
		# line1 (frame 1 data) = pose1, pose2, pose3, ....
		# line2 (frame 2 data) = pose1, pose2, pose3, ....
		if outputZeroAtZeroFrame and currentFrame <= 0:
			for i in range(arrayDataHandle_poseLerp.elementCount()):
				arrayDataHandle_poseLerp.jumpToArrayElement(i)
				arrayDataHandle_poseLerp.outputValue().setDouble(float(0))
			dataBlock.setClean(plug)
			return

		if offseted_frame >= 0 and len(self.framebyframeData) > 0 and offseted_frame < len(self.framebyframeData):
			frameData = self.framebyframeData[offseted_frame]
			# if outputZeroAtZeroFrame and currentFrame == 0:
    		# 		for i in range(arrayDataHandle_poseLerp.elementCount()):
			# 		arrayDataHandle_poseLerp.jumpToArrayElement(i)
			# 		arrayDataHandle_poseLerp.outputValue().setDouble(float(0))
			# 	dataBlock.setClean(plug)
			if frameData:
				poseBlendValues = frameData.split(",")
				poseLerp_elementCount = arrayDataHandle_poseLerp.elementCount()
				#arrayDataBuilder_poseRemapRange	 = OpenMaya.MArrayDataBuilder(dataBlock, self.poseRemapRange	, poseLerp_elementCount)
				
				for i in range(poseLerp_elementCount):
					# indices of an array are not sequentials (i.e the array indices are non-sparse) which means when we call jumpToArrayElement(10)
					# it does not necessarily jumps to plug-index/elementIndex = 10 therefore to find out correct plug-index we will check 
					#  elementIndex() after calling jumpToArrayElement(). 
					#  
					#  elementIndex() returns correct plug-index
					#
					arrayDataHandle_poseLerp.jumpToArrayElement(i)
					plugIndex = arrayDataHandle_poseLerp.elementIndex()
					poseValueFromFile = float(poseBlendValues[plugIndex])
					
					
					if arrayDataHandle_poseRemapRange.elementCount() <= i: 
						arrayDataBuilder_poseRemapRange	 = arrayDataHandle_poseRemapRange.builder()
						element_dataBuilder = arrayDataBuilder_poseRemapRange.addElement(arrayDataHandle_poseLerp.elementIndex())
						element_dataBuilder.setFloat(1.0)
						arrayDataHandle_poseRemapRange.set(arrayDataBuilder_poseRemapRange)

					else:
						arrayDataHandle_poseRemapRange.jumpToArrayElement(i)
						remapRangeMax = arrayDataHandle_poseRemapRange.inputValue().asDouble()
					
					# We remap the value of the Pose read from Mocap data file
					# in the range of 0 to 2 so that pose value can 
					# be reduced or exagerated 
					# Eg: if remapRangeMax is set to 2  then final Pose value will become
					#     half of what's read from file
					
					finalPoseValue = self.remapRange(0, 1, 0, remapRangeMax, poseValueFromFile)
					#print("Frame : " + str(offseted_frame) + " index : " + str(i) + " value : " + str(poseValueFromFile) + " rangeMax : " + str(remapRangeMax) +  " elemCount : " + str(arrayDataHandle_poseRemapRange.elementCount()))
					arrayDataHandle_poseLerp.outputValue().setDouble(finalPoseValue)
					#print(str(plugIndex) + " : " + poseBlendValues[plugIndex])
				dataBlock.setClean(plug)
		# try:
		# 	plugIndex = plug.logicalIndex()
		# 	print(plugIndex)
		# 	self.LerpPlug(arrayDataHandle_filePath, 
		# 					arrayDataHandle_poseLerp, 
		# 					plug, plugIndex, poseLerp_val)
		# 	dataBlock.setClean(plug)
		# except:
		# 	print("No index")
		# 	self.LerpPlugArray(arrayDataHandle_filePath, 
		# 						arrayDataHandle_poseLerp, 
		# 						plug, poseLerp_val)
		#dataBlock.setClean(plug)
		

def nodeCreator():
	nodePrt = OpenMayaMPx.asMPxPtr(MocapDataReader())
	return nodePrt

def nodeInitializer():
	nAttr = OpenMaya.MFnNumericAttribute()
	tAttr = OpenMaya.MFnTypedAttribute()
	uAttr = OpenMaya.MFnUnitAttribute()

	MocapDataReader.enabled = nAttr.create("enabled", "enabled",OpenMaya.MFnNumericData.kBoolean, 0)
	nAttr.setStorable(1)
	nAttr.setKeyable(1)
	nAttr.setWritable(1)
	nAttr.setReadable(1)

	MocapDataReader.outputZeroAtZeroFrame = nAttr.create("outputZeroAtZeroFrame", "outputZeroAtZeroFrame",OpenMaya.MFnNumericData.kBoolean, 0)
	nAttr.setStorable(1)
	nAttr.setKeyable(1)
	nAttr.setWritable(1)
	nAttr.setReadable(1)

	MocapDataReader.currentFrame = uAttr.create("currentFrame", "currentF",OpenMaya.MFnUnitAttribute.kTime, 0.0)
	uAttr.setStorable(1)
	uAttr.setKeyable(1)
	uAttr.setWritable(1)
	uAttr.setReadable(1)

	MocapDataReader.frameOffset = nAttr.create("frameOffset", "offset", OpenMaya.MFnNumericData.kInt, 0)
	nAttr.setStorable(1)
	nAttr.setKeyable(1)
	nAttr.setWritable(1)
	nAttr.setReadable(1)

	MocapDataReader.filePath = tAttr.create('filePath', 'filePath', OpenMaya.MFnData.kString)
	tAttr.setWritable(True)
	tAttr.setStorable(True)
	tAttr.setReadable(True)
	tAttr.setKeyable(True)

	# No default value is given here, otherwise all the blend plugs will be set to default 
	# whenever the dependency graph is evaluated. 
	MocapDataReader.poseLerp = nAttr.create("poseLerp", "bl", OpenMaya.MFnNumericData.kDouble)
	nAttr.setArray(True)
	nAttr.setUsesArrayDataBuilder(True)
	nAttr.setDisconnectBehavior(OpenMaya.MFnAttribute.kDelete)
	nAttr.setWritable(False)
	nAttr.setStorable(False)
	nAttr.setReadable(True)
	nAttr.setChannelBox(True)
	nAttr.setCached(False)
	#nAttr.setCached(True)

	MocapDataReader.poseRemapRange	 = nAttr.create("RemapRange", "RR", OpenMaya.MFnNumericData.kDouble)
	nAttr.setArray(True)
	nAttr.setUsesArrayDataBuilder(True)
	#nAttr.setDisconnectBehavior(OpenMaya.MFnAttribute.kDelete)
	nAttr.setWritable(True)
	nAttr.setStorable(True)
	nAttr.setReadable(True)
	nAttr.setKeyable(True)
	nAttr.setChannelBox(True)
	nAttr.setCached(False)
	# nAttr.setMin(0)
	# nAttr.setMax(2)

	MocapDataReader.addAttribute(MocapDataReader.enabled)
	MocapDataReader.addAttribute(MocapDataReader.outputZeroAtZeroFrame)
	MocapDataReader.addAttribute(MocapDataReader.currentFrame)
	MocapDataReader.addAttribute(MocapDataReader.frameOffset)
	MocapDataReader.addAttribute(MocapDataReader.filePath)
	MocapDataReader.addAttribute(MocapDataReader.poseLerp)
	MocapDataReader.addAttribute(MocapDataReader.poseRemapRange	)
	
	# 3. Define Affects
	MocapDataReader.attributeAffects(MocapDataReader.currentFrame, MocapDataReader.poseLerp)
	MocapDataReader.attributeAffects(MocapDataReader.frameOffset, MocapDataReader.poseLerp)
	MocapDataReader.attributeAffects(MocapDataReader.filePath, MocapDataReader.poseLerp)
	MocapDataReader.attributeAffects(MocapDataReader.poseRemapRange	, MocapDataReader.poseLerp)	

def initializePlugin(mobject):
	mplugin = OpenMayaMPx.MFnPlugin(mobject, MocapDataReader.kAuthor, MocapDataReader.kVersion, '2018')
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