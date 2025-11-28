import maya.cmds as cmds
import maya.mel as mel
import os
import shutil

CONST_ICON_FOLDER = 'Z:/pim/Maya/avatars/penguin/icon'

def createMetaplaceCamera(empty=False):
    cmds.currentUnit(linear='foot')
    cam = ['MetaplaceCamera', 'MetaplaceCameraShape']
    if(not cmds.objExists(cam[0])):
        cam = cmds.camera(name='MetaplaceCamera')
        cam[0] = cmds.rename(cam[0], 'MetaplaceCamera')
        cam[1] = cmds.listRelatives(cam[0], s=True)[0]
        cmds.xform(cam[0], ws=True, t=(0,5,6), ro=(-30,0,0))
        cmds.setAttr(cam[1] + '.orthographic', 1)
        cmds.setAttr(cam[1] + '.orthographicWidth', 6.5)
    cmds.setAttr(cam[0] + '.rotateX', lock=True)
    cmds.setAttr(cam[0] + '.rotateY', lock=True)
    cmds.setAttr(cam[0] + '.rotateZ', lock=True)
    cmds.setAttr(cam[0] + '.translateX', lock=True)
    cmds.camera(cam[1], e=True, displayFilmGate=False, displayResolution=True, overscan=2);
    allPanels = cmds.getPanel(vis=True)
    for p in allPanels:
        panelType = cmds.getPanel(to=p)
        if panelType == 'modelPanel':
            cmds.modelEditor(p, e=True, allObjects=False)
            cmds.modelEditor(p, e=True, polymeshes=True)
            mel.eval('lookThroughModelPanelClipped %s %s 0.001 1000' % (cam[0], p))
            break
    return cam

def setViewportRenderSettings(empty=False):
    # Set Viewport to Hardware 2.0
    allPanels = cmds.getPanel(allPanels=True)
    for p in allPanels:
        panelType = cmds.getPanel(to=p)
        if panelType == 'modelPanel':
            mel.eval('setRendererInModelPanel "ogsRenderer" ' + p)

def setHardwareRenderSettings():
    # Set Renderer to Hardware 2.0
    renderers = cmds.renderer(q=True,namesOfAvailableRenderers=True)
    for i in range(len(renderers)):
        if renderers[i] == 'mayaHardware2':
            break;
    if i < len(renderers):
        mel.eval('setCurrentRenderer("' + renderers[i] + '")')
    else:
        mel.eval('error("Hardware Renderer 2.0 not available.")')
    cmds.setAttr('hardwareRenderingGlobals.multiSampleEnable', 1)
    cmds.setAttr('hardwareRenderingGlobals.multiSampleCount', 16)
    
def createRender(imagePath, cam = None, size = (130, 130), hideObjects = True):
    if not cam:
        cam = createMetaplaceCamera()
    setHardwareRenderSettings()
    if hideObjects:
        for p in allPanels:
            panelType = cmds.getPanel(to=p)
            if panelType == 'modelPanel':
                cmds.modelEditor(p, e=True, allObjects=False)
                cmds.modelEditor(p, e=True, polymeshes=True)
        for hcam in cmds.ls(type='camera'):
            p = cmds.listRelatives(hcam, p=True)[0]
            try:
                cmds.setAttr(p + '.visibility', 0)
            except:
                print(p + ' could not be hidden. Please hide manually.')
    cmds.setAttr('defaultRenderGlobals.imageFormat', 32)
    tSize = (cmds.getAttr('defaultResolution.width'), cmds.getAttr('defaultResolution.height'))
    cmds.setAttr('defaultResolution.width', size[0])
    cmds.setAttr('defaultResolution.height', size[1])
    result = cmds.ogsRender(camera=cam[1])
    cmds.setAttr('defaultResolution.width', tSize[0])
    cmds.setAttr('defaultResolution.height', tSize[1])
    print result, imagePath
    shutil.move(result, imagePath)

def getIconFolderFromFile():
    scene = cmds.file(q=True, sn=True)
    if scene:
        folder, fileName = os.path.split(scene)
        return folder
    return ''
    
def getIconNameFromFile():
    scene = cmds.file(q=True, sn=True)
    if scene:
        folder, fileName = os.path.split(scene)
        fileName = fileName.split('.')[0] + '.png'
        fileName = fileName.replace('Penguin_', 'Icon_')
        return fileName
    return ''
    
def updateImageName(empty=False):
    cmds.textField('irUI_imageFile', edit=True, text=getIconNameFromFile())

def hideRig(empty=False):
    pass
    
def convertShaders(empty=False):
    shaders = cmds.ls(sl=True)
    print shaders
    if len(shaders):
        import cpAlpineRamp
        for shader in shaders:
            cmds.select(shader, replace=True)
            newMaterial = cpAlpineRamp.convertMaterial()[0]
            cmds.select(shader, replace=True)
            cmds.hyperShade(o=shader)
            cmds.hyperShade(a=newMaterial)
    
def makeShaderGeometryVisible(empty=False):
    pass
    
def doRender(empty=False):
    fileName = cmds.textField('irUI_imageFile', q=True, text=True)
    folder = cmds.textField('irUI_imageFolder', q=True, text=True)
    errorMsg = ''
    if not fileName:
        errorMsg +='No image file name provided.\n'
    if not folder:
        errorMsg +='No folder provided.\n'
    else:
        if not os.path.exists(folder):
            os.mkdir(folder)
        if not os.path.exists(folder):
            errorMsg += 'Folder does not exist and cannot be created.\n'
    if errorMsg:
        cmds.confirmDialog(title='Cannot Render', message=errorMsg, button='Ok')
    else:
        fileName = folder + '/' + fileName
        sizeSel = cmds.radioButtonGrp('irUI_renderSize',q=True,sl=True)
        typeSel = cmds.radioButtonGrp('irUI_renderType',q=True,sl=True)
        size = (130, 130)
        if typeSel == 2:
            if sizeSel == 2:
                size = (70, 70)
            elif sizeSel == 3:
                size = (cmds.getAttr('defaultResolution.width'), cmds.getAttr('defaultResolution.height'))
        else:
            size = (400, 400)
            if sizeSel == 2:
                size = (196, 196)
                
        createRender(fileName.replace('//', '/'), size = size)
        
def changeRenderType(empty=False):
    iconType = cmds.radioButtonGrp('irUI_renderType', q=True, sl=True)
    if iconType == 1:
        cmds.radioButtonGrp('irUI_renderSize', e=True, la3=('130x130', '70x70', 'Render Settings'))
    else:
        cmds.radioButtonGrp('irUI_renderSize', e=True, la3=('Player Card', 'Turn-around', 'Render Settings'))


def irUI():
    if(cmds.window('irUI_window', query=True, exists=True)):
        cmds.deleteUI('irUI_window', window=True)
    win = cmds.window('irUI_window', toolbox=True, title='Render Icon')
    cmds.columnLayout()
    cmds.button(label='Create Camera', command=createMetaplaceCamera, width=200)
    cmds.button(label='Set Viewport 2.0', command=setViewportRenderSettings, width=200)
    cmds.separator()
    cmds.button(label='Convert Selected Shaders', command=convertShaders, width=200)
    cmds.separator()
    cmds.text(label='Render Folder', width=100, align='left')
    cmds.textField('irUI_imageFolder', text = CONST_ICON_FOLDER, width=200)
    cmds.text(label='Render Image File', width=100, align='left')
    cmds.textField('irUI_imageFile', text = getIconNameFromFile(), width=200)
    cmds.button(label='Get Image Name From File', command=updateImageName, width=200)
    cmds.radioButtonGrp('irUI_renderType', label='Render Type', cl2=['left','left'], nrb=2, la2=('Animation', 'Item'), vr=True, cw=(1,70), sl=1, onc=changeRenderType)
    cmds.radioButtonGrp('irUI_renderSize', label='Render Size', cl2=['left','left'], nrb=3, la3=('130x130', '70x70', 'Render Settings'), vr=True, cw=(1,70), sl=1)
    # cmds.checkBox('irUI_hideObjects', label='Hide non-mesh objects', v=True)
    cmds.separator()
    cmds.button(label='Render Image', command=doRender, width=200, bgc=(00.5,1.0,0.5))
    cmds.window(win, edit=True, width=200)
    cmds.showWindow(win)

    setViewportRenderSettings()
    visible = False
    if cmds.window('unifiedRenderGlobalsWindow', q=True, ex=True):
        visible = cmds.window('unifiedRenderGlobalsWindow',q=True, vis=True)
    mel.eval('unifiedRenderGlobalsWindow()')
    cmds.window('unifiedRenderGlobalsWindow',e=True, vis=visible)
    size = (cmds.getAttr('defaultResolution.width'), cmds.getAttr('defaultResolution.height'))
    if not size[0] == size[1]:
        print('Resetting resolution to square.')
        cmds.setAttr('defaultResolution.height', size[0])
        cmds.setAttr('defaultResolution.deviceAspectRatio', 1.0)
    setHardwareRenderSettings()
