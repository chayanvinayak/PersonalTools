import maya.OpenMaya as OpenMaya
import maya.cmds as cmds
import maya.utils
import mayaLib as ml
import sys
import math
import vector


def GetAverageNormal (mVectorArray_normals):
    mVector_avgNormal = OpenMaya.MVector()
    for i in range(mVectorArray_normals.length()):
        v = mVectorArray_normals[i]
        mVector_avgNormal.x += mVectorArray_normals[i].x
        mVector_avgNormal.y += mVectorArray_normals[i].y
        mVector_avgNormal.z += mVectorArray_normals[i].z
 
    mVector_avgNormal.x /= mVectorArray_normals.length()
    mVector_avgNormal.y /= mVectorArray_normals.length()
    mVector_avgNormal.z /= mVectorArray_normals.length()
    return mVector_avgNormal


def GetSelectedVertexInfo(symmetryAxis = 'x'):
    #
    # symmetryAxis : is to find out on which side of the mesh vertex lies eg: lef, right, center 
    #
    # This function returns the information of selected vertices
    #
    activeSelectionList = OpenMaya.MSelectionList()
    OpenMaya.MGlobal.getActiveSelectionList(activeSelectionList)
    objectComponent = []
    for i in range(activeSelectionList.length()):
        mDagPath = OpenMaya.MDagPath()
        mObj = OpenMaya.MObject()
        mFnComponent = OpenMaya.MFnComponent()
        mFnTrans_mesh = OpenMaya.MFnTransform()
        sides = []
        activeSelectionList.getDagPath(i, mDagPath, mObj)
    
        if (not mObj.apiTypeStr() == 'kInvalid' ):
            try:
                mFnTrans_mesh.setObject(mDagPath)
            except:
                mDagPath.pop()
                mFnTrans_mesh.setObject(mDagPath)
            mFnComponent.setObject(mObj)
            vertIndices = []
            mPointArray_vertWPos = OpenMaya.MPointArray()
            mVectorArray_vertNormals = OpenMaya.MVectorArray()
            mVectorArray_vertOrient = OpenMaya.MVectorArray()
            mObjectArray_vert = OpenMaya.MObjectArray()

            if (mObj.apiTypeStr() == "kMeshEdgeComponent"):
                meshIt = OpenMaya.MItMeshEdge(mDagPath, mObj)
                selectedVertId = []
                while not meshIt.isDone():
                    index = meshIt.index(0)
                    if(not index in selectedVertId):
                        selectedVertId.append(index)
                    index = meshIt.index(1)
                    if(not index in selectedVertId):
                        selectedVertId.append(index)
                    #selectedVertId.append(meshIt..vertexId(0))
                    #selectedVertId.append(meshIt.vertexId(1))
                    meshIt.next()
                
                meshIt = OpenMaya.MItMeshVertex(mDagPath)
                while not meshIt.isDone():
                    if (meshIt.index() in selectedVertId):
                        vertIndices.append(meshIt.index())
                        # vertIndices.append(meshIt.vertId())
                        mObjectArray_vert.append(meshIt.currentItem())
                        mPointArray_vertWPos.append(meshIt.position(OpenMaya.MSpace.kWorld))

                        # getNormals() returns all the normals of the current vertex contributing to all the faces.
                        # eg: one vertex can be a part of different faces so we will collect the normals of all the faces 
                        #     and then take the average

                        mVectorArray_normals = OpenMaya.MVectorArray()
                        meshIt.getNormals(mVectorArray_normals, OpenMaya.MSpace.kWorld)
                        mVector_avgNormal = GetAverageNormal(mVectorArray_normals)
                        mVectorArray_vertNormals.append(mVector_avgNormal)

                        mPoint_vertOPos = meshIt.position(OpenMaya.MSpace.kObject)
                        sideDecider = 0
                        centerRange = [-0.001, 0.001 ]
                        if symmetryAxis.lower() == 'x':
                            sideDecider = mPoint_vertOPos.x
                        elif symmetryAxis.lower() == 'y':
                            sideDecider = mPoint_vertOPos.y
                        else:
                            sideDecider = mPoint_vertOPos.z

                        if sideDecider > centerRange[1]:
                            sides.append("Left")
                        elif sideDecider < centerRange[0]:
                            sides.append("Right")
                        else:
                            sides.append("Center")
                    meshIt.next()
                objectComponent.append({'dagPath': mDagPath, 'vertIndices': vertIndices, 'vertWPositions': mPointArray_vertWPos, 'vertMObjects' : mObjectArray_vert, 'vertSides' : sides, 'vertNormals' : mVectorArray_vertNormals})

            elif (mObj.apiTypeStr() == "kMeshVertComponent"):
                meshIt = OpenMaya.MItMeshVertex(mDagPath, mObj)
                # meshIt = OpenMaya.MItMeshFaceVertex(mDagPath, mObj)
                while not meshIt.isDone():
                    vertIndices.append(meshIt.index())
                    # vertIndices.append(meshIt.vertId())
                    mObjectArray_vert.append(meshIt.currentItem())
                    mPointArray_vertWPos.append(meshIt.position(OpenMaya.MSpace.kWorld))

                    # getNormals() returns all the normals of the current vertex contributing to all the faces.
                    # eg: one vertex can be a part of different faces so we will collect the normals of all the faces 
                    #     and then take the average
                    mVectorArray_normals = OpenMaya.MVectorArray()
                    meshIt.getNormals(mVectorArray_normals, OpenMaya.MSpace.kWorld)
                    mVector_avgNormal = GetAverageNormal(mVectorArray_normals)
                    mVectorArray_vertNormals.append(mVector_avgNormal)

                    # mVector_normal = OpenMaya.MVector()
                    # meshIt.getNormal(mVector_normal, OpenMaya.MSpace.kWorld)
                    # mVectorArray_vertNormals.append(mVector_normal)

                    mPoint_vertOPos = meshIt.position(OpenMaya.MSpace.kObject)
                    sideDecider = 0
                    centerRange = [-0.001, 0.001 ]
                    if symmetryAxis.lower() == 'x':
                        sideDecider = mPoint_vertOPos.x
                    elif symmetryAxis.lower() == 'y':
                        sideDecider = mPoint_vertOPos.y
                    else:
                        sideDecider = mPoint_vertOPos.z

                    if sideDecider > centerRange[1]:
                        sides.append("Left")
                    elif sideDecider < centerRange[0]:
                        sides.append("Right")
                    else:
                        sides.append("Center")
                    meshIt.next()
                objectComponent.append({'dagPath': mDagPath, 'vertIndices': vertIndices, 'vertWPositions': mPointArray_vertWPos, 'vertMObjects' : mObjectArray_vert, 'vertSides' : sides, 'vertNormals' : mVectorArray_vertNormals})
                # [mDagPath, vertIndex, mPointArray_vertWPos, mObjectArray_vert, side]
    return objectComponent


def CenterOfEdgeLoop():
    selectedVertInfo = GetSelectedVertexInfo(symmetryAxis = 'x')
    mPointArray_wPosOfVerts = selectedVertInfo[0]['vertWPositions']

    average_Pos = OpenMaya.MPoint()
    for i in range(mPointArray_wPosOfVerts.length()):
        average_Pos.x += mPointArray_wPosOfVerts[i].x
        average_Pos.y += mPointArray_wPosOfVerts[i].y
        average_Pos.z += mPointArray_wPosOfVerts[i].z
    average_Pos.x /= mPointArray_wPosOfVerts.length()
    average_Pos.y /= mPointArray_wPosOfVerts.length()
    average_Pos.z /= mPointArray_wPosOfVerts.length()
    print (average_Pos.x , average_Pos.y, average_Pos.z)
    return average_Pos

    


def SortInfoBasedOnPosition(vertexInfoArray, axis = 'x'):
    # Step 1: Unpack set of dictionary
    mDagPath_mesh = vertexInfoArray["dagPath"]
    mPointArray_vertPos = vertexInfoArray["vertWPositions"]
    sideArray = vertexInfoArray["vertSides"]
    mVectorArray_vertNormals = vertexInfoArray["vertNormals"]
    mObj_verts =  vertexInfoArray["vertMObjects"]
    mVector_vertNormals = vertexInfoArray["vertNormals"]

    mPointArray_vertPosSorted = OpenMaya.MPointArray()
    sideArraySorted = []
    mVectorArray_vertNormalsSorted = OpenMaya.MVectorArray()
    mObj_vertsSorted =  OpenMaya.MObjectArray()
    mVector_vertNormalsSorted = OpenMaya.MVectorArray()
    

    # Step 2: Sorte based on positions

    #create a list from MPointArray as it is not mutable (does not support swapping of items)
    list_wPos = []
    for i in range(mPointArray_vertPos.length()):
        list_wPos.append(mPointArray_vertPos[i])

    sortedArrayIndex = list(range(len(list_wPos) ))


    minPos = -10000
    for i in range(len(list_wPos)):
        for j in range(len(list_wPos) - 1):
            if list_wPos[j].x > list_wPos[j + 1].x:
                list_wPos[j], list_wPos[j + 1] = list_wPos[j+1], list_wPos[j]
                sortedArrayIndex[j], sortedArrayIndex[j+1] = sortedArrayIndex[j+1], sortedArrayIndex[j]

    for i in range(len(sortedArrayIndex)):
        index = sortedArrayIndex[i]
        mPointArray_vertPosSorted.append(mPointArray_vertPos[index])
        sideArraySorted.append(sideArray[index])
        mVectorArray_vertNormalsSorted.append(mVectorArray_vertNormals[index])
        mObj_vertsSorted.append(mObj_verts[index])
        mVector_vertNormalsSorted.append(mVector_vertNormals[index])
    
    # Step 3: Pack set of dictionary with sorted data
    vertexInfoArray["vertWPositions"] = mPointArray_vertPosSorted
    vertexInfoArray["vertSides"] = sideArraySorted
    vertexInfoArray["vertNormals"] = mVectorArray_vertNormalsSorted
    vertexInfoArray["vertMObjects"] = mObj_vertsSorted
    vertexInfoArray["vertNormals"] = mVector_vertNormalsSorted

    return vertexInfoArray

def FindSymmetricVertices(mDagPath_mesh, mObjectArray_vertObj, axis = 'x'):
    # mDagPath_mesh - dagpath of the mesh from which vertices are selected
    # 2nd parameter 
    #  either  mObjectArray_vertObj : Array of MObject of vertices
    #     or                        : List of index of vertices
    mPointArray_vertObjPos = OpenMaya.MPointArray()

    # Step 1 : Find positions of the vertex ids
    try:
        for i in range(mObjectArray_vertObj.length()):
            meshIt = OpenMaya.MItMeshVertex(mDagPath_mesh, mObjectArray_vertObj[i])
            mPointArray_vertObjPos.append(meshIt.position(OpenMaya.MSpace.kObject))
    except:
        listOfIndices = mObjectArray_vertObj
        for i in range(len(listOfIndices)):
            meshIt = OpenMaya.MItMeshVertex(mDagPath_mesh)
            meshIt.setIndex(listOfIndices[i],IntPrt(0))
            mPointArray_vertObjPos.append(meshIt.position(OpenMaya.MSpace.kObject))


    # Step 2 : Find closest Face Id of the mesh from each provided vertex
    # (We can not directly find closest vertex id so we find closest face id)

    mObjArray_vertPosSym = OpenMaya.MObjectArray()
    mFnMesh_mesh = OpenMaya.MFnMesh(mDagPath_mesh)
    vertIndex = []
    for i in range(0, mPointArray_vertObjPos.length()):
        mPoint_vertPos = mPointArray_vertObjPos[i]
        if axis.lower() == 'x':
            mPoint_vertPos.x *= - 1
        elif axis.lower() == 'y':
            mPoint_vertPos.z *= - 1
        elif axis.lower() == 'z':
            mPoint_vertPos.z *= - 1

        intP = OpenMaya.MScriptUtil()
        intP.createFromInt(0)
        intPtr_faceId = intP.asIntPtr()

        mPoint_closestPoint = OpenMaya.MPoint()
        mFnMesh_mesh.getClosestPoint(mPoint_vertPos, mPoint_closestPoint, OpenMaya.MSpace.kObject, intPtr_faceId)


        # Step 3 : From Face Id find closest point
        #      3a : find all the vertices making the face
        #      3b : find vertex of the face that is at the least distance from provided vertex
        
        mIntArray_faceVertIds = OpenMaya.MIntArray()
        mFnMesh_mesh.getPolygonVertices(OpenMaya.MScriptUtil().getInt(intPtr_faceId), mIntArray_faceVertIds)
        distance = 10000
        mObj_closestVert = OpenMaya.MObject()
        ind = 0
        for j in range(mIntArray_faceVertIds.length()):
            meshIt = OpenMaya.MItMeshVertex(mDagPath_mesh)
            meshIt.setIndex(mIntArray_faceVertIds[j],IntPrt(0))

            mPoint_tempPos = OpenMaya.MPoint()
            mPoint_tempPos = meshIt.position(OpenMaya.MSpace.kObject)
            if mPoint_tempPos.distanceTo(mPoint_closestPoint) < distance:
                mObj_closestVert = meshIt.currentItem()
                distance = mPoint_tempPos.distanceTo(mPoint_closestPoint)
                ind = mIntArray_faceVertIds[j]

        vertIndex.append(ind)
        mObjArray_vertPosSym.append(mObj_closestVert)
    vertIndex.reverse()
    return vertIndex, mObjArray_vertPosSym

def SelectVerts(mDagPath_mesh, vertIndices, select = True):
    mFnSingleIndComp_verts = OpenMaya.MFnSingleIndexedComponent()
    kMeshVert_component = mFnSingleIndComp_verts.create(OpenMaya.MFn.kMeshVertComponent)
    #map(mFnSingleIndComp_verts.addElement, vertIndices)
    for i in vertIndices:
        mFnSingleIndComp_verts.addElement(i)
        
    mSelList = OpenMaya.MSelectionList()
    mSelList.add(mDagPath_mesh, kMeshVert_component)

    mObjArray_verts = OpenMaya.MObjectArray()
    for i in range(mSelList.length()):
        mDagPath_mesh = OpenMaya.MDagPath()
        mObj_vert = OpenMaya.MObject()
        mObjArray_verts.append(mObj_vert)
        mSelList.getDagPath(i, mDagPath_mesh, mObj_vert)

    if select:
        OpenMaya.MGlobal.setActiveSelectionList(mSelList)
        
    return mObjArray_verts

def CreateCtrlCurve(name, radius, position, zOffset, meshDagPath = None, vertMObj = None, vertNormal = None):
    
    offsetVal = 3.0
    circleCtrl = cmds.circle(n = name,  r = radius, c = [position.x,
                                                         position.y,
                                                         position.z])[0]
    cmds.select(circleCtrl)
    circleCtrl = cmds.ls(sl=True, l=True)[0]
    circleCtrl = circleCtrl.replace("|","")

    # Step 1: Rotate 90 on X and Y then freeze transformation
    # to make desired angle of circle for rigging control

    mFnDagNode_ctrl, mDagPath_ctrl = ml.FindInScene(circleCtrl, searchScene = True)
    ml.MovePivot(mDagPath_ctrl, position)
    cmds.makeIdentity(circleCtrl, apply = True,t = True,r = True, s = False, n = False, pn = True)

    # OpenMaya.MGlobal.clearSelectionList ()
    # selList = OpenMaya.MSelectionList()
    # selList.add(meshDagPath, vertMObj)
    # OpenMaya.MGlobal.setActiveSelectionList(selList)

    # cmds.manipMoveContext("Move", e=True, mode=10)
    # initMode = cmds.manipMoveContext("Move", q=True, mode=True)
    # cmds.manipMoveContext("Move", e=True, mode=3)
    # rotation_along_normal = cmds.manipMoveContext("Move", q=True, orientAxes=True)
    # # if (rotation_along_normal[0] == 0 and
    # #     rotation_along_normal[1] == 0 and
    # #     rotation_along_normal[2] == 0):
    # #     rotation_along_normal = vertNormal
    # cmds.manipMoveContext("Move", e=True, mode=initMode)


    # mFnTrans_ctrlCurve = OpenMaya.MFnTransform(mDagPath_ctrl)
    # OpenMaya.MGlobal.clearSelectionList ()
    # selList = OpenMaya.MSelectionList()
    # selList.add(mDagPath_ctrl)
    # OpenMaya.MGlobal.setActiveSelectionList(selList)

    # cmds.manipPivot(o=[rotation_along_normal[0],
    #                    rotation_along_normal[1],
    #                    rotation_along_normal[2]])

    # cmds.manipMoveContext("Move", q=True, orientAxes=True)
    # cmds.manipMoveContext("Move", e=True, orientAxes=[rotation_along_normal[0],
    #                                                   rotation_along_normal[1],
    #                                                   rotation_along_normal[2]])


    # mEulerRot = OpenMaya.MEulerRotation( - rotation_along_normal[0],
    #                                      - rotation_along_normal[1],
    #                                      - rotation_along_normal[2],
    #                                      OpenMaya.MEulerRotation.kXYZ
    #                                     )
    # mFnTrans_ctrlCurve.setRotation(mEulerRot)
    # # cmds.makeIdentity(circleCtrl, apply = True,t = True,r = True, s = False, n = False, pn = True)
    # print(rotation_along_normal)

    # mEulerRot = OpenMaya.MEulerRotation( rotation_along_normal[0],
    #                                      rotation_along_normal[1],
    #                                      rotation_along_normal[2],
    #                                      OpenMaya.MEulerRotation.kXYZ
    #                                     )
    # mFnTrans_ctrlCurve.setRotation(mEulerRot)




    
    # Step 2: Create locator, place it a vertex position
    # which we will use to apply aim constraint
    mDagPath_loc, mObj_loc = ml.CreateNode("temp_loc", type=None, mObj_parent=None)
    ml.SetTranslation(mObj_loc, position.x, position.y, position.z, OpenMaya.MSpace.kWorld)

    ml.SetTranslation(mDagPath_ctrl.node(), 1, 1, 1, OpenMaya.MSpace.kWorld)
    OpenMaya.MGlobal.clearSelectionList ()
    selList = OpenMaya.MSelectionList()
    selList.add(mDagPath_loc)
    selList.add(mDagPath_ctrl)
    OpenMaya.MGlobal.setActiveSelectionList(selList)
    constraint = cmds.aimConstraint (mo = False, offset = [0,0,0], aimVector = [0,0,1], upVector = [0,1,0])
    ml.SetTranslation(mDagPath_ctrl.node(), zOffset[0], zOffset[1],zOffset[2], OpenMaya.MSpace.kWorld)
    cmds.delete(constraint)
    cmds.delete(mDagPath_loc.fullPathName())
    cmds.makeIdentity(circleCtrl, apply = True,t = True,r = True, s = False, n = False, pn = True)
    return mFnDagNode_ctrl, mDagPath_ctrl


    # cmds.makeIdentity(circleCtrl, apply = True,t = False,r = True, s = False, n = False, pn = True)

    #aimConstraint -offset 0 0 0 -weight 1 -aimVector 0 1 0 -upVector 0 1 0 -worldUpType "vector" -worldUpVector 0 1 0;

    # cmds.makeIdentity(circleCtrl, apply = True,t = False,r = True, s = False, n = False, pn = True)

    #ml.SetTranslation(mDagPath_loc.node(), position.x, position.y, position.z, OpenMaya.MSpace.kWorld)
    # Rotate circle ctrl along normal 
    
    # selList = OpenMaya.MSelectionList()
    # selList.add(meshDagPath, vertMObj)
    # OpenMaya.MGlobal.setActiveSelectionList(selList)
    # cmds.parentConstraint(mo = True)


    # mPlug = mFnDagNode_ctrl.findPlug("translateX")
    # mPlug.setDouble(mPoint_ctrlCurvePos.x)
    # mPlug = mFnDagNode_ctrl.findPlug("translateY")
    # mPlug.setDouble(mPoint_ctrlCurvePos.y)
    # mPlug = mFnDagNode_ctrl.findPlug("translateZ")
    # mPlug.setDouble(mPoint_ctrlCurvePos.z)

def DiamondCurve(val = 0.2, displayColor = 3):
    diamondCurve = cmds.curve(d=True, p= [(0,val,0),(-val,0,0),(0,-val,0),(val,0,0), (0,val,0)])
    cmds.setAttr(diamondCurve + ".overrideEnabled", True)
    cmds.setAttr(diamondCurve + ".overrideColor", displayColor)
    diamondCurve = diamondCurve.replace("|","")
    mFnDagNode_ctrl, mDagPath_ctrl = ml.FindInScene(diamondCurve)
    return mFnDagNode_ctrl, mDagPath_ctrl


def IntPrt(val):
    intP = OpenMaya.MScriptUtil()
    intP.createFromInt(val)
    return intP.asIntPtr()

def Int(intPtr):
    OpenMaya.MScriptUtil().getInt(intPt)


