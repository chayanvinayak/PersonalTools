dir = r'C:\Users\Chayan Vinayak\Documents\My Dropbox\ZbrushFile\Hweight'
import sys
import maya.cmds as cmds
path = sys.path
path.append(dir)
import skin
reload(skin)
path.remove(dir)

def exportWeight(meshName):
	objName = meshName
	weightFile = r'C:\Work\Pee Poo & Fart\russell\weights'+"\\"+meshName.strip(" ")+'.txt'
	print weightFile
	Obj = skin.Skin(objName)	
	Obj.writeWeightsToFile(weightFile)

	
# Export weight to file
items = cmds.ls(sl=True)
for item in items:	
	exportWeight(item)

# Import weights and Bind
items = cmds.ls(sl=True)
for item in items:	
	exportWeight(item)	
	objName = item
	weightFile = r'C:\Work\Pee Poo & Fart\russell\weights'+"\\"+item.strip(" ")+'.txt'
	Obj.unbind()
	skin.skinMeshFromWeightFile (objName, weightFile)
