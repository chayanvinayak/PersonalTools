import maya.cmds as cmds
import maya.OpenMaya as om
sphere1 = cmds.polySphere(r=1)
sel = om.MSelectionList()
sel.add(sphere1[0])
path = om.MDagPath()

sel.getDagPath(0, path)
print(path.fullPathName())
print(path.apiType())

path.extendToShape()
print(path.fullPathName())
print(path.apiType())

path.pop()
print(path.fullPathName())
print(path.apiType())

path.extendToShape()
print(path.fullPathName())
print(path.apiType())