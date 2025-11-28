import maya.OpenMaya as OpenMaya

def getShaderMatTexConnected(meshName):
    """
    This function reads the passed meshName and returns the shaders and materials connected respectively.
        
    """  
    #meshName = "item_penguin_neck_4366_RookiesCardboardBox"
    mObject = OpenMaya.MObject()
    mDagPath = OpenMaya.MDagPath()
    mSelectionList = OpenMaya.MSelectionList()
    try:
        mSelectionList.add(meshName)
    except:
        return "Does not exist in the scene"
    mSelectionList.getDagPath(0,mDagPath)
    mSelectionList.getDependNode(0,mObject)
    
    mFnMesh = OpenMaya.MFnMesh()
    try:
        mFnMesh.setObject(mDagPath)
    except:
        return "Not a mesh"
    
    mObjArray_sets = OpenMaya.MObjectArray()
    mObjArray_comps = OpenMaya.MObjectArray()
    mIntArray_index = OpenMaya.MIntArray()
    
    #########  Finding all connected shaders or ShadingEngines  #####################
    #                                                                               #
    #     ________             ________              ________         _______       #
    #    | -----  |           |        |            |        |       |       |      #
    #    ||image| |           |        |            |        |       |       |      #
    #    | -----  |           |        |            |        |       |       |      #
    #    |  TEX   |---------->|  MAT   |----------->|   SG   |------>| MESH  |      #
    #    |Texture |           |Material|            |(shader)|       |       |      #
    #    |________|           |________|            |________|       |_______|      #
    #      Level3               Level2                Level1           Level0       #
    #                                                                               #
    #################################################################################
    
    # 1. Find all the shaders connected to the Mesh
    mFnMesh.getConnectedShaders(mDagPath.instanceNumber(), mObjArray_sets,  mIntArray_index)
    shadersConnected = []
    materialsConnected = []
    texturesConnected = []
    imageFile = []
    # This loop will go though all the SHADERS selected to the given mesh
    for i in xrange(mObjArray_sets.length()):
            # Finding Materials connected to shader or shaderEngine
            mFnDependNode_shader = OpenMaya.MFnDependencyNode(mObjArray_sets[i])
            shadersConnected.append(mFnDependNode_shader.name())
            mPlugArray_shaderConnnections = OpenMaya.MPlugArray()
            # 1. finding all connections of the shader
            mFnDependNode_shader.getConnections(mPlugArray_shaderConnnections)
            print materialsConnected
            for j in xrange(mPlugArray_shaderConnnections.length()):
                mPlugArray1 = OpenMaya.MPlugArray()
                mPlugArray_shaderConnnections[j].connectedTo(mPlugArray1,True,True)
                for k in xrange(mPlugArray1.length()):
                    # if api Type  is MATERIAL node
                    if mPlugArray1[k].node().apiTypeStr() == "kPluginHwShaderNode" or mPlugArray1[k].node().apiTypeStr() == "kLambert" or mPlugArray1[k].node().apiTypeStr() == "kBlinn" or mPlugArray1[k].node().apiTypeStr() == "kLayeredShader" or mPlugArray1[k].node().apiTypeStr() == "kRampShader" or mPlugArray1[k].node().apiTypeStr() == "kSurfaceShader" :
                        mFnDependNode_material = OpenMaya.MFnDependencyNode(mPlugArray1[k].node())
                        #print materialsConnected
                        #print mFnDependNode_material.name()                        
                        print str(k) + " : " + str(mFnDependNode_material.name() in materialsConnected)
                        if not (mFnDependNode_material.name() in materialsConnected):
                            print mFnDependNode_material.name()
                            materialsConnected.append(mFnDependNode_material.name())
                        # 2. finding all connections of the material
                        mPlugArray_materialConnnections = OpenMaya.MPlugArray()
                        mFnDependNode_material.getConnections(mPlugArray_materialConnnections)
                        for l in xrange(mPlugArray_materialConnnections.length()):
                            mPlugArray2 = OpenMaya.MPlugArray()
                            mPlugArray_materialConnnections[l].connectedTo(mPlugArray2,True,True)
                            for m in xrange(mPlugArray1.length()):
                                # if api Type is TEXTURE node
                                if mPlugArray2[m].node().apiTypeStr() == "kFileTexture":
                                    mFnDependNode_texture = OpenMaya.MFnDependencyNode(mPlugArray2[k].node())
                                    if not mFnDependNode_texture.name() in texturesConnected:
                                        texturesConnected.append(mFnDependNode_texture.name())
                                        mPlug_file = mFnDependNode_texture.findPlug("fileTextureName")
                                        if not mPlug_file.asString() in imageFile:
                                            imageFile.append(mPlug_file.asString())
    return shadersConnected,materialsConnected,texturesConnected,imageFile
print getShaderMatTexConnected("meshName")
