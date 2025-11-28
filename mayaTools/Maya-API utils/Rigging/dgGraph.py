import maya.OpenMaya as OpenMaya
import sys, os, shutil

def iterateMeshesInScene():
    # 
    # Iterates all the meshes in the scene and returns DagPathArray 
    # containing dagpaths of all the meshes
    # 

    dagIterator = OpenMaya.MItDag( OpenMaya.MItDag.kDepthFirst, OpenMaya.MFn.kMesh )
    dagNodeFn = OpenMaya.MFnDagNode()
    mDagPathArray = OpenMaya.MDagPathArray()
    while( not dagIterator.isDone() ):            
        currentObj = dagIterator.currentItem()
        dagNodeFn.setObject( currentObj )
        mDagPath = OpenMaya.MDagPath()
        dagNodeFn.getPath(mDagPath)
        mDagPathArray.append(mDagPath)
        dagIterator.next()
    return mDagPathArray

def copyUsedTexturesToFolderAndRelink(destination_path):
    # 
    # This function iterates over all the meshes in the scene and find out connected shaders, materials 
    # and textures. After collecting all the used textures, it copies them over to destination_path and
    # update/relink file nodes.

    # Eg: 
    # print dgGraph.copyUsedTexturesToFolderAndRelink(r'C:\Dropbox\Chayan-Only\Rhymes\Naani\Maya_setup\sourceimages\Room')
    # 

    if not os.path.exists(destination_path):
        os.makedirs(destination_path)

    allTexturesPaths = []
    allTextureMPlugs = []
    mDagPathArray = iterateMeshesInScene()
    for i in range(mDagPathArray.length()):
        shader, mats, fileNodes, normalNodes, texturePaths, mPlugs = getShaderMatTexConnected(mDagPathArray[i])
        if len(texturePaths) > 0:
            for j in range(len(texturePaths)):
                #if not texturePaths[i] in allTexturesPaths:
                allTexturesPaths.append(texturePaths[j])
                allTextureMPlugs.append(mPlugs[j])

    for i in range(len(allTexturesPaths)):
        dirPath = os.path.dirname(allTexturesPaths[i])

        if not dirPath == destination_path:
            fileName = os.path.basename(allTexturesPaths[i])
            destFilePath = os.path.join(destination_path, fileName)
            mPlug = allTextureMPlugs[i]
            try:
                shutil.copyfile(allTexturesPaths[i], destFilePath )
                mPlug.setString(destFilePath)
                print("copied and linked : " + mPlug.name() + " : " + destFilePath)
            except:
                print("Error : Can not copy - " + allTexturesPaths[i] + "  - To : " +  destFilePath)

def printUsedHyperGraph():
    mDagPathArray = iterateMeshesInScene()
    for i in range(mDagPathArray.length()):
        print(getShaderMatTexConnected(mDagPathArray[i]))

def _iteratePlugsToFindType(mObj_type,type_node):
        mFnDependNode = OpenMaya.MFnDependencyNode(mObj_type)
        mPlugArray_connections = OpenMaya.MPlugArray()
        mFnDependNode.getConnections(mPlugArray_connections)
        mObjArray_typeNodes = OpenMaya.MObjectArray()
        for i in range(mPlugArray_connections.length()):
            mPlugArray = OpenMaya.MPlugArray()
            mPlugArray_connections[i].connectedTo(mPlugArray,True,False)
            for j in range(mPlugArray.length()):
                if mPlugArray[j].node().apiTypeStr() == type_node:
                    mObjArray_typeNodes.append(mPlugArray[j].node())
                
                mObjArray_typeN = _iteratePlugsToFindType(mPlugArray[j].node(), type_node)
                for k in range(mObjArray_typeN.length()):
                    mObjArray_typeNodes.append(mObjArray_typeN[k])

            # print mPlugArray_connections[i].node().name()
            # if mPlugArray_connections[i].node().apiTypeStr() == type_node:
            #     mObjArray_typeNodes.append(mPlugArray_connections[i].node())
            # mObjArray_typeN = _iteratePlugsToFindType(mPlugArray_connections[i].node(), type_node)

        return mObjArray_typeNodes
             
def getShaderMatTexConnected(meshName):
        # 
        # This function reads the passed meshName or dagPath of mesh
        # and returns the shaders and materials connected respectively.
        # 
        mDagPath = OpenMaya.MDagPath()
        mFnMesh = OpenMaya.MFnMesh()

        if isinstance(meshName, str):
            mObject = OpenMaya.MObject()
            
            mSelectionList = OpenMaya.MSelectionList()
            try:
                mSelectionList.add(meshName)
            except:
                return "Does not exist in the scene"
            mSelectionList.getDagPath(0,mDagPath)
            mSelectionList.getDependNode(0,mObject)
            

        elif str(type(meshName)) == "<class 'maya.OpenMaya.MDagPath'>":
                mDagPath = meshName
        else:
            return None
        
        try:
            mFnMesh.setObject(mDagPath)
        except:
            return "Not a mesh"

        mObjArray_sets = OpenMaya.MObjectArray()
        mObjArray_comps = OpenMaya.MObjectArray()
        mIntArray_index = OpenMaya.MIntArray()
        
        # 1. Find all the shaders connected to the Mesh
        mFnMesh.getConnectedShaders(mDagPath.instanceNumber(), mObjArray_sets,  mIntArray_index)
        shadersConnected = []
        materialsConnected = []
        texturesConnected = []
        redShiftNormalConnected = []
        imageFile = []
        mPlugTextures = []
        # This loop will go though all the SHADERS selected to the given mesh
        for i in range(mObjArray_sets.length()):
                # Finding Materials connected to shader or shaderEngine
                mFnDependNode_shader = OpenMaya.MFnDependencyNode(mObjArray_sets[i])
                shadersConnected.append(mFnDependNode_shader.name())
                mPlugArray_shaderConnnections = OpenMaya.MPlugArray()
                # 1. finding all connections of the shader
                mFnDependNode_shader.getConnections(mPlugArray_shaderConnnections)
                for j in range(mPlugArray_shaderConnnections.length()):
                    mPlugArray1 = OpenMaya.MPlugArray()
                    mPlugArray_shaderConnnections[j].connectedTo(mPlugArray1,True,True)
                    for k in range(mPlugArray1.length()):
    
                        # if api Type  is MATERIAL node
                        # material nodes can be of multiple type, they may be coming from a plugin as well eg: Redshift, VRay of somthing else
                        # so we will consider any node that has "outColor" plug as Material
                        try:
                            mFnDependNode_material = OpenMaya.MFnDependencyNode(mPlugArray1[k].node()) 
                            mPlug = mFnDependNode_material.findPlug("outColor")
                            if mPlug:
                                if not (mFnDependNode_material.name() in materialsConnected):
                                    materialsConnected.append(mFnDependNode_material.name())
                                    
                                # FIND TEXTURES
                                mObjArray_fileTextures = _iteratePlugsToFindType(mPlugArray1[k].node(),"kFileTexture")
                                for l in range(mObjArray_fileTextures.length()):
                                    mFnDependNode_texture = OpenMaya.MFnDependencyNode(mObjArray_fileTextures[l])
                                    #if not mFnDependNode_texture.name() in texturesConnected:
                                    texturesConnected.append(mFnDependNode_texture.name())
                                    try:
                                        mPlug_file = mFnDependNode_texture.findPlug("fileTextureName")
                                        imageFile.append(mPlug_file.asString())
                                        mPlugTextures.append(mPlug_file)
                                    except:
                                        pass

                                # FIND REDSHIFT NORMAL NODE
                                mObjArray_normalNode = _iteratePlugsToFindType(mPlugArray1[k].node(),"kPluginDependNode")
                                for l in range(mObjArray_normalNode.length()):
                                        mFnDependNode_normal = OpenMaya.MFnDependencyNode(mObjArray_normalNode[l])
                                        try:
                                            mPlug_file = mFnDependNode_normal.findPlug("tex0")
                                            #if not mFnDependNode_normal.name() in redShiftNormalConnected:
                                            redShiftNormalConnected.append(mFnDependNode_normal.name())
                                            if not mPlug_file.asString() in imageFile:
                                                imageFile.append(mPlug_file.asString())
                                                mPlugTextures.append(mPlug_file)
                                        except:
                                            pass

                                    #print sys.exc_info()
                                
                        except:
                            pass
                            #print sys.exc_info()

        return shadersConnected, materialsConnected, texturesConnected, redShiftNormalConnected, imageFile, mPlugTextures