# -*- coding: utf-8 -*-
# Form implementation generated from reading ui file 'C:\gitRepo\mayaTools\Maya-API utils\Facial_moCap\ui\uiFile.ui'
#
# Created: Sun Jul 18 16:40:56 2021
#	  by: pyside2-uic 2.0.0 running on PySide2 5.6.0~a1
#
# WARNING! All changes made in this file will be lost!

import Facial_moCap
from PySide2 import QtCore, QtGui, QtWidgets
import importlib  # for reload() a module in Python3
import os, sys
import maya.cmds as cmds
import maya.OpenMaya as OpenMaya
import FMoCapSetup
importlib.reload(FMoCapSetup)
ui_root = os.path.dirname(__file__)
print(ui_root)

btn_default_color = "rgb(55, 55, 55)"
btn_selected_color = "rgb(75, 75, 125)"
btn_clicked_color = "rgb(125, 75, 75)"

existing_callbacks = []
class Ui_FacialMoCap(object):
	def setupUi(self, FacialMoCap, changeSize = True):
		self.facialMoCap = FacialMoCap
		FacialMoCap.setObjectName("FacialMoCap")
		if changeSize:
			FacialMoCap.resize(317, 900)
		self.centralwidget = QtWidgets.QWidget(FacialMoCap)
		self.centralwidget.setObjectName("centralwidget")
		self.gridLayout = QtWidgets.QGridLayout(self.centralwidget)
		self.gridLayout.setObjectName("gridLayout")
		self.scrollArea = QtWidgets.QScrollArea(self.centralwidget)
		self.scrollArea.setMinimumSize(QtCore.QSize(250, 300))
		self.scrollArea.setMaximumSize(QtCore.QSize(700, 1100))
		self.scrollArea.setWidgetResizable(True)
		self.scrollArea.setAlignment(QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft|QtCore.Qt.AlignTop)
		self.scrollArea.setObjectName("scrollArea")
		self.scrollAreaWidgetContents = QtWidgets.QWidget()
		self.scrollAreaWidgetContents.setGeometry(QtCore.QRect(0, 0, 300, 500))
		self.scrollAreaWidgetContents.setObjectName("scrollAreaWidgetContents")
		self.scrollAreaW = QtWidgets.QVBoxLayout(self.scrollAreaWidgetContents)
		self.scrollAreaW.setObjectName("scrollAreaW")
		#self.formLayout = QtWidgets.QFormLayout(self.scrollAreaWidgetContents)
		#self.formLayout.setObjectName("formLayout")
		# ------------------------------------------------------------
		self.poseUIVariables()
		self.dict_poseName_and_poseNodes = FMoCapSetup.CollectPoseNodes()
		self.facialControlSetNode = FMoCapSetup.FindFacialControlSetNode()

		if self.facialControlSetNode == None:
			 self.btn_createFaceControls = QtWidgets.QPushButton(self.centralwidget)
			 self.btn_createFaceControls.setObjectName("btn_createFaceControls")
			 self.btn_createFaceControls.setText("Create Face Controls")
			 self.btn_createFaceControls.setMinimumSize(QtCore.QSize(150, 60))
			 self.scrollAreaW.addWidget(self.btn_createFaceControls)
		else:
			self.MoCapDataReaderNode =  FMoCapSetup.FindMcCapDataReaderNode()
			i = 0
			for key, value in self.dict_poseName_and_poseNodes.items():
				mFnDepend_poseNode, mFnDepend_poseLerpNode, is_poseLerp_enabled = value
				if mFnDepend_poseLerpNode:
					self.array_mFnDepend_poseNode.append(mFnDepend_poseNode)
					self.array_mFnDepend_poseLerpNode.append(mFnDepend_poseLerpNode)
					self.poseFrame(i, key, is_poseLerp_enabled, mFnDepend_poseNode, mFnDepend_poseLerpNode, is_poseLerp_enabled)
					i = i + 1
			# ----------------------------------------------------------------
		spacerItem = QtWidgets.QSpacerItem(20, 40, QtWidgets.QSizePolicy.Minimum, QtWidgets.QSizePolicy.Expanding)
		self.scrollAreaW.addItem(spacerItem)
		self.poseImage = QtWidgets.QLabel(self.scrollAreaWidgetContents)
		self.poseImage.setMinimumSize(QtCore.QSize(400, 400))
		self.poseImage.setMaximumSize(QtCore.QSize(400, 400))
		self.poseImage.setObjectName("poseImage")
		#self.scrollAreaW.addWidget(self.poseImage)
		self.scrollArea.setWidget(self.scrollAreaWidgetContents)		
		self.gridLayout.addWidget(self.scrollArea, 0, 0, 1, 2)
		self.gridLayout.addWidget(self.poseImage, 1, 0, 1, 2)
		FacialMoCap.setCentralWidget(self.centralwidget)
		self.statusbar = QtWidgets.QStatusBar(FacialMoCap)
		self.statusbar.setObjectName("statusbar")
		FacialMoCap.setStatusBar(self.statusbar)

		self.retranslateUi(FacialMoCap)
		QtCore.QMetaObject.connectSlotsByName(FacialMoCap)
   
	def poseUIVariables(self):
		self.vLayout = []
		self.hLayout = []
		self.label_poseName = []
		self.btn_edit = []
		self.btn_save = []
		self.btn_reset = []
		self.slider_pose = []
		self.spacerItem = []
		self.frame = []
		self.widget = []
		self.formLayout = []
		self.prevEditIndex  = -1
		self.prevSelIndex = -1	
		self.array_mFnDepend_poseNode = []
		self.array_mFnDepend_poseLerpNode = []

	def poseFrame(self, i, label, isEnabled, mFnDepend_poseNode, mFnDepend_poseLerpNode, is_poseLerp_enabled):
		self.frame.append(QtWidgets.QFrame(self.scrollAreaWidgetContents))
		self.frame[i].setAutoFillBackground(True)
		self.frame[i].setStyleSheet("background-color: " + btn_default_color)
		self.frame[i].setGeometry(QtCore.QRect(10, 100, 251, 81))
		self.frame[i].setMaximumSize(QtCore.QSize(16777215, 90))
		self.frame[i].setFrameShape(QtWidgets.QFrame.StyledPanel)
		self.frame[i].setFrameShadow(QtWidgets.QFrame.Raised)
		self.frame[i].setObjectName("frame")
		poseName = mFnDepend_poseNode.name()
		self.frame[i].mousePressEvent = lambda event  : self.onChange(event, i, poseName) # =lambda event, i : self.onChange(event, i)
		#self.frame[i].setStyleSheet("background-color: rgb(r:0,g:150,b:50)")
		#self.frame[i].setStyleSheet("background-color: rgb(r:0,g:50,b:50)")
		self.formLayout.append(QtWidgets.QFormLayout(self.frame[i]))
		self.formLayout[i].setObjectName("formLayout")

		# self.widget.append(QtWidgets.QWidget(self.frame[i]))
		# self.widget[i].setGeometry(QtCore.QRect(10, 20, 231, 36))
		# self.widget[i].setObjectName("widget")

		container = self.frame[i]
		self.vLayout.append(QtWidgets.QVBoxLayout())
		self.vLayout[i].setSizeConstraint(QtWidgets.QLayout.SetMinimumSize)
		self.vLayout[i].setContentsMargins(1, 1, 1, 1)
		self.vLayout[i].setObjectName("vLayout")
		self.hLayout.append(QtWidgets.QHBoxLayout())
		self.hLayout[i].setSizeConstraint(QtWidgets.QLayout.SetMinimumSize)
		self.hLayout[i].setObjectName("hLayout")
		self.label_poseName.append(QtWidgets.QLabel(container))
		self.label_poseName[i].setFrameShape(QtWidgets.QFrame.NoFrame)
		self.label_poseName[i].setAlignment(QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft|QtCore.Qt.AlignVCenter)
		self.label_poseName[i].setObjectName("label_poseName")
		self.hLayout[i].addWidget(self.label_poseName[i])
		self.btn_edit.append(QtWidgets.QPushButton(container))
		self.btn_edit[i].setMinimumSize(QtCore.QSize(25, 25))
		self.btn_edit[i].setMaximumSize(QtCore.QSize(25, 25))
		self.btn_edit[i].setAutoDefault(False)
		self.btn_edit[i].setObjectName("btn_edit")
		self.hLayout[i].addWidget(self.btn_edit[i])
		self.btn_save.append(QtWidgets.QPushButton(container))
		self.btn_save[i].setMinimumSize(QtCore.QSize(25, 25))
		self.btn_save[i].setMaximumSize(QtCore.QSize(25, 25))
		self.btn_save[i].setObjectName("btn_save")
		self.hLayout[i].addWidget(self.btn_save[i])
		self.btn_reset.append(QtWidgets.QPushButton(container))
		self.btn_reset[i].setMinimumSize(QtCore.QSize(25, 25))
		self.btn_reset[i].setMaximumSize(QtCore.QSize(25, 25))
		self.btn_reset[i].setObjectName("btn_reset")
		self.hLayout[i].addWidget(self.btn_reset[i])
		
		self.label_poseName[i].setText(label)

		self.btn_edit[i].clicked.connect(lambda: self.editPose(i, mFnDepend_poseNode, mFnDepend_poseLerpNode, self.facialControlSetNode, self.MoCapDataReaderNode, self.dict_poseName_and_poseNodes))
		self.btn_save[i].clicked.connect(lambda: self.savePose(i, mFnDepend_poseNode, mFnDepend_poseLerpNode, self.facialControlSetNode, self.MoCapDataReaderNode, self.dict_poseName_and_poseNodes))
		self.btn_reset[i].clicked.connect(lambda: self.resetPose(i, mFnDepend_poseNode, mFnDepend_poseLerpNode, self.facialControlSetNode, self.MoCapDataReaderNode))
		
		self.btn_edit[i].setIcon(QtGui.QIcon(os.path.join(ui_root, 'icons', 'edit.png')))
		self.btn_save[i].setIcon(QtGui.QIcon(os.path.join(ui_root, 'icons', 'save.png')))
		self.btn_reset[i].setIcon(QtGui.QIcon(os.path.join(ui_root, 'icons', 'reset.png')))
		self.btn_reset[i].setVisible(False)

		self.vLayout[i].addLayout(self.hLayout[i])
		self.slider_pose.append(QtWidgets.QSlider(self.scrollAreaWidgetContents))
		self.slider_pose[i].setOrientation(QtCore.Qt.Horizontal)
		self.slider_pose[i].setObjectName("slider_pose")
		self.slider_pose[i].setStyleSheet("background-color: rgb(15,15,15)")
		self.slider_pose[i].valueChanged.connect(lambda x: self.setPoseLerpBlend(mFnDepend_poseLerpNode, x))
		existing_callbacks.append(self.setScriptJob(i, self.slider_pose[i], mFnDepend_poseLerpNode))

		self.vLayout[i].addWidget(self.slider_pose[i])
		self.vLayout[i].setStretch(0, 1)
		self.formLayout[i].setLayout(0, QtWidgets.QFormLayout.SpanningRole, self.vLayout[i])
		self.scrollAreaW.addWidget(self.frame[i])

	def editPose(self, i , mFnDepend_poseNode, mFnDepend_poseLerpNode, facialControlSetNode, moCapDataReaderNode, dict_poseName_and_poseNodes):
		if self.prevEditIndex >= 0:
			self.frame[self.prevEditIndex].setStyleSheet("background-color: " + btn_default_color)
		self.frame[i].setStyleSheet("background-color: rgb(175, 75, 75)")
		self.btn_reset[i].setVisible(True)
		self.btn_edit[i].setVisible(False)
		self.slider_pose[i].setEnabled(False)
		
		FMoCapSetup.EditPose(mFnDepend_poseNode, mFnDepend_poseLerpNode, facialControlSetNode, moCapDataReaderNode, dict_poseName_and_poseNodes)
		self.prevEditIndex = i

	def savePose(self, i , mFnDepend_poseNode, mFnDepend_poseLerpNode, facialControlSetNode, moCapDataReaderNode, dict_poseName_and_poseNodes):
		self.frame[i].setStyleSheet("background-color: " + btn_default_color)
		FMoCapSetup.SavePose(mFnDepend_poseNode, mFnDepend_poseLerpNode, facialControlSetNode, moCapDataReaderNode, dict_poseName_and_poseNodes)
		self.btn_reset[i].setVisible(False)
		self.btn_edit[i].setVisible(True)
		self.slider_pose[i].setEnabled(True)
		# we set slider to 1 because in FMoCapSetup.SavePose() blend plug is set to 1
		self.slider_pose[i].setValue(100)


	def resetPose(self, i , mFnDepend_poseNode, mFnDepend_poseLerpNode, facialControlSetNode, moCapDataReaderNode):
		self.frame[i].setStyleSheet("background-color: " + btn_default_color)
		FMoCapSetup.ResetPose(mFnDepend_poseNode, mFnDepend_poseLerpNode, facialControlSetNode, moCapDataReaderNode)
		self.btn_reset[i].setVisible(False)
		self.btn_edit[i].setVisible(True)
		self.slider_pose[i].setEnabled(True)


	def setScriptJob(self, i, qslider, mFnDepend_poseLerpNode):
		#callback_id = OpenMaya.MNodeMessage.addAttributeChangedCallback(mFnDepend_poseLerpNode.object(), self.updateSlider())
		# Understanding how lambda works in this line: https://youtu.be/_cDqqJ4h1hU
		#callback_id = OpenMaya.MNodeMessage.addNodeDirtyCallback(mFnDepend_poseLerpNode.object(), lambda msg, clientData : self.updateSlider(i, qslider, mFnDepend_poseLerpNode, msg, clientData))
		callback_id = OpenMaya.MNodeMessage.addAttributeChangedCallback(mFnDepend_poseLerpNode.object(), lambda msg, plug, otherplug, clientData : self.updateSlider(i, qslider, mFnDepend_poseLerpNode, msg, plug, clientData))
		return callback_id


	def updateSlider(self, i, qslider, mFnDepend_poseLerpNode, msg, plug, *clientData):
		if msg & OpenMaya.MNodeMessage.kAttributeSet and "blend" in plug.name().lower():
			mPlug = mFnDepend_poseLerpNode.findPlug("blend")
			if mPlug != None:
				blendVal = mPlug.asFloat()
				if blendVal >= 0.0:
					qslider.setValue(blendVal * 100)
		# print(plug.name().lower())
		
		# if msg & OpenMaya.MNodeMessage.kConnectionMade:
		# 	print("connection made")
		# if msg & OpenMaya.MNodeMessage.kConnectionBroken:
		# 	print("connection broken")
		# if msg & OpenMaya.MNodeMessage.kAttributeEval:
		# 	print("attribute eval")
		# if msg & OpenMaya.MNodeMessage.kAttributeSet:
		# 	print("attribute set")
		# if msg & OpenMaya.MNodeMessage.kAttributeLocked:
		# 	print("attribute locked")
		# if msg & OpenMaya.MNodeMessage.kAttributeUnlocked:
		# 	print("attribute unlocked")
		# if msg & OpenMaya.MNodeMessage.kAttributeAdded:
		# 	print("attribute added")
		# if msg & OpenMaya.MNodeMessage.kAttributeRemoved:
		# 	print("attribute removed")
		# if msg & OpenMaya.MNodeMessage.kAttributeRenamed:
		# 	print("attribute renamed")
		# if msg & OpenMaya.MNodeMessage.kOtherPlugSet:
		# 	print("attribute other plug set")


	def setPoseLerpBlend(self, mFnDepend_poseLerpNode, b):
		mPlug_blend = mFnDepend_poseLerpNode.findPlug("blend")
		if mPlug_blend != None:
			if mPlug_blend.isLocked():
				mPlug_blend.setLocked(False)
			mPlug_blend.setFloat(b/100.0)
			#cmds.dgdirty(mPlug_blend.name())


	def onChange(self, event, i, poseName):
		imagePath = QtGui.QImage(os.path.join(ui_root, 'poses', poseName + '.png'))
		print(os.path.join(ui_root, 'poses', poseName + '.png'))
		self.frame[i].setStyleSheet("background-color: " + btn_selected_color)
		
		pixmap = QtGui.QPixmap(imagePath)
		self.poseImage.setPixmap(pixmap)
		if self.prevSelIndex >= 0:
			self.frame[self.prevSelIndex].setStyleSheet("background-color: " + btn_default_color)
		self.prevSelIndex = i
		#self.poseImage.setIcon(QtGui.QIcon(os.path.join(ui_root, 'pose', poseName + '.png')))

	def retranslateUi(self, FacialMoCap):
		FacialMoCap.setWindowTitle(QtWidgets.QApplication.translate("FacialMoCap", "FacialMoCap", None, -1))


