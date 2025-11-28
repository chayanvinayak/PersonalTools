import glob
import os, sys
import maya.cmds as cmds
import maya.mel as mel
import maya.OpenMaya as om
import maya.OpenMayaAnim as oma

def get_connected_mesh_for_blendshape_index(blendshape_node, index):
    """
    Returns the name of the mesh connected to the given index plug of a blendShape node.

    Parameters:
        blendshape_node (str): The name of the blendShape node.
        index (int): The weight index of the blendShape target.

    Returns:
        str or None: The name of the connected mesh, or None if not connected.
    """
    if not cmds.objExists(blendshape_node):
        cmds.error(f"BlendShape node '{blendshape_node}' does not exist.")
        return None

    try:
        # Construct the internal attribute path for inputGeomTarget
        input_attr = f"{blendshape_node}.inputTarget[0].inputTargetGroup[{index}].inputTargetItem[6000].inputGeomTarget"

        # Find upstream connection (target mesh)
        connections = cmds.listConnections(input_attr, source=True, destination=False)

        if connections:
            return connections[0]
        else:
            return None

    except Exception as e:
        cmds.warning(f"Error getting connected mesh: {e}")
        return None
    
def get_blendshape_target_indices_of_poses(blendshape_node_name, pose_names):
	"""
	Given a blendShape node and a list of pose names (strings),
	returns a list of weight indices that correspond to the pose names,
	matched by substring in plug names (e.g. 'blendShape1.browDown_L').
	"""
	try:
		# Setup
		sel = om.MSelectionList()
		sel.add(blendshape_node_name)
		obj = om.MObject()
		sel.getDependNode(0, obj)

		if not obj.hasFn(om.MFn.kBlendShape):
			raise TypeError(f"{blendshape_node_name} is not a blendShape node.")

		# Get the blendShape deformer
		blend_fn = oma.MFnBlendShapeDeformer(obj)
		dep_fn = om.MFnDependencyNode(obj)

		weight_plug = dep_fn.findPlug("weight", True)

		# Build a dictionary mapping plug name -> index
		plug_name_to_index = {}
		for i in range(weight_plug.numElements()):
			plug = weight_plug.elementByPhysicalIndex(i)
			alias = plug.name().split('.')[-1]
			plug_name_to_index[alias] = i

		# Match pose names and collect corresponding indices
		ordered_indices = []
		ordered_poseName = []
		ordered_blendShapeMeshes = []
		for pose in pose_names:
			found = False
			for plug_name, index in plug_name_to_index.items():
				if "Dwn" in plug_name:
					plug_name = plug_name.replace("Dwn", "Down")
				if pose in plug_name:
					
					# Get connected mesh (inputTarget[0].inputTargetGroup[index].inputTargetItem[6000].inputGeomTarget)
					input_attr = f"{blendshape_node_name}.inputTarget[0].inputTargetGroup[{index}].inputTargetItem[6000].inputGeomTarget"
					connections = cmds.listConnections(input_attr, source=True, destination=False)
					
					if connections:
						connected_mesh = connections[0]
					else:
						connected_mesh = None

					ordered_blendShapeMeshes.append(connected_mesh)					
					ordered_indices.append(index)
					ordered_poseName.append(plug_name)

					found = True
					break
				 
			if not found:
				ordered_indices.append(-1)  # -1 to indicate not found
				ordered_poseName.append(pose)
				ordered_blendShapeMeshes.append(None)
		return ordered_indices, ordered_poseName, ordered_blendShapeMeshes

	except Exception as e:
		om.MGlobal.displayError(f"Error: {str(e)}")
		return []
		
def get_blendshape_all_target_indices(blendshape_node_name):
	"""
	Given a blendShape node,
	returns a list of weight indices that correspond to the pose names,
	matched by substring in plug names (e.g. 'blendShape1.browDown_L').
	"""
	try:
		# Setup
		sel = om.MSelectionList()
		sel.add(blendshape_node_name)
		obj = om.MObject()
		sel.getDependNode(0, obj)

		if not obj.hasFn(om.MFn.kBlendShape):
			raise TypeError(f"{blendshape_node_name} is not a blendShape node.")

		# Get the blendShape deformer
		blend_fn = oma.MFnBlendShapeDeformer(obj)
		dep_fn = om.MFnDependencyNode(obj)

		weight_plug = dep_fn.findPlug("weight", True)

		# Build a dictionary mapping plug name -> index
		plug_name_to_index = {}
		blendshapeNames = []
		for i in range(weight_plug.numElements()):
			plug = weight_plug.elementByPhysicalIndex(i)
			alias = plug.name().split('.')[-1]
			plug_name_to_index[alias] = i
			blendshapeNames.append(plug.name())
			print(alias + " : " + plug.name())
		return blendshapeNames
	except:
		print("error")
		return None
	
def get_facial_blendshape(mesh_name, blendshapeName = "facial"):
	"""
	Returns the first blendShape node connected to the given mesh
	that contains 'facial' in its name. Returns None if not found.
	"""
	if not cmds.objExists(mesh_name):
		cmds.error(f"Mesh '{mesh_name}' does not exist.")
		return None

	# Get history (upstream nodes affecting the mesh)
	history_nodes = cmds.listHistory(mesh_name, pruneDagObjects=True) or []

	# Filter for blendShape nodes
	blendshape_nodes = cmds.ls(history_nodes, type="blendShape") or []

	# Search for a blendShape node containing 'facial'
	for node in blendshape_nodes:
		if blendshapeName in node.lower():
			return node  # return first match

	return None  # not found

def findInputPlugNumberOfABlendShape(shapeName, blendshapeNodeName):
	plugs = cmds.listConnections(shapeName, d=True, p =True)
	plugNumber = -1
	for i in range(len(plugs)):
		print(plugs)
		if blendshapeNodeName in plugs[i]:
			print(plugs[i])
			# blendshapeNodeName might be different here if there are more than one arBlendShadeNodes
			blendshapeNodeName = plugs[i].split(".")[0]
			plugNumber = plugs[i].split("inputTargetGroup")[1].split("[")[1].split("]")[0]
			plugNumber = int(plugNumber)
			break
	return plugNumber, blendshapeNodeName