import maya.OpenMaya as OpenMaya
idCallBack = OpenMaya.MCommandMessage.addCommandCallback(calbackFunc)
OpenMaya.MCommandMessage.removeCallback(idCallBack)


def calbackFunc(*args):
	print args