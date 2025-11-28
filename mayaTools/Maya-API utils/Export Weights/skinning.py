#
import maya.OpenMaya as OpenMaya
import maya.OpenMayaAnim as OpenMayaAnim
import sys,os,json
import maya.cmds as cmds
from decimal import Decimal
import datetime

class Skinning():
    
    def skinIt(self,meshName,jointName):
        # this function is work in progress
        mFnDependNode = OpenMaya.MFnDependencyNode()
        mObj_skinCluster = mFnDependNode.create('skinCluster')
        mFnSkinCluster = OpenMayaAnim.MFnSkinCluster(mObj_skinCluster)
        
        mObj_clusterSet = skinCluster1Set
        
        mSel = OpenMaya.MSelectionList()
        mObj_mesh = OpenMaya.MObject()
        mObj_joint = OpenMaya.MObject()
        mDagPath_mesh = OpenMaya.MDagPath()
        
        mSel.add(meshName)
        mSel.add(jointName)
        
        mSel.getDagPath(0,mDagPath_mesh)
        mSel.getDependNode(0,mObj_mesh)
        mSel.getDependNode(1,mObj_joint)
        
        mDagPath_mesh.extendToShape()
        mFnDependNode_meshShape  = OpenMaya.MFnDependencyNode(mDagPath_mesh.node())
        mFnDependNode_joint = OpenMaya.MFnDependencyNode(mObj_joint)
        mFnDependNode_cluster = OpenMaya.MFnDependencyNode(mObj_skinCluster)
        mDGModifier = OpenMaya.MDGModifier()
        
        # connect
        # joint.worldMatrix[0] --> skinCluster.matrix[0]
        mPlug_joint_worldMatrix  = mFnDependNode_joint.findPlug("worldMatrix")
        mPlug_cluster_matrix  = mFnDependNode_cluster.findPlug("matrix")
        mDGModifier.connect( mPlug_joint_worldMatrix.elementByLogicalIndex(0) ,  mPlug_cluster_matrix.elementByLogicalIndex(0) )
        
        
        # joint.lockInfluenceWeights --> skinCluster.lockWeights[0]
        #mPlug_joint_lockInfluenceWeights = mFnDependNode_joint.findPlug("lockInfluenceWeights")
        #mPlug_cluster_lockWeights  = mFnDependNode_cluster.findPlug("lockWeights")
        #mDGModifier.connect( mPlug_joint_lockInfluenceWeights ,  mPlug_cluster_lockWeights.elementByLogicalIndex(0) )
        
        # joint.objectColorRGB --> skinCluster.influenceColor[0]
        mPlug_joint_objectColorRGB = mFnDependNode_joint.findPlug("objectColorRGB")
        mPlug_cluster_influenceColor  = mFnDependNode_cluster.findPlug("influenceColor")
        mDGModifier.connect( mPlug_joint_objectColorRGB ,  mPlug_cluster_influenceColor.elementByLogicalIndex(0) )
        mDGModifier.doIt()
        
        
        # skinCluster.outputGeometry[0] --> meshShape.inMesh
        mPlug_cluster_outputGeometry = mFnDependNode_cluster.findPlug("outputGeometry")
        mPlug_meshShape_inMesh = mFnDependNode_meshShape.findPlug("inMesh")
        try:
            mDGModifier = OpenMaya.MDGModifier()
            mPlugArray_connections = OpenMaya.MPlugArray()
            mPlug_meshShape_inMesh.connectedTo(mPlugArray_connections,True,True)
            mDGModifier.disconnect(mPlugArray_connections[0],mPlug_meshShape_inMesh )
            mDGModifier.doIt()
        except:
            pass
        mDGModifier = OpenMaya.MDGModifier()
        mDGModifier.connect( mPlug_cluster_outputGeometry.elementByLogicalIndex(0) ,  mPlug_meshShape_inMesh )
        
        mDGModifier.doIt()

        mItGeo = OpenMaya.MItGeometry(mDagPath_mesh.node())
        while not mItGeo.isDone():
            mFnDependNode_cluster.setWeights(mDagPath_mesh,mItGeo.currentItem(),1,1)
            mItGeo.next()
        
        
        
        
        
        
    def writeWeights(self,objName,directoryPath):
        '''
        objName  : Name of the object for which weights will be exported
        directoryPath : Directory where Json information files exist        
        '''
        #sys.stdout.write("In progress ...\n")
        #print "In progress ..."
        startTime = datetime.datetime.now()
        #strftime("%a, %d %b %Y, %H:%M:%S +0000", strptime(now))
        content = ""
        
        
        # Step 1 : Get DagPath of the Skinned-Mesh
        mSel = OpenMaya.MSelectionList()
        mObj_mesh = OpenMaya.MObject()
        mDagPath_mesh = OpenMaya.MDagPath()
        mSel.add(objName)
        mSel.getDagPath(0,mDagPath_mesh)
        mSel.getDependNode(0,mObj_mesh)
        
        
        # Step 2 : Get MObject of SkinCluster attached to Skinned-Mesh
        mFnMesh = OpenMaya.MFnMesh(mDagPath_mesh)
        mPlugArray = OpenMaya.MPlugArray()
        mFnMesh.getConnections(mPlugArray)
        
        mObj_shapeNode = OpenMaya.MObject()
        mObj_cluster = OpenMaya.MObject()
        
        for i in xrange(mPlugArray.length()):
            mPlugArray_temp = OpenMaya.MPlugArray()
            if mPlugArray[i].node().apiTypeStr() == "kMesh":    
                mObj_shapeNode = mPlugArray[i].node()
                mPlugArray[i].connectedTo(mPlugArray_temp,True,True)
                for j in xrange(mPlugArray_temp.length()):
                    if mPlugArray_temp[j].node().apiTypeStr() == "kSkinClusterFilter":
                        mObj_cluster = mPlugArray_temp[j].node()
                        break                            
        '''
        # Step 3 : Create File Handle
        if os.path.exists(directoryPath):
            fileHandle = open(directoryPath,"r")
            content = fileHandle.read()
            fileHandle.close()
        '''
        directoryPath = directoryPath.replace("\\","/")
        directoryPath = directoryPath.rstrip("/")
        directoryPath = directoryPath + "/"
        
        weightfile = directoryPath + objName + "_weight.json"
        objectSpace = directoryPath + objName + "_objectSpace.json"
        worldSpace = directoryPath + objName + "_worldSpace.json"
            
        fileHandle_weight = open(weightfile,"w")
        fileHandle_objectSpace = open(objectSpace,"w")        
        fileHandle_worldSpace = open(worldSpace,"w")
        
        content_weight = "{\""+objName+"\":{"
        content_objectSpace = "{\""+objName+"\":{"
        content_worldSpace = "{\""+objName+"\":{"

                    
                    
        # Step 4 : Get world-space positions of vertex
        mDagPath_mesh.extendToShape()
        mFnMesh = OpenMaya.MFnMesh(mDagPath_mesh)
        mPointArray_worldSpacePos = OpenMaya.MPointArray()
        mFnMesh.getPoints(mPointArray_worldSpacePos,OpenMaya.MSpace.kWorld)
        mDagPath_mesh.pop()
        
         
        
        # Step 4 : Get Weight value
        mFnSkinCluster = OpenMayaAnim.MFnSkinCluster(mObj_cluster)  
        mDoubleArray_weights = OpenMaya.MDoubleArray()
        
        util = OpenMaya.MScriptUtil( 0 )
        influenceCount = util.asUintPtr()
        mDagPathArray_influence = OpenMaya.MDagPathArray()
        mItGeo_mesh = OpenMaya.MItGeometry(mObj_mesh)
        #counter = 0
        
        influencingJoints = []
        while( not mItGeo_mesh.isDone()):
            mObj_vertex = mItGeo_mesh.currentItem()
            mObj_position = mItGeo_mesh.position()
            index = mItGeo_mesh.index()
            # dagPath of Skinned Object, MObject of each vertex, empty double array, unsigned integer value
            mFnSkinCluster.getWeights(mDagPath_mesh,mObj_vertex,mDoubleArray_weights,influenceCount)
            number_of_influence = mFnSkinCluster.influenceObjects(mDagPathArray_influence)
            
           
            content_weight += "\""+ str(mItGeo_mesh.index()) + "\":{"
            content_objectSpace += "\""+ str(mItGeo_mesh.index()) + "\":"
            content_worldSpace += "\""+ str(mItGeo_mesh.index()) + "\":"
            

            for index1 in xrange(number_of_influence):
                content_weight +=""
                if mDoubleArray_weights[index1]>0:
                    #print  mDoubleArray_weights[index1]
                    if index1>0 and not (content_weight[-1] == "{" ):
                        content_weight += str(",") 
                    content_weight += "\"" + mDagPathArray_influence[index1].partialPathName() + "\"" + ":" + str(round(mDoubleArray_weights[index1],5))
                    if not (mDagPathArray_influence[index1].partialPathName() in influencingJoints):
                        influencingJoints.append(mDagPathArray_influence[index1].partialPathName())

            content_objectSpace +=  "["+str(round(mObj_position.x,5))+","+str(round(mObj_position.y,5))+","+ str(round(mObj_position.z,5))+ "]"
            content_worldSpace  +=  "["+str(round(mPointArray_worldSpacePos[index].x,5))+","+str(round(mPointArray_worldSpacePos[index].y,5))+","+ str(round(mPointArray_worldSpacePos[index].z,5))+ "]"
            
            
            content_weight += "},"
            content_objectSpace += ","
            content_worldSpace += ","
                        
           
            mItGeo_mesh.next()
            
        content_weight = content_weight.rstrip(", ")
        content_objectSpace = content_objectSpace.rstrip(", ")
        content_worldSpace = content_worldSpace.rstrip(", ") 

        content_weight += ",\"" + "influenceJoints" + "\"" +":["  
        influenceObjectString = ""
        for item in xrange(len(influencingJoints)):
            influenceObjectString += "\"" + influencingJoints[item] + "\"" + ","
        
        
        content_weight +=    influenceObjectString.rstrip(",") + "]"

        mFnTransform = OpenMaya.MFnTransform(mDagPath_mesh)
        position = mFnTransform.getTranslation(OpenMaya.MSpace.kWorld)
        content_weight += ",\"" + "position" + "\"" +":["+ str(position[0])+","+str(position[1])+","+str(position[2])+"]"

        content_weight += "}}"
        content_objectSpace += "}}"
        content_worldSpace += "}}" 

        fileHandle_weight.write(content_weight)
        fileHandle_weight.close()
        fileHandle_objectSpace.write(content_objectSpace) 
        fileHandle_objectSpace.close()
        fileHandle_worldSpace.write(content_worldSpace)
        fileHandle_worldSpace.close()
        
        endTime = datetime.datetime.now()
        print "\n\nFinished in : " + str(endTime - startTime)

    def findClosestPointsInDatabase(self,jsonData,sourceMesh,targetMeshPoint,tolerance,transfer):
        '''
        This function finds one or more than one closest vertex-indices in the JSON file to the provided Point-position.        
        '''
        closestPointIndices = []
        closest = 10000000
        closestX=0
        closestY=0
        closestZ=0
        
        x = targetMeshPoint.x
        y = targetMeshPoint.y
        z = targetMeshPoint.z
        
        for index in xrange(len(jsonData[sourceMesh])):
            location = jsonData[sourceMesh][str(index)]              
            vertexX = float(location[0])
            vertexY = float(location[1])
            vertexZ = float(location[2])

            distance = (vertexX - x)**2 + (vertexY - y)**2 + (vertexZ - z)**2
            distance = round(distance, tolerance)
            
            if distance < closest :
                closest= distance
                closestPointIndices = [index]
            elif distance == closest:
                closestPointIndices.append(index)  
        return closestPointIndices


    
    def readAndApplyWeights(self,targetMesh,sourceMesh,directoryPath,transfer = "object",tolerance=2,echo=False):
        '''
        objName  : Name of the object for which weights will be exported
        directoryPath : Directory path where Json files exist.
        transfer : 
         1. "index"  : This option will transfer weights of vertices from source mesh to target mesh based on vertex-index number.
         
         2. "object" : This option will transfer weights based on Object-space position of vertices. 
                     There can be two situations when this option is used :
                     a. Same vertices : Number of vertices in target mesh and source mesh are the same.
                     b. Different vertices : Number of vertices in target mesh and source mesh are different.
                                             In this situation tool finds the closest vertex or vertices and
                                             transfer weights or averaged weights resp. 

         
        tolerance : The situations where number of vertices of source mesh and target mesh do not match, in those situations we find closest 
                    point or points to the target vertex. Tolerance: defines upto what decimal digits, distance between the vertices should be calculated.
                    eg. if one vertex is 4.1234 unit far from target vertex and another vertex is 4.1200 far. If we define tolerance as 2 both the vertices 
                    will be considered as closest else vertex one will be considered as closest.
                    
        echo = When echo is set to True : Outputs information on script editor
        '''
        
        
        startTime = datetime.datetime.now()
        sys.stderr.write("Starting ..")
        directoryPath = directoryPath.replace("\\","/")
        directoryPath = directoryPath.rstrip("/")
        directoryPath = directoryPath + "/"
        
        weightfile = directoryPath + sourceMesh + "_weight.json"
        content_weight = open(weightfile,"r").read()
        jsonData_weight = json.loads(content_weight)
        
                
        joints = ""
        try:
            joints = jsonData_weight[sourceMesh]['influenceJoints']
        except:
            return "Data for "+sourceMesh+ " not found."
        try:    
            cmds.select(joints)    
        except:
            return "Joints don't exist in the scene"
        try:
            cmds.select(targetMesh,add=True)
        except:
            return targetMesh + " does not exist"
    

        content = ""
        # Step 1 : Get DagPath of the Skinned-Mesh
        mSel = OpenMaya.MSelectionList()
        mObj_mesh = OpenMaya.MObject()
        mDagPath_mesh = OpenMaya.MDagPath()
        mSel.add(targetMesh)
        mSel.getDagPath(0,mDagPath_mesh)
        mSel.getDependNode(0,mObj_mesh)
        
        # Step 2 : Get MObject of SkinCluster attached to Skinned-Mesh
        # 1 way of doing it using OpenMaya.MPlugArray()
        '''
        mFnMesh = OpenMaya.MFnMesh(mDagPath_mesh)
        mPlugArray_allConnections = OpenMaya.MPlugArray()
        mPlugArray = OpenMaya.MPlugArray()
        mFnMesh.getConnections(mPlugArray)        
        for i in xrange(mPlugArray.length()):
            mPlugArray_allConnections.insert(mPlugArray[i],mPlugArray_allConnections.length())
        mObj_shapeNode = OpenMaya.MObject()
        mObj_cluster = OpenMaya.MObject()
        skinClusterFound = False

        while(mPlugArray_allConnections.length()):
            # To force the limit so that while does not go into a infinite loop.
            if mPlugArray_allConnections.length()>10000:
                break
                
            mScriptUtil = OpenMaya.MScriptUtil(0)
            unsignedInt_index= mScriptUtil.asUint()
            mPlug = mPlugArray_allConnections[0]
            if mPlug.node().apiTypeStr() == "kSkinClusterFilter":
                print "Cluster: "+ mPlug.name().split(".")[0] + " - Mesh  : " +mDagPath_mesh.fullPathName() 
                mObj_cluster = mPlug.node()
                skinClusterFound = True
                break
            else:   
                try:             
                    print mPlugArray_allConnections.remove(unsignedInt_index)            
                    mPlug.connectedTo(mPlugArray,True,True)
                    for i in xrange(mPlugArray.length()):
                        print mPlugArray[i].name()
                        mPlugArray_allConnections.insert(mPlugArray[i],mPlugArray_allConnections.length())
                except:
                    break  
        ''' 
                
                
                
        # Another way of doing it using python array
        '''
        The reason I am using python array instead of MPlugArray because :
            1. I can check :- if "element" not in pythonArray: 
               which is not possible for  OpenMaya.MPlugArray()
               
            2. I can do : pythonArray.remove("element")
               which is not possible for OpenMaya.MPlugArray() [ OpenMaya.MPlugArray(Uint) ]
        
        mFnMesh = OpenMaya.MFnMesh(mDagPath_mesh)
        allConnections = []
        nodeNames = []
        mPlugArray = OpenMaya.MPlugArray()
        mFnMesh.getConnections(mPlugArray)        
        for i in xrange(mPlugArray.length()):
            nodeName = OpenMaya.MFnDependencyNode(mPlugArray[i].node()).name()
            if not (nodeName in nodeNames):
                allConnections.append(mPlugArray[i])
                nodeNames.append(nodeName)


        mObj_shapeNode = OpenMaya.MObject()
        mObj_cluster = OpenMaya.MObject()
        skinClusterFound = False                
        while(len(allConnections)):
            print len(allConnections)
            mPlug = allConnections.pop(0)
            print OpenMaya.MFnDependencyNode(mPlug.node()).name()
            if mPlug.node().apiTypeStr() == "kSkinClusterFilter":
                print "Cluster: "+ mPlug.name().split(".")[0] + " - Mesh  : " +mDagPath_mesh.fullPathName() 
                mObj_cluster = mPlug.node()
                skinClusterFound = True
                break
            else:            
                #print allConnections.remove(mPlug) 
                mPlug.connectedTo(mPlugArray,True,True)
                for i in xrange(mPlugArray.length()):
                    nodeName = OpenMaya.MFnDependencyNode(mPlugArray[i].node()).name()
                    if not (nodeName in nodeNames):
                        allConnections.append(mPlugArray[i])
                        nodeNames.append(nodeName)
        '''
        
        # Third way of doing it using Dependency Graph Iterator.
        mFnMesh = OpenMaya.MFnMesh(mDagPath_mesh)
        mObj_cluster = OpenMaya.MObject()
        skinClusterFound = False         
        mPlugArray = OpenMaya.MPlugArray()
        mFnMesh.getConnections(mPlugArray)        
        for i in xrange(mPlugArray.length()):
                mItDG = OpenMaya.MItDependencyGraph(mPlugArray[i].node(),OpenMaya.MItDependencyGraph.kDownstream,OpenMaya.MItDependencyGraph.kPlugLevel )
                while not (mItDG.isDone()):
                    if mItDG.currentItem().apiTypeStr() == "kSkinClusterFilter":
                        if echo:
                            print "Cluster: "+ OpenMaya.MFnDependencyNode(mItDG.currentItem()).name()  + " - Mesh  : " +mDagPath_mesh.fullPathName() 
                        mObj_cluster = mItDG.currentItem()
                        skinClusterFound = True
                        break
                    #print OpenMaya.MFnDependencyNode(mItDG.currentItem()).name()    
                    mItDG.next()
                if skinClusterFound:
                    break         
        
            
        if skinClusterFound == False:
            # Create SkinCluster
            print "Mesh not attached to joints"
            return "Mesh not attached to joints"
            #OpenMayaAnim.MFnSkinCluster.create()
                        
    
        # Step 4 : Get Weight value
        mFnSkinCluster = OpenMayaAnim.MFnSkinCluster(mObj_cluster)
        mDagPathArray_joints = OpenMaya.MDagPathArray()
        mFnSkinCluster.influenceObjects(mDagPathArray_joints)
        targetMesh_joints = []
        for i in xrange(mDagPathArray_joints.length()):
            targetMesh_joints.append(mDagPathArray_joints[i].partialPathName())
        
        util1 = OpenMaya.MScriptUtil( 0 )
        influenceCount = util1.asUintPtr()
        
        # -- creating an array based on number of joints
        #   eg. if there are 3 joints : array will be [0,1,2]
                       
        influenceIndices = OpenMaya.MIntArray()
        for index in xrange(len(targetMesh_joints)):
            influenceIndices.insert(index,index)
        
        mItGeo_mesh = OpenMaya.MItGeometry(mObj_mesh)

        if transfer=="index":  
            print "Vertex Index Transfer"        
            while( not mItGeo_mesh.isDone()):
                mObj_vertex = mItGeo_mesh.currentItem()
                index = mItGeo_mesh.index()
                try:
                    mFloatArray_weights_old = OpenMaya.MFloatArray()
                    mFloatArray_weights_new = OpenMaya.MFloatArray()
                    for index2 in xrange(len(targetMesh_joints)):
                        try:
                            mFloatArray_weights_new.insert(jsonData_weight[sourceMesh][str(index)][targetMesh_joints[index2]],index2)
                        except:
                            mFloatArray_weights_new.insert(0,index2)
                    
                    #get old weights
                    mFnSkinCluster.getWeights(mDagPath_mesh,mObj_vertex,mFloatArray_weights_old,influenceCount)
                    # apply weights from file
                    mFnSkinCluster.setWeights(mDagPath_mesh,mObj_vertex,influenceIndices,mFloatArray_weights_new,False,mFloatArray_weights_old) 
                except:
                    for i in  sys.exc_info():
                        print i
                    return        
                mItGeo_mesh.next()
            print "Done"
            
        if transfer == "object":
            print "Object Space Transfer"  
            objectSpace = directoryPath + sourceMesh + "_objectSpace.json"
            content_objectSpace = open(objectSpace,"r").read()
            jsonData_objectSpace = json.loads(content_objectSpace)            
                      
            while( not mItGeo_mesh.isDone()):
                matchingVertex = -1
                objectSpaceMatched = False
                mObj_vertex = mItGeo_mesh.currentItem()
                position = mItGeo_mesh.position()          
                matchingVertex = -1
                for index in xrange(0,len(jsonData_objectSpace[sourceMesh])):                    
                    worldSpaceTranslation = jsonData_objectSpace[sourceMesh][str(index)]
                    x = float(worldSpaceTranslation[0])
                    y = float(worldSpaceTranslation[1])
                    z = float(worldSpaceTranslation[2])
                    # If object-space matched for a vertex -> then transfer weight
                    if (round(position.x,tolerance) == round(x,tolerance)) and (round(position.y,tolerance) ==round(y,tolerance)) and (round(position.z,tolerance) == round(z,tolerance)):
                        objectSpaceMatched = True
                        matchingVertex = index
                        break
                
                if objectSpaceMatched==True:  
                    if echo:                       
                        print "Matched : " + str(mItGeo_mesh.index()) + " : " + str(matchingVertex)
                    try:
                        mFloatArray_weights_old = OpenMaya.MFloatArray()
                        mFloatArray_weights_new = OpenMaya.MFloatArray()
                        for index2 in xrange(len(targetMesh_joints)):
                            try:
                                mFloatArray_weights_new.insert(jsonData_weight[sourceMesh][str(matchingVertex)][targetMesh_joints[index2]],index2)
                            except:
                                mFloatArray_weights_new.insert(0,index2)
                        #get old weights
                        mFnSkinCluster.getWeights(mDagPath_mesh,mObj_vertex,mFloatArray_weights_old,influenceCount)
                        # apply weights from file                       
                        mFnSkinCluster.setWeights(mDagPath_mesh,mObj_vertex,influenceIndices,mFloatArray_weights_new,False,mFloatArray_weights_old) 
                    except:
                        for i in  sys.exc_info():
                            print i
                        return
                
                # If world-space does not match for a vertex -> then find closes vertex or vertices                            
                else:
                    closePoints = self.findClosestPointsInDatabase(jsonData_objectSpace,sourceMesh,position,tolerance,transfer)
                    if echo:  
                        print "Closest : "+ str(mItGeo_mesh.index()) + " : " + str(closePoints)
                    # If there is only one closest point : set the weight of that closest point 
                    if len(closePoints)==1 :
                        try:
                            mFloatArray_weights_old = OpenMaya.MFloatArray()
                            mFloatArray_weights_new = OpenMaya.MFloatArray()
                            for index2 in xrange(len(targetMesh_joints)):
                                try:
                                    mFloatArray_weights_new.insert(jsonData_weight[sourceMesh][str(closePoints[0])][targetMesh_joints[index2]],index2)
                                except:
                                    mFloatArray_weights_new.insert(0,index2)
                            #get old weights
                            mFnSkinCluster.getWeights(mDagPath_mesh,mObj_vertex,mFloatArray_weights_old,influenceCount)
                            # apply weights from file               
                            mFnSkinCluster.setWeights(mDagPath_mesh,mObj_vertex,influenceIndices,mFloatArray_weights_new,False,mFloatArray_weights_old) 
                        except:
                            for i in  sys.exc_info():
                                print i
                            return
                    elif len(closePoints)>1 : 
                        try:
                            mFloatArray_weights_old = OpenMaya.MFloatArray()
                            mFloatArray_weights_new = OpenMaya.MFloatArray()
                            for index2 in xrange(len(targetMesh_joints)):
                                try:
                                    # take the average weight of all the closest points
                                    averageWeightofClosestPoints = 0
                                    for index3 in xrange(len(closePoints)):
                                        averageWeightofClosestPoints += jsonData_weight[sourceMesh][str(closePoints[0])][targetMesh_joints[index2]]
                                    averageWeightofClosestPoints = averageWeightofClosestPoints/len(closePoints) 
                                    #print averageWeightofClosestPoints
                                    
                                    mFloatArray_weights_new.insert(averageWeightofClosestPoints,index2)
                                except:
                                    mFloatArray_weights_new.insert(0,index2)
                            #get old weights
                            mFnSkinCluster.getWeights(mDagPath_mesh,mObj_vertex,mFloatArray_weights_old,influenceCount)
                            # apply weights from file                       
                            mFnSkinCluster.setWeights(mDagPath_mesh,mObj_vertex,influenceIndices,mFloatArray_weights_new,False,mFloatArray_weights_old) 
                        except:
                            for i in  sys.exc_info():
                                print i
                            return
                mItGeo_mesh.next()    
            

        # Transfer weight based on world-space positions of the Vertices.
        if transfer == "world":
            print "World Space Transfer"
            worldSpace = directoryPath + sourceMesh + "_worldSpace.json"               
            content_worldSpace = open(worldSpace,"r").read()
            jsonData_worldSpace = json.loads(content_worldSpace)
        
        
            mDagPath_mesh.extendToShape()
            mFnMesh = OpenMaya.MFnMesh(mDagPath_mesh)
            mPointArray_worldSpacePos = OpenMaya.MPointArray()
            mFnMesh.getPoints(mPointArray_worldSpacePos,OpenMaya.MSpace.kWorld)
            mDagPath_mesh.pop()
                      
            while( not mItGeo_mesh.isDone()):
                matchingVertex = -1
                worldSpaceMatched = False
                mObj_vertex = mItGeo_mesh.currentItem()
                #position = mItGeo_mesh.position()    
                position = mPointArray_worldSpacePos[mItGeo_mesh.index()]          
                matchingVertex = -1
                for index in xrange(0,len(jsonData_worldSpace[sourceMesh])):                    
                    worldSpaceTranslation = jsonData_worldSpace[sourceMesh][str(index)]
                    x = float(worldSpaceTranslation[0])
                    y = float(worldSpaceTranslation[1])
                    z = float(worldSpaceTranslation[2])
                    # If world-space matched for a vertex -> then transfer weight
                    if (round(position.x,tolerance) == round(x,tolerance)) and (round(position.y,tolerance) ==round(y,tolerance)) and (round(position.z,tolerance) == round(z,tolerance)):
                        worldSpaceMatched = True
                        matchingVertex = index
                        break
                
                if worldSpaceMatched==True:  
                    if echo:                         
                        print "Matched : " + str(mItGeo_mesh.index()) + " : " + str(matchingVertex)
                    try:
                        mFloatArray_weights_old = OpenMaya.MFloatArray()
                        mFloatArray_weights_new = OpenMaya.MFloatArray()
                        for index2 in xrange(len(targetMesh_joints)):
                            try:
                                mFloatArray_weights_new.insert(jsonData_weight[sourceMesh][str(matchingVertex)][targetMesh_joints[index2]],index2)
                            except:
                                mFloatArray_weights_new.insert(0,index2)
                        #get old weights
                        mFnSkinCluster.getWeights(mDagPath_mesh,mObj_vertex,mFloatArray_weights_old,influenceCount)
                        # apply weights from file                       
                        mFnSkinCluster.setWeights(mDagPath_mesh,mObj_vertex,influenceIndices,mFloatArray_weights_new,False,mFloatArray_weights_old) 
                    except:
                        for i in  sys.exc_info():
                            print i
                        return
                
                # If world-space does not match for a vertex -> then find closes vertex or vertices                            
                else:
                    closePoints = self.findClosestPointsInDatabase(jsonData_worldSpace,sourceMesh,position,tolerance,transfer)
                    if echo:  
                        print "Closest Points : "+ str(closePoints)
                    # If there is only one closest point : set the weight of that closest point 
                    if len(closePoints)==1 :
                        try:
                            mFloatArray_weights_old = OpenMaya.MFloatArray()
                            mFloatArray_weights_new = OpenMaya.MFloatArray()
                            for index2 in xrange(len(targetMesh_joints)):
                                try:
                                    mFloatArray_weights_new.insert(jsonData_weight[sourceMesh][str(closePoints[0])][targetMesh_joints[index2]],index2)
                                except:
                                    mFloatArray_weights_new.insert(0,index2)
                            #get old weights
                            mFnSkinCluster.getWeights(mDagPath_mesh,mObj_vertex,mFloatArray_weights_old,influenceCount)
                            # apply weights from file               
                            mFnSkinCluster.setWeights(mDagPath_mesh,mObj_vertex,influenceIndices,mFloatArray_weights_new,False,mFloatArray_weights_old) 
                        except:
                            for i in  sys.exc_info():
                                print i
                            return
                    elif len(closePoints)>1 : 
                        try:
                            mFloatArray_weights_old = OpenMaya.MFloatArray()
                            mFloatArray_weights_new = OpenMaya.MFloatArray()
                            for index2 in xrange(len(targetMesh_joints)):
                                try:
                                    # take the average weight of all the closest points
                                    averageWeightofClosestPoints = 0
                                    for index3 in xrange(len(closePoints)):
                                        averageWeightofClosestPoints += jsonData_weight[sourceMesh][str(closePoints[0])][targetMesh_joints[index2]]
                                    averageWeightofClosestPoints = averageWeightofClosestPoints/len(closePoints) 
                                    #print averageWeightofClosestPoints
                                    
                                    mFloatArray_weights_new.insert(averageWeightofClosestPoints,index2)
                                except:
                                    mFloatArray_weights_new.insert(0,index2)
                            #get old weights
                            mFnSkinCluster.getWeights(mDagPath_mesh,mObj_vertex,mFloatArray_weights_old,influenceCount)
                            # apply weights from file                       
                            mFnSkinCluster.setWeights(mDagPath_mesh,mObj_vertex,influenceIndices,mFloatArray_weights_new,False,mFloatArray_weights_old) 
                        except:
                            for i in  sys.exc_info():
                                print i
                            return
                mItGeo_mesh.next()
        endTime = datetime.datetime.now()
        print "\n\nFinished in : " + str(endTime - startTime)

'''
import sys
sys.path.append(r'D:\DropBox\ZbrushFile\TransferMap\Utilities\Export Weights')
import skinning
reload(skinning)
s = skinning.Skinning()

s.writeWeights("source1","D:/weightTest")
s.readAndApplyWeights(targetMesh="objectTarget",sourceMesh="source1",directoryPath="D:/weightTest",transfer = "object",echo=True)
s.readAndApplyWeights(targetMesh="worldTarget",sourceMesh="source1",directoryPath="D:/weightTest",transfer="world",echo=True)

'''