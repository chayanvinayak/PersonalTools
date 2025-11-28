import maya.cmds as cmds
import maya.OpenMaya as OpenMaya
import sys,os

try:
	cmds.loadPlugin("C:/Program Files/Autodesk/Maya2012/bin/plug-ins/objExport.mll")
	print "Plugin loaded"
except:
	print "Plugin loaded"


fileFullPath = cmds.file(q=True, sn=True)
# create a directory 
fileFullPath = cmds.file(q=True, sn=True).split("/")[:-1]
exportDirectory = ""
for i in fileFullPath:
	exportDirectory = exportDirectory + i + "/"
	
try:	
	os.mkdir(exportDirectory+"obj")
except:
	pass
# Create a Export txt file
fileName = i
exportFileHandle = open(exportDirectory + fileName+".txt","w")
exportFileHandleError = open(exportDirectory + fileName+"_error.txt","w")


dagIterator = OpenMaya.MItDag( OpenMaya.MItDag.kDepthFirst,OpenMaya.MFn.kInvalid )
dagNodeFn = OpenMaya.MFnDagNode()

while( not dagIterator.isDone() ):            
	# Obtain the current item.
	currentObj = dagIterator.currentItem()
	type = currentObj.apiTypeStr()

	# Make our dag node function set operate on the current object.
	dagNodeFn.setObject( currentObj )
	# Extract the dag node information to print.
	name = dagNodeFn.name()
	
	dagNodeFn.fullPathName()
	type = currentObj.apiTypeStr()
	path = dagNodeFn.fullPathName()
	r = dagNodeFn.typeId()
	r.id()
	if not (name == "world" or name == "groundPlane_transform"):
		parent = dagNodeFn.parent(0)
		parentMFnDagNode = OpenMaya.MFnDagNode(parent)
		parentName = parentMFnDagNode.name()
	
		dagNodeFn.setObject( parent )
		'''
		grandParent = dagNodeFn.parent(0)
		grandParent.apiTypeStr()
		grandParentMFnDagNode = OpenMaya.MFnDagNode(grandParent)
		grandParentName = grandParentMFnDagNode.name()
		'''
		#print (name+","+ parentName +"\r\n" )
	
		try:
			# only for kTransform of Groups and Camera.
			# 1481003597 is the id of "Group" node 
			if (type == "kTransform" and dagNodeFn.typeId().id()==1481003597) :
				exportFileHandle.write(name+"->kTransform"+","+ parentName + '\r\n')
			if type == "kCamera" and name=="renderCameraShape":
				exportFileHandle.write(name+"->kCamera"+","+ parentName + '\r\n')				
			if type == "kMesh":
				OpenMaya.MGlobal.selectByName(name)
				#cmds.file(exportDirectory+"obj/"+name,force=True,options="groups=0;ptgroups=0;materials=0;smoothing=1;normals=1",typ="OBJexport",pr=True,es=True)
				exportFileHandle.write(name+"->kMesh"+","+ parentName + '\r\n')
		except:
			try:
				OpenMaya.MGlobal.selectByName(dagNodeFn.fullPathName())
				#cmds.file(exportDirectory+"obj/"+name,force=True,options="groups=0;ptgroups=0;materials=0;smoothing=1;normals=1",typ="OBJexport",pr=True,es=True)
			except:
				exportFileHandleError.write(name+'\r\n' )
	
	OpenMaya.MGlobal.clearSelectionList()
	dagIterator.next()
exportFileHandle.close()
exportFileHandleError.close()




















# Importing Scene
# Read Export File Information

import maya.OpenMaya as OpenMaya
import maya.cmds as cmds
exportDirectory = r'Z:\ThemePark\maya\scenes\environment\east\city\est_cit_prk\\'
fileName = "est_cit_prk"
dagNodeFn = OpenMaya.MFnDagNode()

importFileHandle =  open(exportDirectory + fileName+".txt","r")
fileContent = importFileHandle.read()
fileContent = fileContent.split("\r\n")
importFileHandle.close()

# Import Objs based on the the Export File Info 

for line in fileContent:
	objFileName, parentNodeName = line.split(",")
	OpenMaya.MGlobal.clearSelectionList()
	
	objName,objType = objFileName.split("->")
	
	print objName

	if objType == "kTransform":
		mFnDagNode = OpenMaya.MFnDagNode()
		parent_MObj = OpenMaya.MObject()
		object_MObj = mFnDagNode.create(OpenMaya.MTypeId(1481003597),objName)	
		
		if parentNodeName != "world":
			mSelectionList = OpenMaya.MSelectionList()
			# If Parent exists then parent the relationship
			# Else create node and then parent the relationship
			try:
				mSelectionList.add(parentNodeName)
				mSelectionList.getDependNode(0,parent_MObj)
			except:
				parent_MObj = mFnDagNode.create(OpenMaya.MTypeId(1481003597),parentNodeName)				
			# Set DagNode Function sets 
			parentMFnDagNode = OpenMaya.MFnDagNode(parent_MObj)
			childMFnDagNode = OpenMaya.MFnDagNode(object_MObj)
			# Set child 
			parentMFnDagNode.addChild(object_MObj)

	
	elif objType == "kCamera":
		mFnDagNode = OpenMaya.MFnDagNode()
		object_MObj = mFnDagNode.create(OpenMaya.MTypeId(1145258317),objName)	
	
	elif objType == "kMesh":
		cmds.file(exportDirectory+"obj/"+ objName+".obj",i=True,type="OBJ",ra=True,rdn=True,rpr=objName,options="mo=1",pr=True,loadReferenceDepth="all" )
		cmds.rename(objName+"_Mesh",objName)
		parent_MObj = OpenMaya.MObject()
		object_MObj = OpenMaya.MObject()
		mSelectionList = OpenMaya.MSelectionList()
		mSelectionList.add(parentNodeName)
		mSelectionList.add(objName)
		mSelectionList.getDependNode(0,parent_MObj)
		mSelectionList.getDependNode(0,object_MObj)
		
		# Set DagNode Function sets 
		parentMFnDagNode = OpenMaya.MFnDagNode(parent_MObj)
		childMFnDagNode = OpenMaya.MFnDagNode(object_MObj)
		# Set child 
		parentMFnDagNode.addChild(object_MObj)				
		

	if parentNodeName != "world" and parentNodeName != "renderCamera" :
		# If node already exist with the name then parent the child node 
		# else create the node first and then parent it
		
		parentMObj = OpenMaya.MObject()
		try:
			#OpenMaya.MGlobal.selectByName(parentNodeName)
			mSelectionList = OpenMaya.MSelectionList()
			mSelectionList.add(parentNodeName)
			mSelectionList.getDependNode(0,parentMObj)
		except:
			mFnDagNode = OpenMaya.MFnDagNode()
			parentMObj = mFnDagNode.create(OpenMaya.MTypeId(1481003597),parentNodeName)
	
		dagNodeFn.setObject( parentMObj )
		dagNodeFn.name()
	
		childNodeName = objName
		
		# We need MObject, MSelectionList and MFnDagNode ( Dag Node function set for this )
		childMObj = OpenMaya.MObject()
		mSelectionList = OpenMaya.MSelectionList()
		
		mSelectionList.add(childNodeName)
		
		# get dependency node of parent and child from 0,1 place of selection list respectively
		mSelectionList.getDependNode(0,childMObj)
		
		# Set DagNode Function sets 
		parentMFnDagNode = OpenMaya.MFnDagNode(parentMObj)
		childMFnDagNode = OpenMaya.MFnDagNode(childMObj)
		parentMFnDagNode.name()
		childMFnDagNode.name()
		# Set child 
		parentMFnDagNode.addChild(childMObj)
		
		
		
		
		
-----------------------------------

		
		
		




