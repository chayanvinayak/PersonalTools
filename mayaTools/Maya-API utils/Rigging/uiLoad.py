import os
import sys
from PySide2 import QtUiTools
from PySide2 import QtGui
from PySide2 import QtCore
from PySide2 import QtWidgets
import importlib  # for reload() a module in Python3

# Ui file
# pyside2-uic "C:\gitRepo\mayaTools\Maya-API utils\Rigging\uiFile_designer.ui" -o "C:\gitRepo\mayaTools\Maya-API utils\Rigging\uiFile.py"
# Tips :
# 1. Add Grid Layout in different sections in Qt Designer otherwise size does not look right in Maya
# 2. Set QMainWindow to document mode in QtDesigner

import uiFile
importlib.reload(uiFile)

import autoRigger as ar
importlib.reload(ar)

import skinning 
importlib.reload(skinning)

import meshLib
importlib.reload(meshLib)

# import Facial_moCap
# importlib.reload(Facial_moCap)

# from Facial_moCap import FMoCapSetup


def IsMaya():
	try:
		import maya.cmds as cmds
		cmds.about(v=True)
		return True
	except:
		return False

isMaya = IsMaya()

try:
	from shiboken2 import wrapInstance
	import maya.cmds as cmds
	import maya.OpenMayaUI as MayaUI
	import maya.cmds as cmds
except:
	pass


class LoadTool(QtWidgets.QMainWindow):
	def __init__(self):
		if isMaya:
			self.parent = wrapInstance(int(MayaUI.MQtUtil.mainWindow()), QtWidgets.QMainWindow)
			super(LoadTool, self).__init__(self.parent)
		else:
			self.parent = None
			super(LoadTool, self).__init__()
			
		# load python file
		self.window = uiFile.Ui_FacialRigging()
		self.window.setupUi(self)
		self.connectInterface(self.window)
		
		# DragEvent for window
		self.window.dragEnterEvent = self.dragEnterEvent

	def connectInterface(self, window):
		self.window.btn_rightEyeMesh.clicked.connect(self.onBtnRightEyeMesh)
		self.window.btn_leftEyeMesh.clicked.connect(self.onBtnLeftEyeMesh)
		self.window.btn_genUpperEyeControls.clicked.connect(self.onBtnGenUpperEyeLidControls)
		self.window.btn_genLowerEyeControls.clicked.connect(self.onBtnGenLowerEyeLidControls)
		self.window.btn_genEyebrowControls.clicked.connect(self.onBtnGenEyebrowControls)
		self.window.btn_genCheekControls.clicked.connect(self.onBtnGenCheeksControls)
		self.window.btn_genNoseControls.clicked.connect(self.onBtnGenNoseControls)
		self.window.btn_genUpperLipControls.clicked.connect(self.onBtnGenUpperLipControls)
		self.window.btn_genLowerLipControls.clicked.connect(self.onBtnGenLowerLipControls)
		self.window.btn_ribbonFromSel.clicked.connect(self.onBtnRibbonFromSel)
		self.window.btn_createJointAtCenter.clicked.connect(self.onBtnCreateJointAtCenter)
		self.window.btn_orientJoints.clicked.connect(self.onBtnOrientJointChain)
		self.window.btn_ikfkBlend.clicked.connect(self.onBtnIkfkBlend)
		self.window.btn_createArmRig.clicked.connect(self.onBtnCreateArmRig)
		self.window.btn_createLegRig.clicked.connect(self.onBtnCreateLegRig)
		# skinning ---
		self.window.btn_sourceEdge.clicked.connect(self.setSourceVertices)
		self.window.btn_destinationEdge.clicked.connect(self.setDestVerticesAndCopyWeights)

		# Facial MoCap --
		#self.window.btn_facialPoseSetup.clicked.connect(self.facialPoseSetup)
		#self.window.btn_editFacialPoses.clicked.connect(self.editFacialPoses)	
		
	def onBtnRightEyeMesh(self):
		print("Clicked")
		rightEyeMeshName = cmds.ls(sl=True, l=True)[0]
		ar.rightEyeMesh = rightEyeMeshName
		self.window.label_rightEyeMesh.setText(ar.rightEyeMesh)
	
	def onBtnLeftEyeMesh(self):
		leftEyeMeshName = cmds.ls(sl=True, l=True)[0]
		ar.leftEyeMesh = leftEyeMeshName
		self.window.label_leftEyeMesh.setText(ar.leftEyeMesh)

	def onBtnGenUpperEyeLidControls(self):
		isSymmetry = self.window.checkBox_upperEye.isChecked()
		ar.CreateEyeLidRig(prefix = "Upper", createSym = isSymmetry)
	
	def onBtnGenLowerEyeLidControls(self):
		isSymmetry = self.window.checkBox_lowerEye.isChecked()
		ar.CreateEyeLidRig(prefix = "Lower", createSym = isSymmetry)
	
	def onBtnGenUpperLipControls(self):
		ar.CreateSymmetricalRig("upper_lips", "Face_M", True)

	def onBtnGenLowerLipControls(self):
		ar.CreateSymmetricalRig("lower_lips", "JawEnd_M",  False)

	def onBtnGenCheeksControls(self):
		ar.CreateSymmetricalRig("cheeks", "Face_M", False)
	
	def onBtnGenNoseControls(self):
		ar.CreateSymmetricalRig("nose", "Face_M",  False)

	def onBtnGenEyebrowControls(self):
		ar.CreateSymmetricalRig("eyeBrow", "Face_M", ctrl_zPos = [0,0,0.3])

	def onBtnRibbonFromSel(self):
		ar.CreateRibbonFromSelected()
	
	def onBtnCreateJointAtCenter(self):
		ar.CreateJointAtCenterOfSelectedEdges()

	def onBtnOrientJointChain(self):
		ar.OrientJointChain()

	def onBtnIkfkBlend(self):
		ar.ConnectIKFKBlendWithSelectedJoint()
	
	def onBtnCreateArmRig(self):
		ar.CreateArmRig(isBendy=self.window.checkBox_armBendy.isChecked())

	def onBtnCreateLegRig(self):
		ar.CreateLegRig(isBendy=self.window.checkBox_legBendy.isChecked())
		
	def dragEnterEvent(self, e):
		print (e.mimeData())
		if e.mimeData().hasUrls:
			e.accept()
		else:
			e.ignore()

	def setSourceVertices(self):
		self.sourceVerts = meshLib.GetSelectedVertexInfo()[0]
	
	def setDestVerticesAndCopyWeights(self):
		self.destVerts = meshLib.GetSelectedVertexInfo()[0]
		skinning.TransferVertWeights(self.sourceVerts, self.destVerts)

	# def facialPoseSetup(self):
	#	 FMoCapSetup.SetupFacialMoCapWithSelectedJoints()

	# def editFacialPoses(self):
	#	 TODO: Fix this 
	#	 Facial_moCap.ui.uiLoadFace

if not isMaya:
	app = QtWidgets.QApplication(sys.argv)
	tool = LoadTool()
	tool.show()
	sys.exit(app.exec_())
else:
	try:
		if cmds.window(tool.window, q=True, exists=True):
			cmds.deleteUI(tool.window)
		if cmds.dockControl(tool.objectName()+'Win_dock', q=1, ex=1):
			cmds.deleteUI(tool.objectName()+'Win_dock')
	except:
		pass

	tool = LoadTool()
	allowedAreas = ['right', 'left']
	try:
		renderToolLayout = cmds.paneLayout(configuration='single', width=350, height=400)
		docControl = cmds.dockControl(tool.objectName()+'Win_dock', allowedArea=allowedAreas, area='right', content=renderToolLayout, label=tool.objectName())
		cmds.control(tool.objectName(), e=True, p=renderToolLayout)
	except:
		tool.show()
		print(sys.exc_info())
		pass