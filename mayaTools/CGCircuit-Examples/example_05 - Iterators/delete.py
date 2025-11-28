import maya.OpenMaya as OpenMaya

dagIterator = OpenMaya.MItDag(OpenMaya.MItDag.kDepthFirst , OpenMaya.MFn.kInvalid )

dagNodeFn = OpenMaya.MFnDagNode()

while(not dagIterator.isDone()):
	currentObj = dagIterator.currentItem()
	depth = dagIterator.depth()
	dagNodeFn.setObject(currentObj)
	
	
	name = dagNodeFn.name()
	type = currentObj.apiTypeStr()
	path = dagNodeFn.fullPathName() 
	
	printOut  =""
	for i range(0,depth):
		printOut += "------>"
		
	printOut += name + "  :  " + type #+ "  :  " + path 
	
	dagIterator.next()