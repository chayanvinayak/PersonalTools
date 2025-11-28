import sys
import maya.OpenMaya as OpenMaya
import maya.OpenMayaMPx as OpenMayaMPx
import math


# https://www.gamasutra.com/blogs/VivekTank/20180806/323709/How_to_work_with_Bezier_Curve_in_Games_with_Unity.php

nodeName = "IKFKRotationBlendNode"
nodeId = OpenMaya.MTypeId(0x00136580)

class IKFKRotationBlendNode(OpenMayaMPx.MPxNode):

	ik_p0 = OpenMaya.MObject()
	ik_p1 = OpenMaya.MObject()
	ik_p2 = OpenMaya.MObject()

	fk_p0 = OpenMaya.MObject()
	fk_p1 = OpenMaya.MObject()
	fk_p2 = OpenMaya.MObject()

	p0 = OpenMaya.MObject()
	p1 = OpenMaya.MObject()
	p2 = OpenMaya.MObject()

	blend = OpenMaya.MObject()

	# 1. Constructor
	def __init__(self):
		OpenMayaMPx.MPxNode.__init__(self)

	def compute(self, plug, dataBlock):
		if ( plug == IKFKRotationBlendNode.p0 or plug == IKFKRotationBlendNode.p1 or plug == IKFKRotationBlendNode.p2):

			dataHandle_ik_p0 = dataBlock.inputValue(IKFKRotationBlendNode.ik_p0)
			dataHandle_ik_p1 = dataBlock.inputValue(IKFKRotationBlendNode.ik_p1)
			dataHandle_ik_p2 = dataBlock.inputValue(IKFKRotationBlendNode.ik_p2)

			dataHandle_fk_p0 = dataBlock.inputValue(IKFKRotationBlendNode.fk_p0)
			dataHandle_fk_p1 = dataBlock.inputValue(IKFKRotationBlendNode.fk_p1)
			dataHandle_fk_p2 = dataBlock.inputValue(IKFKRotationBlendNode.fk_p2)
		
			dataHandle_blend = dataBlock.inputValue(IKFKRotationBlendNode.blend)

			# mVec_ik_p0 = dataHandle_ik_p0.asFloatVector()
			# mVec_ik_p1 = dataHandle_ik_p1.asFloatVector()
			# mVec_ik_p2 = dataHandle_ik_p2.asFloatVector()

			# mVec_fk_p0 = dataHandle_fk_p0.asFloatVector()
			# mVec_fk_p1 = dataHandle_fk_p1.asFloatVector()
			# mVec_fk_p2 = dataHandle_fk_p2.asFloatVector()


			# NOTE : we can not use matrix for joints because Joint orient is also included 
			#        in rotation read from Matrix so we will have to independently read 
			#        Rotation property

			# IK - Joints

			mMatrix_ik_p0 = dataHandle_ik_p0.asMatrix()
			mMatrix_ik_p1 = dataHandle_ik_p1.asMatrix()
			mMatrix_ik_p2 = dataHandle_ik_p2.asMatrix()

			mMatrix_ik_p0 = OpenMaya.MTransformationMatrix(mMatrix_ik_p0)
			mMatrix_ik_p1 = OpenMaya.MTransformationMatrix(mMatrix_ik_p1)
			mMatrix_ik_p2 = OpenMaya.MTransformationMatrix(mMatrix_ik_p2)

			mEuler_ik_p0 = mMatrix_ik_p0.eulerRotation()
			mEuler_ik_p1 = mMatrix_ik_p1.eulerRotation()
			mEuler_ik_p2 = mMatrix_ik_p2.eulerRotation()

			mVector_ik_p0 = mEuler_ik_p0.asVector()
			mVector_ik_p1 = mEuler_ik_p0.asVector()
			mVector_ik_p2 = mEuler_ik_p0.asVector()	

			# FK - Joints 

			mMatrix_fk_p0 = dataHandle_fk_p0.asMatrix()
			mMatrix_fk_p1 = dataHandle_fk_p1.asMatrix()
			mMatrix_fk_p2 = dataHandle_fk_p2.asMatrix()

			mMatrix_fk_p0 = OpenMaya.MTransformationMatrix(mMatrix_fk_p0)
			mMatrix_fk_p1 = OpenMaya.MTransformationMatrix(mMatrix_fk_p1)
			mMatrix_fk_p2 = OpenMaya.MTransformationMatrix(mMatrix_fk_p2)		

			mEuler_fk_p0 = mMatrix_fk_p0.eulerRotation()
			mEuler_fk_p1 = mMatrix_fk_p1.eulerRotation()
			mEuler_fk_p2 = mMatrix_fk_p2.eulerRotation()	

			mVector_fk_p0 = mEuler_fk_p0.asVector()
			mVector_fk_p1 = mEuler_fk_p0.asVector()
			mVector_fk_p2 = mEuler_fk_p0.asVector()	

			print mEuler_fk_p0.x, mEuler_fk_p0.y, mEuler_fk_p0.z
			print mVector_fk_p0.x, mVector_fk_p0.y, mVector_fk_p0.z

			t  = dataHandle_blend.asDouble()

			# mVector_p0 = (mVector_fk_p0 - mVector_ik_p0) * t + mVector_ik_p0
			# mVector_p1 = (mVector_fk_p1 - mVector_ik_p1) * t + mVector_ik_p1
			# mVector_p2 = (mVector_fk_p2 - mVector_ik_p2) * t + mVector_ik_p2

			mVector_p0 = mVector_fk_p0 + ((mVector_ik_p0 - mVector_fk_p0) * t)
			mVector_p1 = mVector_fk_p1 + ((mVector_ik_p1 - mVector_fk_p1) * t)
			mVector_p2 = mVector_fk_p2 + ((mVector_ik_p2 - mVector_fk_p2) * t)


			# p0 = (mVec_fk_p0 - mVec_ik_p0) * t + mVec_ik_p0;
			# p1 = (mVec_fk_p1 - mVec_ik_p1) * t + mVec_ik_p1;
			# p2 = (mVec_fk_p2 - mVec_ik_p2) * t + mVec_ik_p2;

			dataHandleOut = dataBlock.outputValue(IKFKRotationBlendNode.p0)
			dataHandleOut.setMVector(mVector_p0)
			dataHandleOut = dataBlock.outputValue(IKFKRotationBlendNode.p1)
			dataHandleOut.setMVector(mVector_p1)
			dataHandleOut = dataBlock.outputValue(IKFKRotationBlendNode.p2)
			dataHandleOut.setMVector(mVector_p2)

			#- Tell Maya the plug is now clean
			dataBlock.setClean(plug)

		else:
			return OpenMaya.kUnknownParameter

def nodeCreator():
	nodePrt = OpenMayaMPx.asMPxPtr(IKFKRotationBlendNode())
	return nodePrt

def nodeInitializer():
	nAttr = OpenMaya.MFnNumericAttribute()
	matrixAttr = OpenMaya.MFnMatrixAttribute()

	# 1. Define inputs and outputs
	# Input1 ----------------
	IKFKRotationBlendNode.ik_p0 = matrixAttr.create("ik_p0", "ik_p0")
	matrixAttr.setChannelBox(1)
	matrixAttr.setKeyable(1)
	matrixAttr.setStorable(1)
	matrixAttr.setReadable(0)
	matrixAttr.setWritable(1)

	IKFKRotationBlendNode.ik_p1 = matrixAttr.create( "ik_p1", "ik_p1")
	matrixAttr.setKeyable(1)
	matrixAttr.setStorable(1)
	matrixAttr.setReadable(0)
	matrixAttr.setWritable(1)

	IKFKRotationBlendNode.ik_p2 = matrixAttr.create( "ik_p2", "ik_p2")
	matrixAttr.setKeyable(1)
	matrixAttr.setStorable(1)
	matrixAttr.setReadable(0)
	matrixAttr.setWritable(1)

	IKFKRotationBlendNode.fk_p0 = matrixAttr.create( "fk_p0", "fk_p0")
	matrixAttr.setKeyable(1)
	matrixAttr.setStorable(1)
	matrixAttr.setReadable(0)
	matrixAttr.setWritable(1)

	IKFKRotationBlendNode.fk_p1 = matrixAttr.create( "fk_p1", "fk_p1")
	matrixAttr.setKeyable(1)
	matrixAttr.setStorable(1)
	matrixAttr.setReadable(0)
	matrixAttr.setWritable(1)

	IKFKRotationBlendNode.fk_p2 =  matrixAttr.create( "fk_p2", "fk_p2")
	matrixAttr.setKeyable(1)
	matrixAttr.setStorable(1)
	matrixAttr.setReadable(0)
	matrixAttr.setWritable(1)


	# Blend ----------------
	IKFKRotationBlendNode.blend = nAttr.create("blend", "bl", OpenMaya.MFnNumericData.kDouble, 0.0)
	nAttr.setStorable(1)
	nAttr.setKeyable(1)
	nAttr.setWritable(1)
	nAttr.setReadable(1)


	# Output ----------------

	IKFKRotationBlendNode.p0  = nAttr.createPoint( "result_p0", "p0" )
	nAttr.setStorable(0)
	nAttr.setHidden(0)
	nAttr.setReadable(1)
	nAttr.setWritable(0)

	IKFKRotationBlendNode.p1  = nAttr.createPoint( "result_p1", "p1" )
	nAttr.setStorable(0)
	nAttr.setHidden(0)
	nAttr.setReadable(1)
	nAttr.setWritable(0)

	IKFKRotationBlendNode.p2  = nAttr.createPoint( "result_p2", "p2" )
	nAttr.setStorable(0)
	nAttr.setHidden(0)
	nAttr.setReadable(1)
	nAttr.setWritable(0)


	# 2. Add Attributes
	IKFKRotationBlendNode.addAttribute(IKFKRotationBlendNode.ik_p0)
	IKFKRotationBlendNode.addAttribute(IKFKRotationBlendNode.ik_p1)
	IKFKRotationBlendNode.addAttribute(IKFKRotationBlendNode.ik_p2)
	IKFKRotationBlendNode.addAttribute(IKFKRotationBlendNode.fk_p0)
	IKFKRotationBlendNode.addAttribute(IKFKRotationBlendNode.fk_p1)
	IKFKRotationBlendNode.addAttribute(IKFKRotationBlendNode.fk_p2)
	IKFKRotationBlendNode.addAttribute(IKFKRotationBlendNode.blend)

	IKFKRotationBlendNode.addAttribute(IKFKRotationBlendNode.p0)
	IKFKRotationBlendNode.addAttribute(IKFKRotationBlendNode.p1)
	IKFKRotationBlendNode.addAttribute(IKFKRotationBlendNode.p2)


	# 3. Define Affects
	IKFKRotationBlendNode.attributeAffects(IKFKRotationBlendNode.ik_p0, IKFKRotationBlendNode.p0)
	IKFKRotationBlendNode.attributeAffects(IKFKRotationBlendNode.fk_p0, IKFKRotationBlendNode.p0)
	IKFKRotationBlendNode.attributeAffects(IKFKRotationBlendNode.blend, IKFKRotationBlendNode.p0)	

	IKFKRotationBlendNode.attributeAffects(IKFKRotationBlendNode.ik_p1, IKFKRotationBlendNode.p1)
	IKFKRotationBlendNode.attributeAffects(IKFKRotationBlendNode.fk_p1, IKFKRotationBlendNode.p1)
	IKFKRotationBlendNode.attributeAffects(IKFKRotationBlendNode.blend, IKFKRotationBlendNode.p1)	

	IKFKRotationBlendNode.attributeAffects(IKFKRotationBlendNode.ik_p2, IKFKRotationBlendNode.p2)
	IKFKRotationBlendNode.attributeAffects(IKFKRotationBlendNode.fk_p2, IKFKRotationBlendNode.p2)
	IKFKRotationBlendNode.attributeAffects(IKFKRotationBlendNode.blend, IKFKRotationBlendNode.p2)	

def initializePlugin(mobject):
	mplugin = OpenMayaMPx.MFnPlugin(mobject)
	try:
		mplugin.registerNode(nodeName, nodeId, nodeCreator, nodeInitializer)
	except:
		sys.stderr.write("Failed to register node: %s" % kPluginNodeTypeName)
		raise

# Uninitialize the script plug-in
def uninitializePlugin(mobject):
	mplugin = OpenMayaMPx.MFnPlugin(mobject)
	try:
		mplugin.deregisterNode(nodeId)
	except:
		sys.stderr.write("Failed to deregister node: %s" % kPluginNodeTypeName)
		raise


