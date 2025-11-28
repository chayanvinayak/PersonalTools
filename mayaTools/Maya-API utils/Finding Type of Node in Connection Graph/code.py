def findNodeType(inConnectionGraphOf,nodeType="kSkinClusterFilter" ):
'''
This function finds a particular type of node inside a connection graph of an object in the scene.

'''
        # Find DagPath and MObject of the object 
        mSel = OpenMaya.MSelectionList()
        mObj_mesh = OpenMaya.MObject()
        mDagPath_mesh = OpenMaya.MDagPath()
        mSel.add(inConnectionGraphOf)
        mSel.getDagPath(0,mDagPath_mesh)
        mSel.getDependNode(0,mObj_mesh)
        
        # Create MPlugArray
        mPlugArray_allConnections = OpenMaya.MPlugArray()
        mPlugArray = OpenMaya.MPlugArray()

        
        # Get first connections of connection graph
        mFnMesh = OpenMaya.MFnMesh(mDagPath_mesh)
        mFnMesh.getConnections(mPlugArray)        
        for i in xrange(mPlugArray.length()):
            mPlugArray_allConnections.insert(mPlugArray[i],mPlugArray_allConnections.length())


        # Loop through all nested connectios found and check if provided node type exists in connection graph    
        while(mPlugArray_allConnections.length()):
            mScriptUtil = OpenMaya.MScriptUtil(0)
            unsignedInt_index= mScriptUtil.asUint()
            mPlug = mPlugArray_allConnections[0]
            # If found then return MPlug and exit
            if mPlug.node().apiTypeStr() == nodeType:
                print "Found"
                return mPlug
                break
            # If not found, find further connected nodes
            else:                
                mPlugArray_allConnections.remove(unsignedInt_index)            
                mPlug.connectedTo(mPlugArray,True,True)
                for i in xrange(mPlugArray.length()):
                    mPlugArray_allConnections.insert(mPlugArray[i],mPlugArray_allConnections.length())   