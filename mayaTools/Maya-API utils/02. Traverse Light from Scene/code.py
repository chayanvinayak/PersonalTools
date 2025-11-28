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
    print path
    dagIterator.next()