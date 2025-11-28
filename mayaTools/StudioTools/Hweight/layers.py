import re

try:
    import maya.cmds as cmds
except ImportError:
    print 'WARNING: maya.cmds module not found - some functionality may be broken.'


# layer color constants
colors = '''
NONE
BLACK
DKGRAY
LTGRAY
BLOOD
NAVY
BLUE
DKGREEN
DKPLUM
MAGENTA
BROWN
DKBROWN
RUST
RED
GREEN
DRABBLUE
WHITE
YELLOW
BABYBLUE
NEONSEAGREEN
PINK
TAN
PALEYELLOW
DRABGREEN
LTBROWN
LTDRABGREEN
LEAFGREEN
BLUEGREEN
LTPALEBLUE
COUNTRYBLUE
LTPLUM
WINE
'''
COLORS = dict([(col, num) for num, col in enumerate(re.findall('\w+', colors))])

# layer visibility constants
INVIS = 0
VIS = 1

# layer type constants
NORMAL = 0
TEMPLATE = 1
REFERENCE = 2

def deleteExistingLayers ():
    # delete existing layers
    for lay in cmds.ls(type='displayLayer'):
        if lay != 'defaultLayer':
            cmds.delete(lay)

def createDefaultDIMGCharLayers ():
    '''
    Create the layers used standardly by DIMG character rigs.
    Will attempt to parent up groups named as per standards.
    layers/groups: layout, notouch, joint, mesh, ctrl.
    layer names prefixed with lay_, group names with grp_
    '''
    for name, col, vis, typ in zip(
        'layout notouch joint mesh ctrl'.split(),
        'GREEN DKGRAY BLACK NONE BLUE'.split(),
        (INVIS, INVIS, INVIS, VIS, VIS),
        (REFERENCE, REFERENCE, REFERENCE, REFERENCE, NORMAL),
        ):
        lay = cmds.createDisplayLayer(name='lay_%s' % name, number=1, empty=True)
        cmds.setAttr('%s.visibility' % lay, vis)
        cmds.setAttr('%s.displayType' % lay, typ)
        cmds.setAttr('%s.color' % lay, COLORS[col])
        grpName = 'grp_%s' % name
        if cmds.objExists(grpName):
            cmds.editDisplayLayerMembers(lay, grpName)

