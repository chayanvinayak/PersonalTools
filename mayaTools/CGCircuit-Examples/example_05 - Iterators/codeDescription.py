import maya.OpenMaya as OpenMaya
# --http://docs.autodesk.com/MAYAUL/2013/ENU/Maya-API-Documentation/index.html?url=files/GUID-D92830AD-7CB7-4FDD-B008-2AF1F11F0CD6.htm,topicNumber=d30e4154

# an iterator is an object that enables the user to traverse a set of data.
#Iterators are to traverse the objects.
# OpenMaya provides you following type of iterators 
#   1. MItDag  - used to traverse Dag ( used to traverse the scene. )
#   2. MItDependencyGraph   - used to traverse Dependency Graph nodes or Plugs.
#                           -  eg: http://rabidsquirrelgames.googlecode.com/svn/trunk/Maya%20plugin/fileExportCmd.py   
#   3. MItMeshEdge   -  used to iterate over the edges of a polygon.
#   4. MItMeshVertex -  used to iterate over the vertices of a polygon.
#   5. MItMeshPolygon - used to iterate over the faces of a polygon.
#   6. MItSurfaceCV - used to iterate over the CVs of a NURBS surface.
 

# Traversing full Scene
dagIterator = OpenMaya.MItDag( OpenMaya.MItDag.kDepthFirst,OpenMaya.MFn.kInvalid )

# first arguments is to define the type of iteration/search

# second argument is to define the filteration .
# kInvalid - means Filteration Disabled i.e. filter out nothing just pass on whatever is found in the scene.



dagNodeFn = OpenMaya.MFnDagNode()
# We will create a Dag Node function set.
# And as we know The DAG is a graph that describes the hierarchy of the objects in the model. 
# And DAG Node is a node of that graph which represents each object.


# Traverse the scene.

#MItDag Iterator comes with some helping functions using which we can check :
#               if the iterator has traversed complete graph 
#               or at which depth it is.
#               or at which object of the graph it it.



# So the first thing we are going to do is to run the iterator while its done iterating or traversing.
while( not dagIterator.isDone() ):            
    # Obtain the current item.
    currentObj = dagIterator.currentItem()
	# currentItem returns MObject pointing to the current DAG Node where the iterator is at.
	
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