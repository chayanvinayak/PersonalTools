def setWidthHeightBasedOnSubDivision(objName, width="", height=""):
    # MObject
    mObj = OpenMaya.MObject()
    mSelectionList = OpenMaya.MSelectionList()
    mSelectionList.add(objName)
    mSelectionList.getDependNode(0, mObj)
    
    # Dag Path
    mDagPath = OpenMaya.MDagPath()
    OpenMaya.MFnDagNode(mObj).getPath(mDagPath)
    
    
    print mDagPath.fullPathName()
    mDagPath.extendToShape()
    print mDagPath.fullPathName()
    # MFnMesh
    
    mFnMesh = OpenMaya.MFnMesh(mDagPath)
    mFnDagNode = OpenMaya.MFnDagNode(mObj)
    print mFnDagNode.fullPathName()
    print mFnMesh.fullPathName()
    
    # Dependency Node
    
    mFnDependencyNode = OpenMaya.MFnDependencyNode(mObj)
    mFnDependencyNode.name()
    
    mPlugArray = OpenMaya.MPlugArray()
    mFnMesh.getConnections(mPlugArray)
    
    print mPlugArray[0].name()
    print mPlugArray[1].name()
    
    
    connectPlug_mPlugArray = OpenMaya.MPlugArray()
    inMeshPlug = OpenMaya.MPlug()
    for i in range(0, mPlugArray.length()):
        if ("inMesh" in mPlugArray[i].name()):
            inMeshPlug = mPlugArray[i]    
    
    inMeshPlug.connectedTo(connectPlug_mPlugArray, True, False)
    print connectPlug_mPlugArray[0].name()
    
    mFnDependencyNode = OpenMaya.MFnDependencyNode(connectPlug_mPlugArray[0].node())
    print mFnDependencyNode.name()
    widthPlug = ""
    heightPlug = ""
    try:
        '''
        If this is the structure
         _________        ______________
        |         |      |              |
        | pPlane1 |----->| pPlaneShape1 |----->
        |_________|      |______________|
         
        
        
        ''' 
        widthPlug = mFnDependencyNode.findPlug("width")
        heightPlug = mFnDependencyNode.findPlug("height")

    
    except:
        '''
        If this is the structure
         _________         ____________________            ______________
        |         |       |                    |          |              |
        | pPlane1 |------>| polyColorPerVertex |  ------->| pPlaneShape1 |----->
        |_________|       |____________________|          |______________|
         
        
        
        ''' 
        mPlugArray = OpenMaya.MPlugArray()
        mFnDependencyNode.getConnections(mPlugArray)
        connectPlug_mPlugArray = OpenMaya.MPlugArray()
        
        inputPolymesh = OpenMaya.MPlug()
        for i in range(0, mPlugArray.length()):
            print mPlugArray[i].name()
            if ("inputPolymesh" in mPlugArray[i].name()):
                inputPolymesh = mPlugArray[i]
        
        inputPolymesh.connectedTo(connectPlug_mPlugArray, True, False)
        #print connectPlug_mPlugArray[0].name()
        mFnDependencyNode = OpenMaya.MFnDependencyNode(connectPlug_mPlugArray[0].node())
        print mFnDependencyNode.name()
        widthPlug = mFnDependencyNode.findPlug("width")
        heightPlug = mFnDependencyNode.findPlug("height")

    if width == "" and height == "":
        widthPlug.setInt(mFnDependencyNode.findPlug("subdivisionsWidth").asInt())
        heightPlug.setInt(mFnDependencyNode.findPlug("subdivisionsHeight").asInt())
    if (width == "") and (not height == ""):
        widthPlug.setInt(mFnDependencyNode.findPlug("subdivisionsWidth").asInt())
        heightPlug.setInt(height)    
    if (not width == "") and (height == ""):
        widthPlug.setInt(width)        
        heightPlug.setInt(mFnDependencyNode.findPlug("subdivisionsHeight").asInt())
    elif(not width == "") and (not height == ""):
        widthPlug.setInt(width)
        heightPlug.setInt(height)    