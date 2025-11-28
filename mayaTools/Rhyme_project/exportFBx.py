import maya.api.OpenMaya as om
import maya.cmds as cmds

def is_shape_node(node):
    # Create an MFnDependencyNode for the given DAG node
    dep_node = om.MFnDependencyNode(node)

    # Get the function set of the node
    node_type = dep_node.type()
    print(dep_node.name() + " : " + str(dep_node.typeName))
    # Check if the node type is kShape using MFn
    if om.MFn.kShape == node_type:
        print(dep_node.name())
        return True
    return False

def delete_nodes_of_types(*nodeTypes):
    for nodeType in nodeTypes:
        # Create a selection list to store the objects found
        selectionList = om.MSelectionList()
        
        # Add all objects in the scene to the selection list
        selectionList.add("*", searchChildNamespaces=True)
        
        # Get the iterator for all objects of the specified type
        iter = om.MItSelectionList(selectionList, nodeType)
        
        # Create an empty list to collect all nodes of the specified type to delete
        nodesToDelete = []
        
        # Iterate through all found nodes of the specified type
        while not iter.isDone():
            # Get the dependency node of the current node
            nodeObj = iter.getDependNode()
            
            # Check if the node is a shape node
            if is_shape_node(nodeObj):
                # If it's a shape node, get its parent transform node
                transform_node = om.MFnDagNode(nodeObj.parent(0)).getPath()
                # Append the parent transform node's name to the list of nodes to delete
                nodesToDelete.append(om.MFnDependencyNode(transform_node).name())
            else:
                # If it's not a shape node, append the node's name to the list of nodes to delete
                nodesToDelete.append(om.MFnDependencyNode(nodeObj).name())
            
            # Move to the next item in the iterator
            iter.next()
        
        # Report found nodes
        if nodesToDelete:
            print(f"Found nodes of type {nodeType}: ", nodesToDelete)
            
            # Deleting nodes using maya.cmds
            for node in nodesToDelete:
                # Use maya.cmds to delete the node by its name
                try:
                    cmds.delete(node)
                except:                
                    exc_tuple = sys.exc_info()    
            print(f"All nodes of type {nodeType} have been deleted.")
        else:
            print(f"No nodes of type {nodeType} found in the scene.")

# Delete following nodes before exporting.
delete_nodes_of_types(om.MFn.kFollicle, om.MFn.kIkHandle, om.MFn.kNucleus, om.MFn.kNCloth, om.MFn.kNParticle,om.MFn.kNRigid)

