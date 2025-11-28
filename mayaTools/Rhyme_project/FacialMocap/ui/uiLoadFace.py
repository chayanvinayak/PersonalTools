
# [Shell Export script]
#
# Before running this script make sure you follow following steps:
#
# Step 1: Install Miniconda: https://conda.io/miniconda.html
# Step 2: Go to Anaconda Prompt (start-> Anaconda3 -> Anaconda prompt)
# Step 3: conda config --add channels conda-forge
# Step 4: conda install pyside2
#
# Ui file
# python C:\Python27\miniconda2\Library\bin\pyside2-uic "C:\gitRepo\mayaTools\Maya-API utils\Facial_moCap\ui\uiFile.ui" -o "C:\gitRepo\mayaTools\Maya-API utils\Facial_moCap\ui\uiFile.py"
# Tips :
# 1. Add Grid Layout in different sections in Qt Designer otherwise size does not look right in Maya
# 2. Set QMainWindow to document mode in QtDesigner


import os
import sys
from PySide2 import QtUiTools
from PySide2 import QtGui
from PySide2 import QtCore
from PySide2 import QtWidgets
import FMoCapSetup
import importlib  # for reload() a module in Python3


ui_root = os.path.dirname(__file__)
print(ui_root)

sys.path.append(ui_root)
sys.path.append(os.path.dirname(ui_root))

from ui import uiPoseLib
importlib.reload(uiPoseLib)

try:
	from shiboken2 import wrapInstance
	import maya.cmds as cmds
	import maya.OpenMayaUI as MayaUI
	import maya.OpenMaya as OpenMaya
	import maya.cmds as cmds
except:
	pass

def IsMaya():
	try:
		import maya.cmds as cmds
		cmds.about(v=True)
		return True
	except:
		return False

isMaya = IsMaya()

existing_callbacks = []

class LoadUI(QtWidgets.QMainWindow):
	def __init__(self):
		if isMaya:
			self.parent = wrapInstance(int(MayaUI.MQtUtil.mainWindow()), QtWidgets.QMainWindow)
			super(LoadUI, self).__init__(self.parent)
		else:
			self.parent = None
			super(LoadUI, self).__init__()
			
		# load python file
		self.window = uiPoseLib.Ui_FacialMoCap()
		self.window.setupUi(self)
		self.connectInterface(self.window)
		
		# DragEvent for window
		self.window.dragEnterEvent = self.dragEnterEvent


	def connectInterface(self, window):
		try:
			self.window.btn_createFaceControls.clicked.connect(SetupFacialMoCapWithSelectedCtrls)
		except:
			pass


def SetupFacialMoCapWithSelectedCtrls():
	FMoCapSetup.SetupFacialMoCapWithSelectedCtrls()
	LoadTool()

tool = None
def LoadTool():
	try:
		for i in range(len(existing_callbacks)):
			OpenMaya.MMessage.removeCallback(existing_callbacks[i])
	except:
		pass
	existing_callbacks = uiPoseLib.existing_callbacks

	if not isMaya:
		app = QtWidgets.QApplication(sys.argv)
		tool = LoadUI()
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

		tool = LoadUI()
		allowedAreas = ['right', 'left']
		try:
			renderToolLayout = cmds.paneLayout(configuration='single', width=350, height=400)
			docControl = cmds.dockControl(tool.objectName()+'Win_dock', allowedArea=allowedAreas, area='right', content=renderToolLayout, label=tool.objectName())
			cmds.control(tool.objectName(), e=True, p=renderToolLayout)
		except:
			tool.show()
			print(sys.exc_info())
			pass

LoadTool()