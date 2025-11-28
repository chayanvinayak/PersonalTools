import maya.cmds as cmds
import maya.mel as mel
import os

SHADER_FILE = 'Z:/Art_Tools/maya/shaders/cp_toon_ramp.cgfx'
RAMP_FILE = 'Z:/pim/Maya/avatars/penguin/texture/default/defaultExport_toonRamp.png'

def loadPlugin():
    cmds.loadPlugin('cgfxShader', quiet = True)
    return cmds.pluginInfo('cgfxShader', query=True, loaded=True)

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

def makeShaderNetwork(name, rmpFile = '', colNode = ''):
    loadPlugin()
    sgNode = createShadingNode(name + '_SG', 'shadingGroup')
    matNode = createShadingNode(name + '_MAT', 'cgfxShader')
    cmds.cgfxShader(matNode, edit=True, fx=SHADER_FILE)
    connectAttr((matNode + '.outColor'), (sgNode + '.surfaceShader'))

    rmpNode = createShadingNode(name + '_rmp_FILE', 'file')
    connectAttr((rmpNode + '.outColor'), (matNode + '.rampMapSampler'))
    cmds.setAttr(rmpNode + '.fileTextureName', rmpFile, type = 'string')

    if colNode:
        if not cmds.objExists(colNode):
            colNode = createShadingNode(name + '_col_FILE', 'file')
        connectAttr((colNode + '.outColor'), (matNode + '.diffuseMapSampler'))

    lights = cmds.ls(type='light')
    if len(lights) == 1:
        import maya.mel as mel
        mel.eval("cgfxShader_connectVector " + matNode + ".light1Dir " + lights[0] + ";")
    return [sgNode, matNode]

def getFilePathFromInput(input):
    #print input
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
    newMaterials = []
    for s in selected:
        if cmds.objectType(s) in materialList:
            conn = cmds.connectionInfo(s + '.color', sfd=True)
            if conn:
                conn = conn.split('.')[0]
            color = getFilePathFromInput(s + '.color')
            name = s
            if color:
                name = os.path.split(color)[1].split('.')[0]
            newMaterials.append(makeShaderNetwork(name, rmpFile = RAMP_FILE, colNode = conn)[1])
        else:
            print(s + ' is not of appropriate shader: blinn, lambert, phong')
    return newMaterials