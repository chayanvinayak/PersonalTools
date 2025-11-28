try:
    import maya.cmds as cmds
    import qtdesign as qtd
    reload(qtd)
except (ImportError):
    print '# Maya module(s) not found - This module will not function properly.'
import os

def loadPlugin():
    cmds.loadPlugin('cgfxShader', quiet = True)
    return cmds.pluginInfo('cgfxShader', query=True, loaded=True)

def connectAttr(outC, inC):
    if not cmds.isConnected(outC, inC):
        cmds.connectAttr(outC, inC, force = True)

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
        
def makeShader(name, rmpFile, colFile):
    loadPlugin()
    sgNode = createShadingNode(name + '_SG', 'shadingGroup')
    matNode = createShadingNode(name + '_MAT', 'cgfxShader')
    rmpNode = createShadingNode(name + '_rmp_FILE', 'file')
    colNode = createShadingNode(name + '_col_FILE', 'file')
    p2dNode = createShadingNode(name + '_PLACE2D', 'place2dTexture')
        
    cmds.cgfxShader(matNode, edit=True, fx='Z:/Art_Tools/maya/shaders/cp_toon_ramp.cgfx')

    cmds.setAttr(rmpNode + '.fileTextureName', rmpFile, type = 'string')
    cmds.setAttr(colNode + '.fileTextureName', colFile, type = 'string')
    
    connectAttr((matNode + '.outColor'), (sgNode + '.surfaceShader'))
    connectAttr((colNode + '.outColor'), (matNode + '.diffuseMapSampler'))
    connectAttr((rmpNode + '.outColor'), (matNode + '.rampMapSampler'))

    for c in ['coverage', 'translateFrame', 'rotateFrame', 'mirrorU', 'mirrorV', 'stagger', 'wrapU', 'wrapV', 'repeatUV', 
            'rotateUV', 'noiseUV', 'vertexUvOne', 'vertexUvTwo', 'vertexUvThree', 'vertexCameraOne', 'uvFilterSize']:
        connectAttr((p2dNode + '.' + c), (colNode + '.' + c))
        
    cmds.setAttr((p2dNode + '.mirrorU'), True)
    cmds.setAttr((p2dNode + '.mirrorV'), True)
    cmds.setAttr((p2dNode + '.wrapU'), False)
    cmds.setAttr((p2dNode + '.wrapV'), False)

    connectAttr((p2dNode + '.outUV'), (colNode + '.uv'))

    # cmds.setAttr(matNode + '.useDiffuseMap', not (colFile == ""))

    cmds.optionVar(sv = ('in_toonRamp_shader', name))
    cmds.optionVar(sv = ('in_toonRamp_rampFile', rmpFile))
    cmds.optionVar(sv = ('in_toonRamp_colorFile', colFile))
    lights = cmds.ls(type='light')
    if len(lights) == 1:
        import maya.mel as mel
        mel.eval("cgfxShader_connectVector " + matNode + ".light1Dir " + lights[0] + ";")
    return [sgNode, matNode, colNode]
    
# UI

def browseForFile(textField = None):
    if textField:
        #multipleFilters = "Images JPG PNG TGA (*.jpg *.png *.tga *.psd);;All Files (*.*)"
        path = os.path.dirname(cmds.textField(textField, query=True, text=True))
        file = cmds.fileDialog2(ds=2,fm=1,dialogStyle=2)
        if file:
            cmds.textField(textField, edit=True, text=file[0])
            return file[0]
    
def browseForRamp():
    browseForFile('trsUI_rampFile')
    
def browseForColor():
    browseForFile('trsUI_colorFile')
    
def updateShader(empty):
    name = cmds.textField('trsUI_shaderName', query=True, text=True)
    rmpFile = cmds.textField('trsUI_rampFile', query=True, text=True)
    colFile = cmds.textField('trsUI_colorFile', query=True, text=True)
    makeShader(name, rmpFile, colFile)
        
def trsUI():
    rmpFile = 'Z:/pim/Maya/avatars/puffle/texture/defaultExport_toonRamp.png'
    colFile = ''
    shaderName = 'toonRamp'
    if cmds.optionVar(exists='in_toonRamp_shader'):
        shaderName = cmds.optionVar(query = 'in_toonRamp_shader')
    if cmds.optionVar(exists='in_toonRamp_rampFile'):
        rmpFile = cmds.optionVar(query = 'in_toonRamp_rampFile')
    if cmds.optionVar(exists='in_toonRamp_colorFile'):
        colFile = cmds.optionVar(query = 'in_toonRamp_colorFile')
    
    if(cmds.window('trsUI_window', query=True, exists=True)):
        cmds.deleteUI('trsUI_window', window=True)
    win = cmds.window('trsUI_window', title='Create Toon Shader')
    qtd.columnLayout()
    qtd.text(label='Toon Ramp Texture File')
    qtd.rowLayout(nc=2)
    cmds.textField('trsUI_rampFile', text = rmpFile, width=300)
    qtd.button(label='Browse', command=browseForRamp)
    cmds.setParent(u=True)
    qtd.text(label='Color Texture File')
    qtd.rowLayout(nc=2)
    cmds.textField('trsUI_colorFile', text = colFile, width=300)
    qtd.button(label='Browse', command=browseForColor)
    cmds.setParent(u=True)
    qtd.text(label='Shader Name')
    qtd.rowLayout(nc=2)
    cmds.textField('trsUI_shaderName', text=shaderName, width=245)
    cmds.button(label='Create/Update', command=updateShader, width=100)
    cmds.showWindow(win)
