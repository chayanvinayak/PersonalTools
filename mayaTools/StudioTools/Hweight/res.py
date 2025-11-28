import os

try:
    import maya.cmds as cmds
except ImportError:
    print 'WARNING: maya.cmds module not found - some functionality may be broken.'


# USERNAME ENVIRONMENT VARIABLE (NOT GUARANTEED TO EXIST OR BE CORRECT)
name_user = os.getenv('USERNAME')

# PREFIXES USED BY VARIOUS MODULES
prefix_ctrl = 'ctrl_'
prefix_piv = 'piv_'
prefix_zero = 'zero_'

# REGEX PATTERNS
re_namespace = '(.+:)*'
re_nsstrip = '[^:]+$'
# matches (number|number|number) where | is any non-digit char, and number is any +/- int/floats:
re_xyzTuple = '\(([-+]?\d*(?:\.?\d*)?)[^-\d\.]+([-+]?\d*(?:\.?\d*)?)[^-\d\.]+([-+]?\d*(?:\.?\d*)?)\)'

# BASE DIRECTORY
path_base = 'Z:/'


# ART TOOLS DIRECTORIES
path_artTools = '%sArt_Tools/' % path_base
path_artTools_maya = '%smaya/' % path_artTools
path_artTools_mayaScripts = '%sscripts/' % path_artTools_maya
path_artTools_mayaPython = '%spython/' % path_artTools_maya
path_artTools_mayaPyLib = '%slibraries/' % path_artTools_mayaPython
path_artTools_python = '%smaya/shelves/' % path_artTools
path_artTools_icons = '%smaya/icons/' % path_artTools

# SHELF DIRECTORIES
path_shelves_versioned = '%smaya/shelves/' % path_artTools
try:
    path_shelves_user = cmds.internalVar(userShelfDir=True)
except NameError:
    # catch missing cmds module errors to allow for shell import
    print "WARNING: could not retrieve user's Maya shelf directory."

# GENERAL DATA DIRECTORIES
path_data = '%sdata/' % path_artTools_maya

# USERNAMES AND SUCH
file_data_users = '%susers.dat' % path_data


# IMAGINATION NAMES
name_IN_shelf_avatar = 'IN_Avatar'
name_IN_shelf_render = 'IN_Render'

# IMAGINATION DIRECTORIES
path_IN = '%sThemePark/' % path_base
path_IN_maya = '%smaya/scenes/character/avatar/' % path_IN
path_IN_maya_female = '%sfemale/' % path_IN_maya
path_IN_maya_male = '%smale/' % path_IN_maya

# IMAGINATION SHELF FILES
try:
    # IN avatar shelf
    file_IN_shelves_avatar_user = '%sshelf_%s.mel' % (path_shelves_user, name_IN_shelf_avatar)
    file_IN_shelves_avatar_versioned = '%sshelf_%s.mel' % (path_shelves_versioned, name_IN_shelf_avatar)
    # IN render shelf
    file_IN_shelves_render_user = '%sshelf_%s.mel' % (path_shelves_user, name_IN_shelf_render)
    file_IN_shelves_render_versioned = '%sshelf_%s.mel' % (path_shelves_versioned, name_IN_shelf_render)
except:
    # catch missing variable name errors for use in external environments
    print 'WARNING: unable to set pathways to Maya shelf files.'

# IMAGINATION DATA DIRECTORIES
path_IN_data_femaleBase = '%sfemale/data/' % path_IN_maya
path_IN_data_maleBase = '%smale/data/' % path_IN_maya

# IMAGINATION DATA FILES
file_IN_data_femaleBase_template_ctrls = '%sfemale_base_ctrls.json' % path_IN_data_femaleBase
file_IN_data_femaleBase_template_ikArmsUpgrade_ctrls = '%sfemale_base_ikArmsUpgrade_ctrls.json' % path_IN_data_femaleBase
file_IN_data_maleBase_template_ctrls = '%smale_base_ctrls.json' % path_IN_data_maleBase
file_IN_data_maleBase_template_ikArmsUpgrade_ctrls = '%smale_base_ikArmsUpgrade_ctrls.json' % path_IN_data_maleBase

# IN ANIM DIRECTORIES
path_IN_anim_femaleBase = '%sdata/anim/' % path_IN_maya_female
path_IN_anim_maleBase = '%sdata/anim/' % path_IN_maya_male

# BACKWARDS COMPATIBILITY (REMOVE EVENTUALLY)
dir_artTools_mayaPython = path_artTools_mayaPython
dir_artTools_mayaScripts = path_artTools_mayaScripts

