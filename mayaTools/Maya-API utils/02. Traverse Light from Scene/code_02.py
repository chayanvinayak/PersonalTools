import maya.OpenMaya as OpenMaya

dagIterator = OpenMaya.MItDag( OpenMaya.MItDag.kDepthFirst,OpenMaya.MFn.kLight )
dagNodeFn = OpenMaya.MFnDagNode()
while( not dagIterator.isDone() ):            
    # Obtain the current item.
    currentObj = dagIterator.currentItem()
    # Make our dag node function set operate on the current object.
    dagNodeFn.setObject( currentObj )
    # Extract the dag node information to print.
    name = dagNodeFn.name()
    type = currentObj.apiTypeStr()
    path = dagNodeFn.fullPathName()
    

    if type == "kVolumeLight":
    	print "Volume Light      : "+ path
    elif type == "kAreaLight":
    	print "Area Light        : "+ path    
    elif type == "kSpotLight":
    	print "Spot Light        : "+ path     
    elif type == "kPointLight":
    	print "Point Light       : "+ path  
    elif type == "kDirectionalLight":
    	print "Directional Light : "+ path     	
    elif type == "kAmbientLight":
    	print "Ambient Light     : "+ path     	    	
    	       	   
    dagIterator.next()