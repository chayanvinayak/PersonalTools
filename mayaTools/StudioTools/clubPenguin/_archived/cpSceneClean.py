import maya.cmds as cmds
import maya.mel as mel
import re as re

CONST_HARD_EDGE_THRESHOLD = 0.3
CONST_NORMAL_ANGLE = 90

def SetLabelPass(textLabel, value=None):
    if(cmds.text(textLabel, q=True, ex=True)):
        if value is None:
            cmds.text(textLabel, edit=True, label='Pass/Fail', bgc=(0.5,0.5,0.5))
        elif(value==True):
            cmds.text(textLabel, e=True, label='Pass', bgc=(0.25,1.0,0.25))
        elif(value==False):
            cmds.text(textLabel, e=True, label='Fail', bgc=(1.0,0.25,0.25))
        else:
            cmds.text(textLabel, e=True, label=value, bgc=(1.0,1.0,0.25))

def CheckSingleMesh(empty=False, auto=False):
    print('***** Checking for a single mesh in the scene *****')
    meshes = cmds.ls(et='mesh')
    if(len(meshes) > 1):
        result='Yes'
        if(not auto):
            result = cmds.confirmDialog(t='Confirm Combine', m='Multiple meshes have been found. Combine them into one mesh?', b=['Yes','No'], db='Yes', cb='No', ds='No')
        if(result=='Yes'):
            try:
                print('\tCombining multiple meshes into a single mesh.')
                cmds.select(meshes, replace=True)
                combine=cmds.polyUnite(ch=False)
            except:
                SetLabelPass('checkSingleMeshLabel', False)
    meshes = cmds.ls(et='mesh', l=True)
    if(len(meshes) == 1):
        try:
            parent = cmds.listRelatives(meshes[0], parent=True)[0]
            scene=cmds.file(q=True, sn=True)
            if(scene):
                fileName = scene.split('/')[-1].split('.')[0]
                if not parent == fileName or fileName == meshes[0].split('|')[-1]:
                    print('\tRenaming single mesh to: %s' % fileName)
                    cmds.rename(meshes[0], (fileName + 'Shape'))
                    cmds.rename(parent, fileName)
                
                    
            SetLabelPass('checkSingleMeshLabel', True)
        except:
            SetLabelPass('checkSingleMeshLabel', False)
    else:
        SetLabelPass('checkSingleMeshLabel', False)
        print('\tMultiple meshes found in scene that cannot be collapsed into one.')
        print('\tTry deleting history on these meshes before collapsing:')
        for mesh in meshes:
            print(mesh)
        print('\tTotal: ' + str(len(meshes)) + ' meshes.')

def RebuildMaterial(empty=False, auto=False):
    print('***** Rebuilding Textures and Materials *****')
    scene=cmds.file(q=True, sn=True)
    if(scene):
        passing = True
        import os
        object = os.path.split(scene)[1].split('.')[0]
        if(cmds.objExists(object)):
            try:
                nodeName = os.path.split(scene)[1][13:-3]
                fileNode = cmds.shadingNode('file', asTexture=True)
                fileNode = cmds.rename(fileNode, nodeName + '_FILE')
                texPath = scene.replace('/mesh/', '/texture/')[:-3] + '.png'
                cmds.setAttr(fileNode + '.fileTextureName', texPath, type='string')
                mat = cmds.shadingNode('lambert', asShader=True)
                mat = cmds.rename(mat, nodeName + '_MAT')
                sg = cmds.sets(renderable=True, noSurfaceShader=True, empty=True, name=nodeName + '_SG')
                cmds.connectAttr(mat + '.outColor', sg + '.surfaceShader', f=True)
                cmds.connectAttr(fileNode + '.outColor', mat + '.color', f=True)
                cmds.connectAttr(fileNode + '.outTransparency', mat + '.transparency', f=True)
                cmds.select(object, r=True)
                cmds.sets(forceElement=sg)
                cmds.select(mat)
                mel.eval('source VRP_toonShaderAttribute;VRP_toonShaderAttribute();')
                mel.eval('MLdeleteUnused;')
            except:
                passing = False
        else:
            passing = False
            print('Appropriate mesh does not exist in scene: ' + object)
        if passing:
            SetLabelPass('RebuildMaterialLabel', True)
        else:
            SetLabelPass('RebuildMaterialLabel', False)
    else:
        SetLabelPass('RebuildMaterialLabel', False)
        print('\tScene has not been saved. Texture paths cannot be verified until scene is properly saved.')

def CheckTexturePaths(empty=False, auto=False):
    import os
    print('***** Checking that Texture Paths point to project *****')
    scene=cmds.file(q=True, sn=True)
    if(scene):
        passing = True
        fileNodes = cmds.ls(type='file')
        if(len(fileNodes) > 0):
            regexScene = '(.*/penguin/|.*/puffle/)(mesh/)(.*/.*\..*)'
            regexTexture = '(.*/penguin/|.*/puffle/)(texture/)(.*/.*\..*)'
            ms = re.search(regexScene, scene)
            if not ms:
                print('\tScene is not a valid Penguin or Puffle scene. Cannot validate texture paths.')
                SetLabelPass('checkTexturePathsLabel', False)
                return
            # regexPath = '(.*/)(penguin|puffle)/texture/.*/(.*\.).*'
            for fileNode in fileNodes:
                texPath = cmds.getAttr(fileNode + '.fileTextureName')
                m = re.search(regexTexture, texPath)
                if m:
                    if ms.groups()[0] == m.groups()[0]:
                        print('\tTexture path is   correct: ' + texPath)
                        if os.path.split(texPath)[1].split('.')[0] == os.path.split(scene)[1].split('.')[0]:
                            print('\tTexture file is   correct: ' + texPath)
                        elif not os.path.split(texPath)[1] == 'defaultExport_toonRamp.png':
                            print('\tTexture may not be pointing to correct file: ' + texPath)
                            passing = False
                    else:
                        if ms.groups()[0].lower() == m.groups()[0].lower():
                            newPath = ms.groups()[0] + m.groups()[1] + m.groups()[2]
                            print('\tTexture path is incorrect: ' + texPath)
                            print('\tTexture path was fixed   : ' + newPath)
                            cmds.setAttr(fileNode + '.fileTextureName', newPath, type='string')
                        else:
                            print('\tTexture path is incorrect: ' + texPath)
                            passing = False
                else:
                    print('\tTexture path is incorrect: ' + texPath)
                    passing = False
        if(not len(fileNodes) == 2):
            print('\tExpected 2 texture nodes. Found ' + str(len(fileNodes)))
            passing = False
        if passing:
            SetLabelPass('checkTexturePathsLabel', True)
        else:
            # result = cmds.confirmDialog(t='Find Textures', m='One or more textures point outside the project.\nAttempt to find these files in the project?', b=['Yes','No'], db='Yes', cb='No', ds='No')
            SetLabelPass('checkTexturePathsLabel', False)
    else:
        SetLabelPass('checkTexturePathsLabel', False)
        print('\tScene has not been saved. Texture paths cannot be verified until scene is properly saved.')
    
def CheckTexturesExist(empty=False, auto=False):
    print('***** Checking for Textures on disk *****')
    passing = True
    meshes = cmds.ls(type='mesh')
    for mesh in meshes:
        if not cmds.listSets(type=1, o=mesh):
            print('\tMesh has no material assigned: ' + mesh)
            passing = False
    fileNodes = cmds.ls(type='file')
    import os
    if(len(fileNodes) > 0):
        for fileNode in fileNodes:
            texPath = cmds.getAttr(fileNode + '.fileTextureName')
            if(not os.path.exists(texPath)):
                print('\tTexture file does not exist: ' + texPath)
                passing = False
    else:
        print('\tThere are no textures in the scene.')
        SetLabelPass('checkTexturesExistLabel', 'Warning')
        return
    if passing:
        SetLabelPass('checkTexturesExistLabel', True)
    else:
        SetLabelPass('checkTexturesExistLabel', False)

def CheckNormals(empty=False, auto=False):
    print('***** Checking Normals *****')
    selection = cmds.ls(sl=True)
    meshes = cmds.ls(et='mesh', fl=True)
    hardMeshes = []
    meshMessage = ''
    ok = True
    for mesh in meshes:
        cmds.select(mesh)
        cmds.selectType( pe=True )
        cmds.polySelectConstraint( m=3, t=0x8000, sm=1 ) # to get hard edges
        hardEdges = len(cmds.ls(sl=True, fl=True))
        cmds.polySelectConstraint( m=3, t=0x8000, sm=2 ) # to get soft edges
        softEdges = len(cmds.ls(sl=True, fl=True))
        cmds.polySelectConstraint(sm=0) # remove the constraint
        if hardEdges / float(hardEdges + softEdges) > CONST_HARD_EDGE_THRESHOLD:
            hardMeshes.append(mesh)
            meshMessage += mesh + '\n'
    if len(hardMeshes):
        result='No'
        if(auto):
            SetLabelPass('checkNormalsLabel', 'Warning')
            cmds.select(clear=True)
            return
        else:
            result = cmds.confirmDialog(t='Confirm Combine', m='More hard edges found than threshold allows on mesh(es):\n' + meshMessage + '\nAutomatically fix these hard edges?', b=['Yes','No'], db='Yes', cb='No', ds='No')
    if ok:
        SetLabelPass('checkNormalsLabel', True)
    else:
        SetLabelPass('checkNormalsLabel', 'Warn')
    cmds.select(selection, replace=True)
    
def CheckDoubleSided(empty=False, auto=False):
    print('***** Checking doubleSided attribute on mesh *****')
    meshes = cmds.ls(et='mesh')
    check = cmds.getAttr((meshes[0] + '.doubleSided'))
    if (check != 0):
        result = 'Yes'
        if(not auto):
            result = cmds.confirmDialog(t='Confirm Single-Sided', m='This mesh is double-sided. Change to single-sided?', b=['Yes','No'], db='Yes', cb='No', ds='No')
        if (result == 'Yes'):
            try:
                cmds.setAttr((meshes[0] + '.doubleSided'), 0)
                SetLabelPass('doubleSidedLabel', True)
            except:
                SetLabelPass('doubleSidedLabel', False)
    else:
        SetLabelPass('doubleSidedLabel', True)

        
def CheckForWeight(empty=False):
    print('***** Checking for Weight file *****')
    scene=cmds.file(q=True, sn=True)
    if(scene):
        import os
        folder, fileName = os.path.split(scene)
        weightFile = folder + '/' + fileName.split('.')[0] + '.wgt'
        if os.path.exists(weightFile):
            SetLabelPass('checkWeightFileLabel', True)
            return
        import AlienbrainMaya
        AlienbrainMaya.getLatest(weightFile)
        if os.path.exists(weightFile):
            SetLabelPass('checkWeightFileLabel', True)
            return
        print('\tWeight file does not exist locally or in Alienbrain.')
        SetLabelPass('checkWeightFileLabel', False)
    else:
        print('\tScene must be saved before a weight file can be located.')
        SetLabelPass('checkWeightFileLabel', False)
        
def DeleteHistory(empty=False):
    print('***** Deleting History *****')
    meshes = cmds.ls(et='mesh', fl=True)
    try:
        for mesh in meshes:
            if cmds.objExists(mesh):
                cmds.delete(mesh, ch=True)
        SetLabelPass('deleteHistoryLabel', True)
        print('\tHistory deleted successfully.')
    except:
        SetLabelPass('deleteHistoryLabel', False)
        print('\tHistory could not be deleted.')

def FreezeTransformations(empty=False):
    print('***** Freezing Transformations *****')
    meshes = cmds.ls(et='mesh', fl=True)
    try:
        for mesh in meshes:
            if cmds.objExists(mesh):
                meshTransform = cmds.listRelatives(mesh, p=True)
                cmds.makeIdentity(meshTransform[0], apply=True, t=1, r=1, s=1, n=0)
        SetLabelPass('freezeTransformsLabel', True)
        print('\tTransformations Frozen.')
    except:
        SetLabelPass('freezeTransformsLabel', False)
        print('\tTransformations could not be frozen.')
    
def ZeroPivotPoints(empty=False):
    print('***** Moving Pivot Points to Origin *****')
    meshes = cmds.ls(et='mesh', fl=True)
    try:
        for mesh in meshes:
            if cmds.objExists(mesh):
                parent = cmds.listRelatives(mesh, p=True)[0]
                cmds.xform(parent, ws=True, sp=(0,0,0), rp=(0,0,0))
        SetLabelPass('zeroPivotLabel', True)
        print('\tPivots have been moved to the origin.')
    except:
        SetLabelPass('zeroPivotLabel', False)
        print('\tPivots could not be moved to the origin.')
    
def CheckAll(empty=False, batch=False):
    DeleteHistory()
    cmds.refresh()
    FreezeTransformations()
    cmds.refresh()
    ZeroPivotPoints()
    cmds.refresh()
    CheckSingleMesh(auto=True)
    cmds.refresh()
    # CheckTexturePaths(auto=True)
    # cmds.refresh()
    RebuildMaterial(auto=True)
    cmds.refresh()
    CheckTexturesExist(auto=True)
    cmds.refresh()
    CheckNormals(auto=True)
    cmds.refresh()
    CheckForWeight()
    cmds.refresh()
    CheckDoubleSided(auto=True)
    cmds.refresh()
    if batch==True:
        return
    else:
        labelList = ['RebuildMaterialLabel','checkSingleMeshLabel','checkTexturesExistLabel','checkWeightFileLabel','deleteHistoryLabel','freezeTransformsLabel','zeroPivotLabel','doubleSidedLabel']
        for eachLabel in labelList:
            passQuery = cmds.text(eachLabel, q=True, label=True)
            if passQuery == "Pass":
                continue
            else:
                return
        try:
            mel.eval("abMenuCreatePreview;")
        except:
            mel.eval("abMenuTogglePlugin;")
            mel.eval("abMenuCreatePreview;")
            mel.eval("abMenuTogglePlugin;")

def ShrinkWindow(empty=False):
    cmds.window('psc_window', e=True, width=50, height=50)
    
def ApplyUVTemplate(empty=False):
    print('***** Applying UV Template to material *****')
    scene=cmds.file(q=True, sn=True)
    if(scene):
        filePath = 'Z:/pim/Maya/templates/CPUVMap.jpg'
        passing = True
        import os
        object = os.path.split(scene)[1].split('.')[0]
        if(cmds.objExists(object)):
            import shading
            reload(shading)
            shapes = cmds.listRelatives(object, s=True)
            for shape in shapes:
                fileNodes = shading.getFileNodesFromObjects([shape])
                for fileNode in fileNodes:
                    cmds.setAttr(fileNode + '.fileTextureName', filePath, type='string')

def ShowWindow(empty=False):
    if(cmds.window('psc_window', q=True, ex=True)):
        cmds.deleteUI('psc_window', window=True)
    win = cmds.window('psc_window', title='Mesh Scene Verify', toolbox=True)
    cmds.columnLayout(adj=True)
    cmds.rowColumnLayout(parent=win, nc=2)
    cmds.button(label='Check Single Mesh', c=CheckSingleMesh)
    cmds.text('checkSingleMeshLabel', width=50)
    SetLabelPass('checkSingleMeshLabel')

    # cmds.button(label='Check Texture Paths', c=CheckTexturePaths)
    # cmds.text('checkTexturePathsLabel')
    # SetLabelPass('checkTexturePathsLabel')

    cmds.button(label='Rebuild Material', c=RebuildMaterial)
    cmds.text('RebuildMaterialLabel')
    SetLabelPass('RebuildMaterialLabel')

    cmds.button(label='Check Textures Exist', c=CheckTexturesExist)
    cmds.text('checkTexturesExistLabel')
    SetLabelPass('checkTexturesExistLabel')

    cmds.button(label='Check Normals', c=CheckNormals)
    cmds.text('checkNormalsLabel')
    SetLabelPass('checkNormalsLabel')

    cmds.button(label='Check for Weight File', c=CheckForWeight)
    cmds.text('checkWeightFileLabel')
    SetLabelPass('checkWeightFileLabel')

    cmds.button(label='Delete History', c=DeleteHistory)
    cmds.text('deleteHistoryLabel')
    SetLabelPass('deleteHistoryLabel')

    cmds.button(label='Freeze Transforms', c=FreezeTransformations)
    cmds.text('freezeTransformsLabel')
    SetLabelPass('freezeTransformsLabel')

    cmds.button(label='Zero-Out Pivot Point', c=ZeroPivotPoints)
    cmds.text('zeroPivotLabel')
    SetLabelPass('zeroPivotLabel')
    
    cmds.button(label='Single-sided', c=CheckDoubleSided)
    cmds.text('doubleSidedLabel')
    SetLabelPass('doubleSidedLabel')

    cmds.button(label='Check All', c=CheckAll)
    cmds.button(label='Reset', bgc=(0.5,0.5,0.5), c=ShowWindow)
    cmds.columnLayout(adj=True,p=win)
    # cmds.frameLayout(label='Advanced', cll=True, cl=True, cc=ShrinkWindow)
    cmds.frameLayout(label='Extras', cll=True, cl=True)
    cmds.button(label='UV Map', c=ApplyUVTemplate)
    cmds.window(win, e=True, width=50, height=50)
    cmds.showWindow(win)