import maya.mel as mel
import maya.cmds as cmds

pluginPath = r'D:\.....\ramp.py'
cmds.file(new=True,force=True)
cmds.loadPlugin(pluginPath)

cmds.polySphere(r=3)
cmds.rename("pSphere1","deformingMesh")
cmds.polySphere(r=3)
cmds.rename("pSphere1","collidingMesh")
cmds.move(-10,0,0)
cmds.select("deformingMesh")
deformerNode = cmds.deformer(type="MRampTest")