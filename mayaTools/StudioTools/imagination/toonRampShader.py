try:
    import maya.OpenMaya as om
    import maya.cmds as cmds
    import qtdesign as qtd
    reload(qtd)
except (ImportError):
    print 'Maya module(s) not found - This module will not function properly.'
import os

def loadPlugin():
    cmds.loadPlugin('hlslShader', quiet = True)
    return cmds.pluginInfo('hlslShader', query=True, loaded=True)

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
        
def makeShader(boolean):
    loadPlugin()
    name = cmds.textField('trsUI_shaderName', query=True, text=True)
    sgNode = createShadingNode(name + '_SG', 'shadingGroup')
    matNode = createShadingNode(name + '_MAT', 'hlslShader')
    rmpNode = createShadingNode(name + '_rmp_FILE', 'file')
    colNode = createShadingNode(name + '_col_FILE', 'file')
    nmlNode = createShadingNode(name + '_nml_FILE', 'file')
    spcNode = createShadingNode(name + '_spc_FILE', 'file')
    p2dNode = createShadingNode(name + '_PLACE2D', 'place2dTexture')
        
    cmds.setAttr(matNode + '.shader', 'Z:/Art_Tools/maya/shaders/in_toon_ramp.fx', type = 'string')
    rmpFile = cmds.textField('trsUI_rampFile', query=True, text=True)
    colFile = cmds.textField('trsUI_colorFile', query=True, text=True)
    nmlFile = cmds.textField('trsUI_normFile', query=True, text=True)
    spcFile = cmds.textField('trsUI_specFile', query=True, text=True)

    cmds.setAttr(rmpNode + '.fileTextureName', rmpFile, type = 'string')
    cmds.setAttr(colNode + '.fileTextureName', colFile, type = 'string')
    cmds.setAttr(nmlNode + '.fileTextureName', nmlFile, type = 'string')
    cmds.setAttr(spcNode + '.fileTextureName', spcFile, type = 'string')
    
    connectAttr((matNode + '.outColor'), (sgNode + '.surfaceShader'))
    connectAttr((colNode + '.outColor'), (matNode + '.diffuseMap'))
    connectAttr((nmlNode + '.outColor'), (matNode + '.normalMap'))
    connectAttr((spcNode + '.outColor'), (matNode + '.specularMap'))
    connectAttr((rmpNode + '.outColor'), (matNode + '.lightRamp'))

    for c in ['coverage', 'translateFrame', 'rotateFrame', 'mirrorU', 'mirrorV', 'stagger', 'wrapU', 'wrapV', 'repeatUV', 
            'rotateUV', 'noiseUV', 'vertexUvOne', 'vertexUvTwo', 'vertexUvThree', 'vertexCameraOne', 'uvFilterSize']:
        connectAttr((p2dNode + '.' + c), (colNode + '.' + c))
        connectAttr((p2dNode + '.' + c), (nmlNode + '.' + c))
        connectAttr((p2dNode + '.' + c), (spcNode + '.' + c))
        
    cmds.setAttr((p2dNode + '.mirrorU'), True)
    cmds.setAttr((p2dNode + '.mirrorV'), True)
    cmds.setAttr((p2dNode + '.wrapU'), False)
    cmds.setAttr((p2dNode + '.wrapV'), False)

    connectAttr((p2dNode + '.outUV'), (colNode + '.uv'))
    connectAttr((p2dNode + '.outUV'), (nmlNode + '.uv'))
    connectAttr((p2dNode + '.outUV'), (spcNode + '.uv'))

    cmds.setAttr(matNode + '.useDiffuseMap', not (colFile == ""))
    cmds.setAttr(matNode + '.useNormalMap', not (nmlFile == ""))
    cmds.setAttr(matNode + '.useSpecularMap', not (spcFile == ""))

    cmds.optionVar(sv = ('in_toonRamp_shader', name))
    cmds.optionVar(sv = ('in_toonRamp_rampFile', rmpFile))
    cmds.optionVar(sv = ('in_toonRamp_colorFile', colFile))
    cmds.optionVar(sv = ('in_toonRamp_normFile', nmlFile))
    cmds.optionVar(sv = ('in_toonRamp_specFile', spcFile))
    return [sgNode, matNode, colNode, nmlNode, spcNode, p2dNode]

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
    fileName = browseForFile('trsUI_colorFile')
    if fileName:
        if fileName.split('.')[0].split('_')[-1].lower() == 'col':
            normalFile = fileName.split('.')[0][:-3] + 'nml.' + fileName.split('.')[1]
            if os.path.exists(normalFile):
                if cmds.confirmDialog(title='Confirm Multiple Files', message='Found corresponding normal map. Use it?\n\n' + os.path.split(normalFile)[1], button=['Yes','No'], defaultButton='Yes', cancelButton='No', dismissString='No' ) == 'Yes':
                    cmds.textField('trsUI_normFile', edit=True, text=normalFile)
            specFile = fileName.split('.')[0][:-3] + 'spc.' + fileName.split('.')[1]
            if os.path.exists(specFile):
                if cmds.confirmDialog(title='Confirm Multiple Files', message='Found corresponding specular map. Use it?\n\n' + os.path.split(specFile)[1], button=['Yes','No'], defaultButton='Yes', cancelButton='No', dismissString='No' ) == 'Yes':
                    cmds.textField('trsUI_specFile', edit=True, text=specFile)
    
def browseForNorm():
    browseForFile('trsUI_normFile')
    
def browseForSpec():
    browseForFile('trsUI_specFile')
    
def trsUI():
    rmpFile = 'Z:/Themepark/maya/texture/character/avatar/unisex/toonRamp.png'
    colFile = ''
    nmlFile = ''
    spcFile = ''
    shaderName = 'toonRamp'
    if cmds.optionVar(exists='in_toonRamp_shader'):
        shaderName = cmds.optionVar(query = 'in_toonRamp_shader')
    if cmds.optionVar(exists='in_toonRamp_rampFile'):
        rmpFile = cmds.optionVar(query = 'in_toonRamp_rampFile')
    if cmds.optionVar(exists='in_toonRamp_colorFile'):
        colFile = cmds.optionVar(query = 'in_toonRamp_colorFile')
    if cmds.optionVar(exists='in_toonRamp_normFile'):
        nmlFile = cmds.optionVar(query = 'in_toonRamp_normFile')
    if cmds.optionVar(exists='in_toonRamp_specFile'):
        spcFile = cmds.optionVar(query = 'in_toonRamp_specFile')
    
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
    qtd.text(label='Normal Texture File')
    qtd.rowLayout(nc=2)
    cmds.textField('trsUI_normFile', text = nmlFile, width=300)
    qtd.button(label='Browse', command=browseForNorm)
    cmds.setParent(u=True)
    qtd.text(label='Spec Texture File')
    qtd.rowLayout(nc=2)
    cmds.textField('trsUI_specFile', text = spcFile,width=300)
    qtd.button(label='Browse', command=browseForSpec)
    cmds.setParent(u=True)
    # qtd.text(label='Lights')
    # cmds.textScrollList('trsUI_lightList', height=100, width=348, ams=True)
    # for light in cmds.ls(lights=True):
        # lightTransform = cmds.listRelatives(light, parent=True)
        # cmds.textScrollList('trsUI_lightList', edit = True, append = lightTransform[0])
    qtd.text(label='Shader Name')
    qtd.rowLayout(nc=2)
    cmds.textField('trsUI_shaderName', text=shaderName, width=245)
    cmds.button(label='Create/Update', command=makeShader, width=100)
    cmds.showWindow(win)
