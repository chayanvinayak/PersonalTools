import maya.OpenMaya as OpenMaya
# -- http://docs.autodesk.com/MAYAUL/2013/ENU/Maya-API-Documentation/index.html?url=files/GUID-D92830AD-7CB7-4FDD-B008-2AF1F11F0CD6.htm,topicNumber=d30e4154

# Traversing full Scene
dagIterator = OpenMaya.MItDag( OpenMaya.MItDag.kDepthFirst,OpenMaya.MFn.kInvalid )
dagNodeFn = OpenMaya.MFnDagNode()
# Traverse the scene.
while( not dagIterator.isDone() ):            
    # Obtain the current item.
    currentObj = dagIterator.currentItem()
    depth = dagIterator.depth()
    
    # Make our dag node function set operate on the current object.
    dagNodeFn.setObject( currentObj )
               
    # Extract the dag node information to print.
    name = dagNodeFn.name()
    type = currentObj.apiTypeStr()
    path = dagNodeFn.fullPathName()
    
    # generate our output by first incrementing the tabs based on the depth
    # of the current object. This formats our output nicely.
    output = ''
    for i in range( 0, depth ):
        output += '\t'
        
    output += name + ': ' + type + ' [' + path + ']'
    print output
    
    # Increment to the next item.
    dagIterator.next()