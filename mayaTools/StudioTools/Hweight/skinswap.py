# SET UP APPROVED MESHES THAT WE WANT TO KEEP
# -------------------------------------------
# change this between 'male' and 'female' to swap gender globally
gender = 'male'

# build up groupings for meshes (etc.) we don't want to delete from the rig
layers = 'defaultLayer',
cameras = 'persp', 'top', 'front', 'side',

female_approved_base = 'mesh_root', 'head_base', 'eyes_base', 'lower_teeth_base', 'upper_teeth_base', 'scalp_base'
female_approved_hair = 'hair_base_grp', 'hair_base', 'hair_base_strand'
female_approved_body = 'body_base_grp', 'torso_base', 'hands_base', 'feet_base', 'legs_base', 'scalp_base'
female_approved_blend = 'blendshapes_grp', 'animation_blendshapes', 'head_base_blink', 'head_base_smile'
female_approved_meshes = female_approved_base + female_approved_hair + female_approved_body + female_approved_blend
female_approved = layers + cameras + female_approved_meshes

male_approved_base = 'mesh_root', 'head_base', 'eyes_base', 'lower_teeth_base', 'upper_teeth_base', 'scalp_base'
male_approved_hair = 'hair_base',
male_approved_body = 'body_base_grp', 'torso_base', 'hands_base', 'feet_base', 'legs_base', 'scalp_base'
male_approved_blend = 'blendshapes', 'lshn_head_lo2'
male_approved_meshes = male_approved_base + male_approved_hair + male_approved_body + male_approved_blend
male_approved = layers + cameras + male_approved_meshes

approved_meshes_byGender = {'male':male_approved_meshes, 'female':female_approved_meshes}
approved_by_gender = {'male':male_approved, 'female':female_approved}

# apply gender
approved_meshes = approved_meshes_byGender[gender]
approved = approved_by_gender[gender]


# DELETE MESHES WE DON'T WANT FROM NEW MODEL
# ------------------------------------------
# delete any existing transforms and displayLayers we don't have listed
for transform in cmds.ls(type='transform') + cmds.ls(type='displayLayer'):
    if not transform in approved:
        if cmds.objExists(transform):
            print 'deleting %s' % transform
            cmds.delete(transform)


# SAVE CLEANED-UP NEW MODEL AND CHECK OUT AND LOAD RIG HERE
# NOTE: SET CTRL_IKARMSETTINGS.POSANIMRIG TO 1 FOR BOTH ARMS HERE TO LOWER ARMS TO RIGGING POSITION
# -------------------------------------------------------------------------------------------------


# STORE SKIN DATA FROM RIG (USING APPROVED LIST ABOVE) IN PREPARATION FOR DELETING ALL MESHES
# -------------------------------------------------------------------------------------------
import skin
reload(skin)
skins = {}
for mesh in approved_meshes:
    if cmds.objExists(mesh):
        if skin.findRelatedSkinCluster(mesh):
            skins[mesh] = skin.Skin(mesh)
    else:
        print "mesh %s doesn't exist - skipping" % mesh


# CLEAN UP THE RIG SCENE
# ----------------------
# DELETE ALL MESHES FROM RIG
cmds.delete('grp_mesh|mesh_root')


# DELETE UNUSED TEXTURES, MATERIALS, ETC.
# ---------------------------------------
import scene
scene.deleteUnusedNodes()


# IMPORT CLEANED UP NEW MESH
# --------------------------
meshPaths = {}
meshPaths['male'] = "Z:/ThemePark/maya/scenes/character/avatar/male/model/male_base_prunedForImport.mb"
meshPaths['female'] = "Z:/ThemePark/maya/scenes/character/avatar/female/model/female_base_prunedForImport.mb"
meshPath = meshPaths[gender]

cmds.file(meshPath, i=True, type='mayaBinary', gr=True, options='v=0', pr=True, loadReferenceDepth='all')


# SKIN NEW PIECES BACK ONTO OLD INFS LISTS
# ----------------------------------------
for s in skins:
    if cmds.objExists(skins[s].mesh):
        try:
            skins[s].skinTargetMeshToSkinInfluences(skins[s].mesh)
            n = skin.Skin(skins[s].mesh)

            #skins[s].applySkinWeights()
            skins[s].applySkinWeightsByPositionToTargetSkinInfluence(n, 2)

        except:
            cmds.warning("%s failed to skin on properly - skipped" % s)
    else:
        print "%s doesn't exist in skins list - skipping" % s

# NOTE: set ctrl_ikArmSettings.posAnimRig to 0 for both arms here to raise arms to animation position


# CONSTRAIN ON HEAD STUFF (FOR NOW)
# ---------------------------------
# select head meshes which need to be constrained to the head (if any still exist) and constrain them
for item in cmds.ls(selection=True):
    cmds.parentConstraint('def_head', item, maintainOffset=True)


# REORDER LAYERS
# --------------
layers = reversed(['lay_%s' % layer for layer in 'ctrl', 'mesh', 'joints', 'notouch'])#, 'blendshapes'])
for layer in layers:
    attributes = dict([(attribute, cmds.getAttr('%s.%s' % (layer, attribute))) for attribute in 'visibility', 'displayType', 'color'])
    members = cmds.editDisplayLayerMembers(layer, query=True)
    cmds.delete(layer)
    cmds.createDisplayLayer(name=layer, empty=True)
    cmds.editDisplayLayerMembers(layer, members)
    [cmds.setAttr('%s.%s' % (layer, attribute), attributes[attribute]) for attribute in attributes]

