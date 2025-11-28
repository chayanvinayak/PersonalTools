import maya.cmds as cmds
import os

SHADER_FILE = 'Z:/Art_Tools/maya/shaders/in_toon_ramp.fx'
RAMP_FILE = 'Z:/pim/Maya/avatars/penguin/texture/default/defaultExport_toonRamp.png'

def loadPlugin():
    cmds.loadPlugin('hlslShader', quiet = True)
    return cmds.pluginInfo('hlslShader', query=True, loaded=True)

def createShadingNode(nodeName, nodeType = 'lambert'):
    if not cmds.objExists(nodeName):
        if nodeType in cmds.listNodeTypes('shader'):
            nodeName = cmds.shadingNode(nodeType, asShader = True, name = nodeName)
        if nodeType in cmds.listNodeTypes('texture'):
            nodeName = cmds.shadingNode(nodeType, asTexture = True, name = nodeName)
        if nodeType in cmds.listNodeTypes('utility'):
            nodeName = cmds.shadingNode(nodeType, asUtility = True, name = nodeName)
        if nodeType == 'shadingGroup':
            nodeName = cmds.sets(renderable = True, noSurfaceShader = True, empty = True, name = nodeName)
    return nodeName
        
def connectAttr(outC, inC):
    if not cmds.isConnected(outC, inC):
        cmds.connectAttr(outC, inC, force = True)

def makeShader(name, rmpFile = '', colFile = '', nmlFile = '', spcFile = ''):
    print rmpFile
    print colFile
    print nmlFile
    print spcFile

    loadPlugin()
    sgNode = createShadingNode(name + '_SG', 'shadingGroup')
    matNode = createShadingNode(name + '_MAT', 'hlslShader')
    cmds.setAttr(matNode + '.shader', SHADER_FILE, type = 'string')
    connectAttr((matNode + '.outColor'), (sgNode + '.surfaceShader'))

    rmpNode = createShadingNode(name + '_rmp_FILE', 'file')
    cmds.setAttr(rmpNode + '.fileTextureName', rmpFile, type = 'string')
    connectAttr((rmpNode + '.outColor'), (matNode + '.lightRamp'))

    p2dNode = createShadingNode(name + '_PLACE2D', 'place2dTexture')
    if colFile:
        colNode = createShadingNode(name + '_col_FILE', 'file')
        cmds.setAttr(colNode + '.fileTextureName', colFile, type = 'string')
        connectAttr((colNode + '.outColor'), (matNode + '.diffuseMap'))
        connectAttr((p2dNode + '.outUV'), (colNode + '.uv'))

    if nmlFile:
        nmlNode = createShadingNode(name + '_nml_FILE', 'file')
        cmds.setAttr(nmlNode + '.fileTextureName', nmlFile, type = 'string')
        connectAttr((nmlNode + '.outColor'), (matNode + '.normalMap'))
        connectAttr((p2dNode + '.outUV'), (nmlNode + '.uv'))
    
    if spcFile:
        spcNode = createShadingNode(name + '_spc_FILE', 'file')
        cmds.setAttr(spcNode + '.fileTextureName', spcFile, type = 'string')
        connectAttr((spcNode + '.outColor'), (matNode + '.specularMap'))
        connectAttr((p2dNode + '.outUV'), (spcNode + '.uv'))
    
    for c in ['coverage', 'translateFrame', 'rotateFrame', 'mirrorU', 'mirrorV', 'stagger', 'wrapU', 'wrapV', 'repeatUV', 
            'rotateUV', 'noiseUV', 'vertexUvOne', 'vertexUvTwo', 'vertexUvThree', 'vertexCameraOne', 'uvFilterSize']:
        if colFile:
            connectAttr((p2dNode + '.' + c), (colNode + '.' + c))
        if nmlFile:
            connectAttr((p2dNode + '.' + c), (nmlNode + '.' + c))
        if spcFile:
            connectAttr((p2dNode + '.' + c), (spcNode + '.' + c))
        
    cmds.setAttr((p2dNode + '.mirrorU'), True)
    cmds.setAttr((p2dNode + '.mirrorV'), True)
    cmds.setAttr((p2dNode + '.wrapU'), False)
    cmds.setAttr((p2dNode + '.wrapV'), False)


    cmds.setAttr(matNode + '.useDiffuseMap', not (colFile==''))
    cmds.setAttr(matNode + '.useNormalMap', not (nmlFile==''))
    cmds.setAttr(matNode + '.useSpecularMap', not (spcFile==''))

def getFilePathFromInput(input):
    print input
    conn = cmds.connectionInfo(input, sfd=True)
    print 'con:' + conn
    if conn:
        conn = conn.split('.')[0]
        print 'con:' + conn
        return cmds.getAttr(conn + '.fileTextureName')
    return None

def convertMaterial():
    selected = cmds.ls(sl=True)
    materialList = ['blinn', 'lambert', 'phong']
    for s in selected:
        if cmds.objectType(s) in materialList:
            color = getFilePathFromInput(s + '.color')
            print 'col:' + color
            # spec = getFilePathFromInput(s + '.specularColor')
            # bumpNode = cmds.connectionInfo((s + '.bump'), 
            name = s
            if color:
                name = os.path.split(color)[1].split('.')[0]
            makeShader(name, rmpFile = RAMP_FILE, colFile = color)