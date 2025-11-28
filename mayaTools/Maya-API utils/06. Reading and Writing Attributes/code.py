import maya.cmds as cmds
import maya.mel as mel
import maya.OpenMaya as OpenMaya

selectedObjects = cmds.ls(sl = True)
selectedObj = selectedObjects[0]

# 1. Create a Selection List
mSel = OpenMaya.MSelectionList()
mSel.add(selectedObj)

# 2. Create MObject and MDagPath
mObj = OpenMaya.MObject()

# 3. Request Dependency Node of the object
mSel.getDependNode(0,mObj)

# 4. Dependency Node function set
mFnDependNode = OpenMaya.MFnDependencyNode(mObj)

# 5. Read Property or plug
mPlug = mFnDependNode.findPlug("translateX")
value = mPlug.asDouble()

# 6. Set Property or plug
mPlug.setDouble(value)