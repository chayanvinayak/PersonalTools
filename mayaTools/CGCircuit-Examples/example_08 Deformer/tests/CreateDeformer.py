import maya.mel as mel
import maya.cmds as cmds
cmds.file(new=True,force=True)
cmds.loadPlugin(pluginPath)

cmds.polySphere(r=3)
cmds.rename("pSphere1","deformingMesh")

cmds.polySphere(r=3)
cmds.rename("pSphere1","collidingMesh")

cmds.move(-10,0,0)

cmds.select("deformingMesh")
cmds.deformer(type="Collision")

cmds.connectAttr("collidingMeshShape.worldMesh[0]","Collision1.collisionMesh",f=True)
cmds.connectAttr("collidingMesh.matrix","Collision1.collideMatrix",f=True)