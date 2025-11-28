import maya.OpenMaya as OpenMaya
import maya.OpenMayaUI as OpenMayaUI
import maya.cmds as cmds
from maya.mel import eval as melEval
import os,sys,shutil,re,subprocess
from PySide import QtGui, QtCore
from PySide.QtUiTools import QUiLoader

import pysideuic
import xml.etree.ElementTree as xml
from cStringIO import StringIO
from shiboken import wrapInstance




import math
import pdb
toolName = "starPG"
userprofile = os.environ['USERPROFILE']
materialPath = userprofile + "\\sdr20\\mdisney\\living_mobile\\iphone\\sdr\\tests\\sdrtestapp\\ressrc\\materials\\"

     

def getMayaWindow():
  # Get the maya main window as a QtGui.QMainWindow instance
  ptr_window = OpenMayaUI.MQtUtil.mainWindow()
  return wrapInstance(long(ptr_window), QtGui.QMainWindow)

print getMayaWindow()
SCRIPT_DIRECTORY = os.path.dirname(os.path.abspath(__file__))

#Reference : https://github.com/lunaryorn/snippets/blob/master/qt4/designer/pyside_dynamic.py
class UiLoader(QUiLoader):
    def __init__(self, baseinstance):
        QUiLoader.__init__(self, baseinstance)
        self.baseinstance = baseinstance
        

    def createWidget(self, class_name, parent=None, name=''):
        if parent is None and self.baseinstance:
            # supposed to create the top-level widget, return the base instance instead
            return self.baseinstance
        else:
            # create a new widget for child widgets
            widget = QUiLoader.createWidget(self, class_name, parent, name)
            if self.baseinstance:
                # set an attribute for the new child widget on the base
                # instance, just like PyQt4.uic.loadUi does.
                cmds.setAttr(self.baseinstance, name, widget)
            return widget



class starPG():
    def __init__(self):
        print "StarPG initialized" 
    def setPerspectiveCamera(self):       
        # Based on the resolution of ipad2
        # Resolution : 1024 x 768
        # Pixels per inch : 132
        
        resolution = [1024,768]
        ppi = 132.0
        ppcm = ppi/2.54
                
        #(1024/float(ppcm))*float(2.54)
        
        # Step 1 : Create Camera
        cameraNode = ''
        try:
            cameraNode = cmds.camera(name="gameCamera")
        except:
            cameraNode = cmds.ls(["gameCamera","gameCameraShape"])
        plane = cmds.polyPlane(w=resolution[0]/float(ppcm),h=resolution[1]/float(ppcm),ax=[0,0,1])
        
        # Step 2 : Set resolution
        cmds.setAttr("defaultResolution.width", resolution[0])
        cmds.setAttr("defaultResolution.height", resolution[1])
        
        # Step 3 : Set pixels per inch
        
        cmds.setAttr("defaultResolution.dotsPerInch",ppi)
        cmds.setAttr("defaultResolution.deviceAspectRatio", (resolution[0] / float(resolution[1])))
        
        # Step 4 : Move the camera
        aov_degrees = 75
        aov_radian = (math.pi/180) * aov_degrees 
        height_in_pixels = resolution[0]
        distance_in_pixels = resolution[0]/(2 * math.tan(aov_radian/2))
        distance_in_inch = distance_in_pixels/float(ppi)
        distance_in_cm = distance_in_inch*2.54
        
        # Step 4 : Set angle of view
        aov = 75
        # aov = focalLength formula??
        cmds.setAttr(cameraNode[1]+".focalLength",23.458)
        
        # Step 6 : Move the camera 
        cmds.setAttr(cameraNode[0]+".translateZ",distance_in_cm)
    
        # Step 7 : Lock Attributes
        cmds.setAttr( cameraNode[0]+".tx",lock=True )
        cmds.setAttr( cameraNode[0]+".ty",lock=True )
        cmds.setAttr( cameraNode[0]+".tz",lock=True )
        cmds.setAttr( cameraNode[0]+".rx",lock=True )
        cmds.setAttr( cameraNode[0]+".ry",lock=True )
        cmds.setAttr( cameraNode[0]+".rz",lock=True )
        cmds.setAttr( cameraNode[0]+".sx",lock=True )
        cmds.setAttr( cameraNode[0]+".sy",lock=True )
        cmds.setAttr( cameraNode[0]+".sz",lock=True )


    def getShaderMatTexConnected(self,meshName):
        """
        This function reads the passed meshName and returns the shaders and materials connected respectively.
            
        """  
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

    def duplicateShaderAndAssign(self,material,textureFile,mesh):
        # 1. create duplicate material
        duplicateMaterial = cmds.duplicate(material,name=material+"_material")[0]
        try:
            cmds.connectAttr(textureFile+".outTransparency",duplicateMaterial+".transparency")
        except:
            print "could not connect" + textureFile+".outTransparency" + " to " + duplicateMaterial+".transparency"
        try:
            cmds.select(mesh)
        except:
            return "could not find mesh"
        try:
            # 2. create an empty shaderGroup and attach it with material
            OpenMaya.MGlobal.executeCommand("sets -renderable true -noSurfaceShader true -empty -name "+duplicateMaterial+"SG"+";")
            OpenMaya.MGlobal.executeCommand("connectAttr -f "+duplicateMaterial+".outColor "+duplicateMaterial+"SG"+".surfaceShader;")
 
            # 4. assign shader group to mesh
            cmds.select(mesh)
            OpenMaya.MGlobal.executeCommand("sets -e -forceElement "+duplicateMaterial+"SG;")
            
        except:
            print sys.exc_info()
            return "could not assign shader : "+ duplicateMaterial+" shader to mesh : "+ mesh
        return 0



    def divideGroupAndSetShader(self):
        """
        This function groups every mesh inside the provided groupName and it assings a duplicate copy of shader to each mesh separately.
        eg :
           group
            |
            --- mesh 1    ----> shader0 --> texture0
            --- mesh 2    ----> shader0 --> texture0
            
        Result : 
          group
          mesh1 ---> shader1 ---> texture0
          mesh2 ---> shader2 ---> texture0
        
        """
        
        mSel = OpenMaya.MSelectionList()
        OpenMaya.MGlobal.getActiveSelectionList(mSel)
        mObjParent = OpenMaya.MObject()
        mDagPath = OpenMaya.MDagPath()
        if not mSel.length()>=1:  
            return "Please select a group"

        # Step 1 : Split meshes inside group into separate groups
        mSel.getDagPath(0,mDagPath)
        mSel.getDependNode(0,mObjParent)
        mItDag = OpenMaya.MItDag(OpenMaya.MItDag.kDepthFirst,OpenMaya.MFn.kTransform)
        mItDag.reset(mDagPath)
        mItDag.next()
        mDagPath.pop()
        # 1a: find parent of group which is grand the parent of the mesh
        mObj_grandParent= mDagPath.node()
        mFnDependNode = OpenMaya.MFnDependencyNode()
        mFnDependNode.setObject(mItDag.currentItem())
        #pdb.set_trace()
        shaderGroup, material,textureFile,path = self.getShaderMatTexConnected(mFnDependNode.name())
        print "Mesh      : " + mFnDependNode.name()
        print "Material  : " + material[0]
        print "Shader Gr : " + shaderGroup[0]
        print "textureFil: " + textureFile[0]
        print "path      : " + path[0]
        while(not mItDag.isDone()):
            mObj = mItDag.currentItem()
            mFnDependNode.setObject(mObj)
            if not (mObj.apiTypeStr() == "kMesh"):
                # 1b: create an empty group
                mObj_groupNode = self.createEmptyNode(mFnDependNode.name(),parentNode=mObj_grandParent)
                # 1c: set mesh as child of newly created group
                self.setChild(mObj_groupNode,mObj)
                mDagPath = OpenMaya.MDagPath()
                OpenMaya.MFnDagNode(mObj).getPath(mDagPath)
                mDagPath.extendToShape()
                mFnDependNode.setObject(mDagPath.node())
                print self.duplicateShaderAndAssign(material[0],textureFile[0],mDagPath.fullPathName())
                print "_____________________________________________________________"
            mItDag.next()



    def createEmptyNode(self,name,parentNode=None):
        mFnDagNode = OpenMaya.MFnDagNode()
        try:
            if parentNode:
                return mFnDagNode.create(OpenMaya.MTypeId(1481003597),name,parentNode)
            else:
                return mFnDagNode.create(OpenMaya.MTypeId(1481003597),name)
        except:
            print sys.exc_info()
            return "error"

    def setChild(self,mObj_parent,mObj_child):
        """
        This function set the parent child relationship in the scene graph/DAG
        setChild ( MObject parent, MObject child)
        """
        mFnDagNode_parent = OpenMaya.MFnDagNode(mObj_parent)
        mFnDagNode_child = OpenMaya.MFnDagNode(mObj_child)
        
        mDagPath_child = OpenMaya.MDagPath()
        mFnDagNode_child.getPath(mDagPath_child)
        print "Child:"+mFnDagNode_child.name()
        
        
        mFnTransform = OpenMaya.MFnTransform(mDagPath_child)
        translation = mFnTransform.getTranslation(OpenMaya.MSpace.kWorld )
        
        rotation = OpenMaya.MQuaternion()
        mFnTransform.getRotation(rotation,OpenMaya.MSpace.kWorld )
        
        scaleUtil = OpenMaya.MScriptUtil()
        scaleUtil.createFromDouble( 0.0, 0.0, 0.0 );
        scalePtr = scaleUtil.asDoublePtr()
        mFnTransform.getScale(scalePtr)
        # Set child
        try:
            mFnDagNode_parent.addChild(mObj_child)
        except:
            return "could not parent"
        mFnDagNode_child = OpenMaya.MFnDagNode(mObj_child)
        mFnDagNode_child.getPath(mDagPath_child)
        mFnTransform = OpenMaya.MFnTransform(mDagPath_child)
        mFnTransform.setTranslation(translation,OpenMaya.MSpace.kWorld )
        mFnTransform.setRotation(rotation,OpenMaya.MSpace.kWorld )
        mFnTransform.setScale(scalePtr )    
        return 0

    def divideAndSetShader(self):
        object = "Trunks"
        mSel = OpenMaya.MSelectionList()
        mObjParent = OpenMaya.MObject()
        mDagPath = OpenMaya.MDagPath()
        
        mSel.add(object)
        mSel.getDagPath(0,mDagPath)
        mSel.getDependNode(0,mObjParent)
        mItDag = OpenMaya.MItDag(OpenMaya.MItDag.kDepthFirst,OpenMaya.MFn.kTransform)
        mItDag.reset(mDagPath)
        mItDag.next()
        mDagPath.pop()
        mObj_grandParent= mDagPath.node()
        mFnDependNode = OpenMaya.MFnDependencyNode()
        #pdb.set_trace()
        while(not mItDag.isDone()):
            mObj = mItDag.currentItem()
            mFnDependNode.setObject(mObj)
            if not(mObj.apiTypeStr() == "kMesh"):
                mObj_groupNode = self.createEmptyNode(mFnDependNode.name(),parentNode=mObj_grandParent)
                self.setChild(mObj_groupNode,mObj)
            mItDag.next()

    def findSceneElements(self):
        mIt = OpenMaya.MItDag(OpenMaya.MItDag.kDepthFirst)
        sceneElements_mObj = []
        while(not mIt.isDone()):
            if mIt.depth()==1:
                mObj = mIt.currentItem()
                mDependNode = OpenMaya.MFnDependencyNode(mObj)
                try:
                    mDependNode.findPlug("SDR_type")
                    mIt.reset(mObj)
                    while(not mIt.isDone()):
                        if mIt.depth()==1:
                            mObj = mIt.currentItem()
                            #print OpenMaya.MFnDagNode(mObj).typeId().id()
                            mDependNode = OpenMaya.MFnDependencyNode(mObj)
                            #print mObj.apiTypeStr()
                            
                            mDagPath = OpenMaya.MDagPath()                        
                            mFnDagNode = OpenMaya.MFnDagNode(mObj)
                            mFnDagNode.getPath(mDagPath)
                            # if current node has shape node inside it
                            # then it not group
                            # ( group node and transform node are both transform node)
                            try:
                                mDagPath.extendToShape()
                                mFnDagNode.setObject(mDagPath)
                                #print mFnDagNode.typeId().id()
                            except:
                                sceneElements_mObj.append(mObj)
                                #print mDependNode.name()
                        mIt.next()
                except:
                    pass
            mIt.next()
        return sceneElements_mObj

    def findAllSceneElements(self):
        '''
        This function returns and array of mObjects of all the elements inside scene and 
        the mObject of scene as a last element of array itself
        '''
        mIt = OpenMaya.MItDag(OpenMaya.MItDag.kDepthFirst)
        sceneElements_mObj = []
        scene_mObj = OpenMaya.MObject()
        while(not mIt.isDone()):
            if mIt.depth()==1:
                mObj = mIt.currentItem()
                mDependNode = OpenMaya.MFnDependencyNode(mObj)
                try:
                    mDependNode.findPlug("SDR_type")
                    scene_mObj = mObj
                    mIt.reset(mObj)
                    while(not mIt.isDone()):
                        if mIt.depth()==1:
                            mObj = mIt.currentItem()
                            mDependNode = OpenMaya.MFnDependencyNode(mObj)
                            mDagPath = OpenMaya.MDagPath()                        
                            mFnDagNode = OpenMaya.MFnDagNode(mObj)
                            mFnDagNode.getPath(mDagPath)
                            sceneElements_mObj.append(mObj)
                        mIt.next()
                except:
                    pass
            mIt.next()
        sceneElements_mObj.append(scene_mObj)
        return sceneElements_mObj
    
    
    # Sort Scene Groups 
    
    def getMeshBoundingBox(self,mDagPath,MeshScale=1):
        #def getMeshBoundingBox(self, mObj,pBoundingBoxScale):
        # Calculate a bounding box around the mesh's vertices.
    
        # Create the bounding box object we will populate with the points of the mesh.
        boundingBox = OpenMaya.MBoundingBox()
        meshFn = OpenMaya.MFnMesh(mDagPath)
        pointArray = OpenMaya.MPointArray()
        # Get the points of the mesh in its local coordinate space.
        meshFn.getPoints( pointArray, OpenMaya.MSpace.kWorld )
    
        for i in range( 0, pointArray.length() ):
            point = pointArray[i]
            boundingBox.expand( point )
        # Expand the bounding box according to the scaling factor.
        #newMinPoint = boundingBox.min() * MeshScale
        #newMaxPoint = boundingBox.max() * MeshScale
        #boundingBox.expand( newMinPoint )
        #boundingBox.expand( newMaxPoint )
        return boundingBox
       
    def getGroupBoundingBox(self,sceneElements_mObj,sorted=1,createBBCurve=0):
        '''
        This function finds out the bounding box of a group of mesh/meshes
        sceneElements_mObj: it is an array of mObjects of the groups of which we want to find out the BB.
        sorted: if sorted is 1, then boundingBox objects are sorted based on z axis 
        createBBCurve: if createBBCurve is 1, then curve showing bounding box is created in the scene.
        '''
        mObjAndmBB_array = []
        for i in xrange(len(sceneElements_mObj)):
            meshesInsideGroup = []
            groupBB = OpenMaya.MBoundingBox()
            mIt = OpenMaya.MItDag(OpenMaya.MItDag.kDepthFirst)
            mIt.reset(sceneElements_mObj[i])
            mDagPath_mesh = OpenMaya.MDagPath()
            while(not mIt.isDone()):
                mObj = mIt.currentItem()
                #print OpenMaya.MFnDependencyNode(mObj).name()
                if mObj.apiTypeStr()=="kMesh":            
                    OpenMaya.MFnDagNode(mObj).getPath(mDagPath_mesh)
                    meshesInsideGroup.append(mDagPath_mesh)
                mIt.next()
            # 3. Calculate bounding box of each mesh inside group
            #    and based on each bounding box create a bounding box for group
            for j in xrange(len(meshesInsideGroup)):
                groupBB = OpenMaya.MBoundingBox()
                groupBB = self.getMeshBoundingBox(meshesInsideGroup[j])
                '''
                # pop : to come back to transform node from shape node
                mDagPath_mesh.pop()
                mFnTransform_mesh = OpenMaya.MFnTransform(meshesInsideGroup[j])
                
                mScriptUtil = OpenMaya.MScriptUtil()
                mScriptUtil.createFromDouble(0.0,0.0,0.0)
                mDouble = mScriptUtil.asDoublePtr()
                mFnTransform_mesh.getScale(mDouble)
                scale = [OpenMaya.MScriptUtil.getDoubleArrayItem( mDouble, 0 ), OpenMaya.MScriptUtil.getDoubleArrayItem( mDouble, 1 ), OpenMaya.MScriptUtil.getDoubleArrayItem( mDouble, 2 ) ] 
                scale = [OpenMaya.MScriptUtil.getDoubleArrayItem( mDouble, 0 ), OpenMaya.MScriptUtil.getDoubleArrayItem( mDouble, 1 ), OpenMaya.MScriptUtil.getDoubleArrayItem( mDouble, 2 ) ] 
                
                translation = mFnTransform_mesh.getTranslation(OpenMaya.MSpace.kWorld)
                #translation = [OpenMaya.MScriptUtil.getDoubleArrayItem( mDouble, 0 ), OpenMaya.MScriptUtil.getDoubleArrayItem( mDouble, 1 ), OpenMaya.MScriptUtil.getDoubleArrayItem( mDouble, 2 ) ] 
                
                rotation = mFnTransform_mesh.getRotation(OpenMaya.MEulerRotation())
                #rotation = [OpenMaya.MScriptUtil.getDoubleArrayItem( mDouble, 0 ), OpenMaya.MScriptUtil.getDoubleArrayItem( mDouble, 1 ), OpenMaya.MScriptUtil.getDoubleArrayItem( mDouble, 2 ) ] 
        
                scaleFactor = scale[0]
                for k in xrange(len(scale)):
                    if scale[k]>scaleFactor:
                        scaleFactor=scale[k]
                print "Scale : " + str(scale)
                print "Scale Factor : " + str(scaleFactor)
                groupBB.expand(groupBB.min() * scaleFactor)
                groupBB.expand(groupBB.max() * scaleFactor)
                
                print "Max : " + str(groupBB.max().x) + " : "+ str(groupBB.max().y) + " : "+ str(groupBB.max().z)
                print "Min : " + str(groupBB.min().x) + " : "+ str(groupBB.min().y) + " : "+ str(groupBB.min().z)
                '''
            mObjAndmBB_array.append([sceneElements_mObj[i],groupBB])
            if createBBCurve:
                bbox = [ groupBB.min().x/100.0,groupBB.min().y/100.0,groupBB.min().z/100.0,groupBB.max().x/100.0,groupBB.max().y/100.0,groupBB.max().z/100.0]
                boundingBox = cmds.curve(d=1, p=[(bbox[0], bbox[4], bbox[5]), (bbox[3], bbox[4], bbox[5]), (bbox[3], bbox[4], bbox[2]), (bbox[0], bbox[4], bbox[2]), (bbox[0], bbox[1], bbox[5]), (bbox[3], bbox[1], bbox[5]), (bbox[3], bbox[1], bbox[2]), (bbox[0], bbox[1], bbox[2])])
                cmds.select(boundingBox)
                cmds.rename(OpenMaya.MFnDependencyNode(sceneElements_mObj[i]).name()+"_bb")
            if sorted:
                # 4. Sort Bounding Box based on max Z value        
                mObjAndmBB_array = self.sortBoundingBox(mObjAndmBB_array)
        return mObjAndmBB_array
    
    def sortBoundingBox(self,mObjAndmBB_array):
        '''
        This function sorts the provided bounding box based on the max value of z axis
        eg. sortBoundingBox(mObjAndmBB_array)
        this will sort the mObjAndmBB_array objects boundingBox in max z order.
        '''
        for i in xrange(len(mObjAndmBB_array)):
            swap_test = False
            for j in xrange(len(mObjAndmBB_array)-i-1):
                
                lower_z_a = mObjAndmBB_array[j][1].max().z
                if mObjAndmBB_array[j][1].min().z < mObjAndmBB_array[j][1].max().z:
                    lower_z_a = mObjAndmBB_array[j][1].min().z
                lower_z_b = mObjAndmBB_array[j+1][1].max().z
                #if mObjAndmBB_array[j+1][1].min().z < mObjAndmBB_array[j+1][1].max().z:
                    #lower_z_b = mObjAndmBB_array[j+1][1].min().z
                if (lower_z_a > lower_z_b):
                    mObjAndmBB_array[j],mObjAndmBB_array[j+1] = mObjAndmBB_array[j+1],mObjAndmBB_array[j]
                swap_test = True
            if swap_test == False:
                break
        return mObjAndmBB_array
    
    def sortObjects(self):
        # 1. Find Scene Elements
        sceneElements_mObj = self.findAllSceneElements()
        # 2. Find all the meshes in each group inside Scene
        mObj_mBB_array = self.getGroupBoundingBox(sceneElements_mObj,sorted=1,createBBCurve=0)
        for i in xrange(len(mObj_mBB_array)):
            print str(i)+ " : " + OpenMaya.MFnDependencyNode(mObj_mBB_array[i][0]).name() + " : " + str(mObj_mBB_array[i][1].max().z) + " : " + str(mObj_mBB_array[i][1].min().z)
    
    #------------ Setting SDR Properties of the Scene -----------------------
    # Another approach of setting properties of all the elements inside scene node
    def refinedName(self,name,sceneName):
        name = name.replace(sceneName,"")
        name = name.lower().replace("reference_","")
        name = name.strip("_")
        refinedName = sceneName+"_"+name
        return refinedName
    
    def setSDRProperties(self):
        '''
        This function returns and array of mObjects of all the elements inside scene and 
        the mObject of scene as a last element of array itself
        '''
        mIt = OpenMaya.MItDag(OpenMaya.MItDag.kDepthFirst)
        scene_mObj = OpenMaya.MObject()
        log = ""
        while(not mIt.isDone()):
            if mIt.depth()==1:
                mObj = mIt.currentItem()
                mDependNode = OpenMaya.MFnDependencyNode(mObj)
                print mDependNode.name()
                try:
                    mDependNode.findPlug("SDR_type")
                    sceneName = mDependNode.name()
                    sceneName = sceneName.replace("_scene","").replace("reference_","")
                    scene_mObj = mObj
                    mIt.reset(mObj)
                    while(not mIt.isDone()):
                        mObj = mIt.currentItem()
                        mFnDependNode = OpenMaya.MFnDependencyNode(mObj)
                        try:
                            mPlug = mFnDependNode.findPlug("sdr_model_name")
                            name = self.refinedName(mFnDependNode.name(),sceneName)
                            mPlug.setString(name+ "_model")
                            log+=(mFnDependNode.name() + " is set for property : "+ "sdr_model_name\n")
                            try:
                                mPlug = mFnDependNode.findPlug("preview_model_name")
                                name = self.refinedName(mFnDependNode.name(),sceneName)
                                mPlug.setString(name+ "_model")
                                log+=(mFnDependNode.name() + " is set for property : "+ "preview_model_name\n")
                            except:
                                pass
                    
                        except:
                            pass
                        try:
                            mPlug = mFnDependNode.findPlug("sdr_anim_name")
                            name = self.refinedName(mFnDependNode.name(),sceneName)
                            mPlug.setString(name+ "_anim")
                            log+=(mFnDependNode.name() + " is set for property : "+ "sdr_anim_name\n")
                            try:
                                mPlug = mFnDependNode.findPlug("sdr_model_default_anim")
                                name = self.refinedName(mFnDependNode.name(),sceneName)
                                mPlug.setString(name+ "_anim.anim")
                                log+=(mFnDependNode.name() + " is set for property : "+ "sdr_model_default_anim\n")
                            except:
                                pass
                        except:
                            pass
                        try:
                            mPlug = mFnDependNode.findPlug("SDR_scene_name")
                            mPlug.setString(sceneName+"_"+ "scene")
                            log+=(mFnDependNode.name() + " is set for property : "+ "SDR_scene_name\n")
                            try:
                                mPlug = mFnDependNode.findPlug("sdr_anim_name")
                                mPlug.setString("")
                                log+=(mFnDependNode.name() + " is set for property : "+ "sdr_anim_name\n")
                            except:
                                pass
                        except:
                            pass
                        try:
                            mPlug = mFnDependNode.findPlug("SDR_tag")
                            newName = mFnDependNode.name().replace(sceneName+"_","").replace("template_","").replace("starpg_","")
                            newName = "starpg_"+newName
                            mFnDependNode.setName(newName)                            
                            # for locators we dont want to add sceneName
                            #name = self.refinedName(mFnDependNode.name(),sceneName)
                            mPlug.setString(mFnDependNode.name().lower())
                            log+=(mFnDependNode.name() + " is set for property : "+ "SDR_tag\n")
                        except:
                            pass
                        mIt.next()
                except:
                    pass
                    #print mDependNode.name() 
                    #print (sys.exc_info())
            mIt.next()
        print log
    
    
    
    # Grouping Objects based on materials
    
    def groupBasedOnMaterials(self):
        '''
        This method is used to group meshes under one group based on the shader applied on them.
        If there are three shaders in the scene and three meshes having their unique shaders, this 
        function will create three groups based on the names of shaders and it will place the mesh 
        inside each group based on shader applied on mesh.  
        '''
        mItDependNode = OpenMaya.MItDependencyNodes(OpenMaya.MFn.kShadingEngine)
        mFnDependNode = OpenMaya.MFnDependencyNode()
        while(not mItDependNode.isDone()):
            mObj = mItDependNode.item()
            mFnDependNode.setObject(mObj)
            mPlug = mFnDependNode.findPlug("dagSetMembers")
            numElements =  mPlug.numElements()
            unused_shadingEngines = []
            if numElements>=1:
                #print "Plug name :"+ mPlug.name()
                connectedObjects = []
                shaderName = mFnDependNode.name()
                for i in xrange(numElements):
                    elementPlug =  mPlug.elementByPhysicalIndex(i)
                    mPlugArray = OpenMaya.MPlugArray()
                    elementPlug.connectedTo(mPlugArray,True,False)
                    mObj_connectedObject = mPlugArray[0].node()
                    # get parent of shape node
                    mDagPath_connectedObjectShapeNode = OpenMaya.MDagPath()
                    OpenMaya.MFnDagNode(mObj_connectedObject).getPath(mDagPath_connectedObjectShapeNode)
                    mDagPath_connectedObjectShapeNode.pop()
                    mDagPath_connectedObjectTransNode = mDagPath_connectedObjectShapeNode
                    connectedObjects.append(mDagPath_connectedObjectTransNode)
                    print OpenMaya.MFnDependencyNode(mObj_connectedObject).name()
                print "----------------"
                
                # 1. create an empty group
                mFnDagNode = OpenMaya.MFnDagNode()
                groupNode = mFnDagNode.create(OpenMaya.MTypeId(1481003597),shaderName.replace("SG",""))
                mObj_parent = groupNode
                # 2. adding connected meshes into the group
                for i in xrange(len(connectedObjects)):
                    mDagPath_child = connectedObjects[i]
                    
                    mSel = OpenMaya.MSelectionList()
                    mObj_child = OpenMaya.MObject()
                    
                    mSel.add(OpenMaya.MFnDagNode(mDagPath_child).fullPathName())
                    mSel.getDependNode(0,mObj_child)
                    
                    #mFnDagNode_parent = OpenMaya.MFnDagNode(mObj_parent)
                    #mFnDagNode_child = OpenMaya.MFnDagNode(mObj_child)
                    # Set child
                    self.setChild(mObj_parent,mObj_child)
                    #mFnDagNode_parent.addChild(mObj_child)
                
            else:
                unused_shadingEngines.append(mObj)
            mItDependNode.next()
    
    # Repathing Textures
    def changeTexturePath(self,destDir):
        print "changeTexturePath"
        destDir = destDir.replace("\\","/").strip("/").strip("\\")
        pathExists= False
        if os.path.isabs(destDir):
            if not os.path.exists(destDir):
                return "Destination directory does not exist and can not be created" 
        else: 
            scenePath = cmds.file(q=True,sn=True)
            if (scenePath==""): 
                print "No scene open"
                return "Destination directory does not exist" 
            sceneDirectory = scenePath.rsplit("/",1)[0]
            cmds.workspace(dir=sceneDirectory)
            melEval("setProject \""+ sceneDirectory +"\";")
            
            destDir = sceneDirectory + "\\" + destDir.strip("/").strip("\\")          
            if not os.path.exists(destDir):
                return "Destination directory does not exist and can not be created"
        mItDependNode = OpenMaya.MItDependencyNodes(OpenMaya.MFn.kTexture2d)
        mFnDependNode = OpenMaya.MFnDependencyNode()
        while(not mItDependNode.isDone()):
            mObj = mItDependNode.item()
            mFnDependNode.setObject(mObj)
            if not ("template" in mFnDependNode.name()):
                mPlug = mFnDependNode.findPlug("fileTextureName")
                path =  mPlug.asString()
                fileName = path.split("/")[-1]
                newPath = destDir+"/"+fileName
                if os.path.isfile(newPath):
                    mPlug.setString(newPath)
                    print mPlug.asString()
                else:
                    print "could not find :" + newPath
            mItDependNode.next()
        return "texture paths changed"
        
            
    # Copy Used textures to folder
    def copyUsedTexturesTo(self,destDir):
        print "copyUsedTexturesTo"
        destDir = destDir.replace("\\","/").strip("/").strip("\\")
        pathExists= False
        if os.path.isabs(destDir):
            if not os.path.exists(destDir):
                os.mkdir(destDir)      
        else: 
            scenePath = cmds.file(q=True,sn=True)
            if (scenePath==""): 
                print "No scene open"
                return "Destination directory does not exist" 
            sceneDirectory = scenePath.rsplit("/",1)[0]
            cmds.workspace(dir=sceneDirectory)
            melEval("setProject \""+ sceneDirectory +"\";")
            
            destDir = sceneDirectory + "\\" + destDir.strip("/").strip("\\") 
            print destDir            
            if not os.path.exists(destDir):
                try:
                    os.mkdir(destDir)
                except:
                    return destDir+" :Destination directory does not exist and can not be created"

        print destDir        
        mItDependNode = OpenMaya.MItDependencyNodes(OpenMaya.MFn.kTexture2d)
        mFnDependNode = OpenMaya.MFnDependencyNode()
        while(not mItDependNode.isDone()):
            mObj = mItDependNode.item()
            mFnDependNode.setObject(mObj)
            mPlug = mFnDependNode.findPlug("fileTextureName")
            print mPlug.asString()
            path =  mPlug.asString()
            fileName = path.split("/")[-1]
            if not ("template" in fileName.lower()):
                print fileName
                newPath = destDir+"/"+fileName
                try:
                    shutil.copy2(path, newPath)
                except:
                    print "Could not find : " + path
            mItDependNode.next()
        return "textures copied to destination folder"
 

    def hasPrefix(self,prefix,name):
        pattern = re.compile(prefix, re.IGNORECASE)
        if len(pattern.findall(name))==1:
            return 1    
        if len(pattern.findall(name))>1:
            return "error: Too Many"
        return "error: Not found"    
    
    def addPrefix(self,prefix,name):
        pattern = re.compile(prefix, re.IGNORECASE)
        if len(pattern.findall(fileName))==1:
            return True
        else:
            fileName = pattern.sub("", fileName).strip("_")
            return fileName
    
        
    def prefixTextures(self,prefix):
        """
        This function is used add a prefix to the texture file names and update the texture node with new name
        """
        mItDependNode = OpenMaya.MItDependencyNodes(OpenMaya.MFn.kTexture2d)
        mFnDependNode = OpenMaya.MFnDependencyNode()
        while(not mItDependNode.isDone()):
            mObj = mItDependNode.item()
            mFnDependNode.setObject(mObj)
            mPlug = mFnDependNode.findPlug("fileTextureName")
            path =  mPlug.asString()
            fileName = path.split("/")[-1].strip("_")
            if not ("template" in fileName.lower()):
                #if not 'fileName has single prefix in it'
                #if not (self.hasPrefix(prefix,fileName)==1):
                    
                pattern = re.compile(prefix, re.IGNORECASE)
                fileName = pattern.sub("", fileName).strip("_")
                for i in prefix.split("_"):
                    pattern = re.compile(i, re.IGNORECASE)
                    fileName = pattern.sub("", fileName).strip("_")
                
                strippedFilePath = path.rsplit("/",1)[0]+"/"+fileName
                if (not (os.path.isfile(path)) and (os.path.isfile(strippedFilePath))):
                    mPlug.setString(shouldBePath)
                    path =  mPlug.asString()
                
                newPath =  path.rsplit("/",1)[0]+"/"+prefix+"_"+fileName
                print " Prefix      : " + prefix
                print " FileName    : " + fileName
                print "Current Path : " + path
                print "New Path     : " +newPath   
                print "-------------------------"             
                try:
                    if ((not (path==newPath)) and (os.path.isfile(path))):
                        os.rename(path, newPath )
                    else:
                        if (os.path.isfile(newPath)):
                            print "please verify path: " + newPath
    
                    
                except:
                    pass
                try:
                    if os.path.isfile(newPath):
                        mPlug.setString(newPath)
                    else:
                        print "please verify path: " + newPath
                except:
                    print "please verify path: " + newPath
                    
            mItDependNode.next()
        return "Texture files renamed"

    def prefixLambert(self,prefix):
        mItDependNode = OpenMaya.MItDependencyNodes(OpenMaya.MFn.kLambert)
        mFnDependNode = OpenMaya.MFnDependencyNode()
        while(not mItDependNode.isDone()):
            mObj = mItDependNode.item()
            mFnDependNode.setObject(mObj)
            currentName = mFnDependNode.name()
            if not ("template" in currentName.lower()):
                for i in prefix.split("_"):
                    pattern = re.compile(i, re.IGNORECASE)
                    currentName = pattern.sub("", currentName).strip("_")
                newName = prefix+"_"+ currentName.replace((prefix+"_"),"")
                mFnDependNode.setName(newName)
            mItDependNode.next()
        return "Lambert Shaders renamed"
            
    def prefixDAG(self,prefix):
        mItDag = OpenMaya.MItDag(OpenMaya.MItDag.kDepthFirst,OpenMaya.MFn.kTransform)
        mFnDependNode = OpenMaya.MFnDependencyNode()
        while(not mItDag.isDone()):
            if mItDag.depth()==2:
                mObj = mItDag.item()
                mFnDependNode.setObject(mObj)
                currentName = mFnDependNode.name()
                if not ("template" in currentName.lower()):
                    for i in prefix.split("_"):
                        pattern = re.compile(i, re.IGNORECASE)
                        currentName = pattern.sub("", currentName).strip("_")
                    newName = prefix+"_"+ currentName.replace((prefix+"_"),"")
                    try:
                        mFnDependNode.setName(newName)
                    except:
                        print "could not rename : " + currentName
            mItDag.next()
        return "Group names renamed"



    def exportModelAndAnim(self):
        from maya.cmds import ls,listRelatives,select,sdrModel,sdrAnimation,rename
        objects = cmds.ls(sl=True)
        parent = objects[0]
        child = listRelatives(parent,fullPath=True)[0]
        cmds.select(child)
        newModel= cmds.rename("model")
        cmds.select(parent)
        try:
            sdrModel(mat=True)
        except:
            print "no model"
        try:
            sdrAnimation()
        except:
            print "no animation"
        cmds.select(newModel)
        cmds.rename(child.split('|')[-1])
        cmds.select(parent)
    
    def cameraProperty(self,name):
        mSel = OpenMaya.MSelectionList()
        mSel.add(name)
        mObj = OpenMaya.MObject()
        mSel.getDependNode(0,mObj)
        mDagPath = OpenMaya.MDagPath()
        mSel.getDagPath(0,mDagPath)
    
        mFnCamera = OpenMaya.MFnCamera()
        mFnCamera.setObject(mDagPath)

        width = 0
        height = 0
    
        horizontalFOVUtil = OpenMaya.MScriptUtil(0.0)
        horizontalFOVPtr = horizontalFOVUtil.asDoublePtr()
        verticalFOVUtil = OpenMaya.MScriptUtil()
        verticalFOVPtr = verticalFOVUtil.asDoublePtr()
        mFnCamera.getPortFieldOfView(width,height,horizontalFOVPtr,verticalFOVPtr)
        distanceUtil = OpenMaya.MScriptUtil(0.0)
        distance = distanceUtil.asDouble()
        hSizeUtil = OpenMaya.MScriptUtil()
        hSizePtr = hSizeUtil.asDoublePtr()
        vSizeUtil = OpenMaya.MScriptUtil()
        vSizePtr = vSizeUtil.asDoublePtr()
        hOffsetUtil = OpenMaya.MScriptUtil()
        hOffsetPtr = hOffsetUtil.asDoublePtr()
        vOffsetUtil = OpenMaya.MScriptUtil()
        vOffsetPtr = vOffsetUtil.asDoublePtr()
        applyPanZoom = False
        mFnCamera.getFilmFrustum(distance, hSizePtr, vSizePtr, hOffsetPtr, vOffsetPtr, applyPanZoom)
    
        print "Horizontal FOV : "+ str(math.degrees( OpenMaya.MScriptUtil(horizontalFOVPtr).asDouble()))
        print "Vertical FOV : "+ str(math.degrees( verticalFOVUtil.getDouble(verticalFOVPtr)))
    
        print "Distance     : " + str(OpenMaya.MScriptUtil(distance).asDouble())
        print "horizontal Size  : " + str(OpenMaya.MScriptUtil(hSizePtr).asDouble())
        print "horizontal Size  : " + str(OpenMaya.MScriptUtil(vSizePtr).asDouble())
        print "horizontal Offset: " + str(OpenMaya.MScriptUtil(hOffsetPtr).asDouble())
        print "vertical Offset  : " + str(OpenMaya.MScriptUtil(vOffsetPtr).asDouble())
        print "Apply PanZoom    : " + str(OpenMaya.MScriptUtil(applyPanZoom).asDouble())


    def exportChecks(self):
        #1. check scene node exists or not
        sceneNodeName = None
        cameraNodeName = None
        filePath = cmds.file(q=True,sn=True)
        if filePath=="":
            print "Open file first and then export"
            return"error : Open file first and then export"
         
        fileName = filePath.split("/")[-1].split(".")[0]            
        sceneNode = OpenMaya.MObject()
        mIt = OpenMaya.MItDag(OpenMaya.MItDag.kDepthFirst,OpenMaya.MFn.kTransform)
        scene_mObj = OpenMaya.MObject()
        log = ""
        while(not mIt.isDone()):
            if mIt.depth()==1:
                mObj = mIt.currentItem()
                mDependNode = OpenMaya.MFnDependencyNode(mObj)
                #print mDependNode.name()
                try:
                    mDependNode.findPlug("SDR_type")
                    sceneNodeName = mDependNode.name()
                    if not "_scene" in fileName.lower():
                        fileName+="_scene"
                        
                    if sceneNodeName != fileName:                        
                        mDependNode.setName(fileName)
                        sceneNodeName = mDependNode.name()
                        print "scene node name changed"
                    sceneNode = mObj
                except:
                    pass
                    #print sys.exc_info()
                    #return "error"
            mIt.next()
       
        
        if sceneNodeName==None:
            print "Scene node does not exist"
            return "error: Scene node does not exist"
        print "Pass : Scene node found :" + sceneNodeName
        
        # 2. check if scene node has any rotation 
        mFnTransform = OpenMaya.MFnTransform(sceneNode)
        rotationEuler = OpenMaya.MEulerRotation()
        mFnTransform.getRotation(rotationEuler)
        if (not rotationEuler.x==0.0) or (not rotationEuler.y==0.0) or (not rotationEuler.z==0.0):
            print "Remove rotation from scene node and then export again"
            return "error: Remove rotation from scene node and then export again"
        print "Pass : No scene rotation." 
        
        # 3. Check if character locators exist and have no rotation
        #    and check if character locators tag is properly named
        mIt.reset(sceneNode)
        locatorExist = False
        while(not mIt.isDone()):
            mObj = mIt.currentItem()
            mFnDependNode = OpenMaya.MFnDependencyNode(mObj)
            try:
                mPlug = mFnDependNode.findPlug("SDR_tag")
                locatorExist = True
                rotationEuler = OpenMaya.MEulerRotation()
                OpenMaya.MFnTransform(mObj).getRotation(rotationEuler)
                if (not rotationEuler.x==0.0) or (not rotationEuler.y==0.0) or (not rotationEuler.z==0.0):
                    print "Remove rotation from locators used for character placement and then export again"
                    return "error: Remove rotation from locators used for character placement and then export again"
                #if not (("starpg_player" in mPlug.asString()) or ("starpg_enemy" in mPlug.asString())):
                #    print "Please correct the SDR Tag name for locator and then export again"
                #    return "error: Please correct the SDR Tag name for locator and then export again"                    
            except:
                pass
            mIt.next() 
        if not locatorExist:
            print "No character locator exists"
            return "error: No character locator exists"            
        print "Pass : No locator rotation." 
        
        # 4. Check if all texture files exist and properly linked (ignore template textures)
        mItDependNode = OpenMaya.MItDependencyNodes(OpenMaya.MFn.kTexture2d)
        mFnDependNode = OpenMaya.MFnDependencyNode()
        missingFiles = []
        incorrectNaming = []
        while(not mItDependNode.isDone()):
            mObj = mItDependNode.item()
            mFnDependNode.setObject(mObj)
            if not ("template" in mFnDependNode.name()):
                mPlug = mFnDependNode.findPlug("fileTextureName")
                path =  mPlug.asString()
                if os.path.isfile(path):
                    fileName = path.split("/")[-1]
                    if not(sceneNodeName.lower().replace("_scene","") in fileName.lower()):
                        incorrectNaming.append(path)
                else:
                    if not ("template" in path.split("/")[-1].lower()):
                        missingFiles.append(path)
            mItDependNode.next()
        if len(missingFiles)>0:
            for i in missingFiles:
                print i + " could not be found"            
            print "Repath texture files and then export again"    
            return "error: Repath texture files and then export again"
        if len(incorrectNaming)>0:
            for i in incorrectNaming:
                print i + ": texture naming convention not correct"
            print "Click 'Prefix SceneName' and then export again"
            return "error: Click 'Prefix SceneName' and then export again"
            
        print "Pass : All textures found and linked correctly." 
        
        
        # 5. Check models 
        mIt.reset(sceneNode)
        modelExist = False
        mFnDependNode = OpenMaya.MFnDependencyNode()
        incorrectNaming = []
        while(not mIt.isDone()):
            mObj = mIt.currentItem()
            mFnDependNode.setObject(mObj)
            try:
                mPlug = mFnDependNode.findPlug("sdr_model_name")
                modelExist = True
                modelName = mFnDependNode.name()
                if not(sceneNodeName.lower().replace("_scene","") in modelName.lower()):
                        incorrectNaming.append(modelName)
                #rotationEuler = OpenMaya.MEulerRotation()
                #OpenMaya.MFnTransform(mObj).getRotation(rotationEuler)
                #if (not rotationEuler.x==0.0) or (not rotationEuler.y==0.0) or (not rotationEuler.z==0.0):
                #    print "Remove rotation from locators used for character placement and then export again"
                #    return "error: Remove rotation from locators used for character placement and then export again"               
            except:
                pass
            mIt.next() 
        
        if not(modelExist):
            print "No model to export. Add SDR Model property on models"
            return "error: Click 'Prefix SceneName' and then export again"            
            
        if len(incorrectNaming)>0:
            for i in incorrectNaming:
                print i + ": model naming convention not correct"
            print "Click 'Prefix SceneName' and then export again"
            return "error: Click 'Prefix SceneName' and then export again"
            
        print "Pass : All models named correctly." 
            
        # 5. Check materials 
        mItDependNode = OpenMaya.MItDependencyNodes(OpenMaya.MFn.kLambert)
        mFnDependNode = OpenMaya.MFnDependencyNode()
        incorrectNaming = []
        while(not mItDependNode.isDone()):
            mObj = mItDependNode.item()
            mFnDependNode.setObject(mObj)
            try: 
                mPlug = mFnDependNode.findPlug("Effect")
                materialName = mFnDependNode.name()
                if not(sceneNodeName.lower().replace("_scene","") in materialName.lower()):
                        incorrectNaming.append(materialName)
            except:
                pass
            mItDependNode.next()
        if len(incorrectNaming)>0:
            for i in incorrectNaming:
                print i + ": material naming convention not correct"
            print "Click 'Prefix SceneName' and then export again"
            return "error: Click 'Prefix SceneName' and then export again"        
        
        print "Pass : All material named correctly." 
        return True
    
    
        # 6. Camera Values
        cameraNode = OpenMaya.MObject()
        mIt = OpenMaya.MItDag(OpenMaya.MItDag.kDepthFirst,OpenMaya.MFn.kTransform)
        scene_mObj = OpenMaya.MObject()
        log = ""
        while(not mIt.isDone()):
            if mIt.depth()==1:
                mObj = mIt.currentItem()
                mDependNode = OpenMaya.MFnDependencyNode(mObj)
                #print mDependNode.name()
                try:
                    mPlug = mDependNode.findPlug("SDR_type")
                    if mPlug.asString() == "camera":                        
                        cameraNodeName = mDependNode.name()
                        cameraNode = mObj
                except:
                    pass
                    #print sys.exc_info()
                    #return "error"
            mIt.next() 
        if cameraNodeName==None:
            print "Camera does not exist"
            return "error: Camera does not exist"
        
        print "Pass : Camera found :" + cameraNodeName      
        mDependNode = OpenMaya.MFnDependencyNode(cameraNode)  
        mPlug_near = mDependNode.findPlug("nearClipPlane")
        mPlug_far = mDependNode.findPlug("nearClipPlane")
        mPlug_near.setFloat(0.0001)
        mPlug_far.setFloat(1000000)               


    def findSceneNode(self):
        filePath = cmds.file(q=True,sn=True)
        if filePath=="":
            print "Open file first and then export"
            return"error : Open file first and then export"
         
        fileName = filePath.split("/")[-1].split(".")[0]            
        sceneNode = OpenMaya.MObject()
        mIt = OpenMaya.MItDag(OpenMaya.MItDag.kDepthFirst,OpenMaya.MFn.kTransform)
        scene_mObj = OpenMaya.MObject()
        log = ""
        while(not mIt.isDone()):
            if mIt.depth()==1:
                mObj = mIt.currentItem()
                mDependNode = OpenMaya.MFnDependencyNode(mObj)
                try:
                    mDependNode.findPlug("SDR_type")
                    sceneNodeName = mDependNode.name()
                    if sceneNodeName != fileName:
                        mDependNode.setName(fileName)
                        sceneNodeName = mDependNode.name()
                        print "scene node name changed"
                    sceneNode = mObj
                    return sceneNodeName,mObj
                except:
                    pass
            mIt.next()   
        return None     
        
         











        
        
        
 
 
 
 
        
        
                    
                    
                            
        
        

def loadUi(uifile, baseinstance=None):
    loader = UiLoader(baseinstance)
    widget = loader.load(uifile)
    QtCore.QMetaObject.connectSlotsByName(widget)
    return widget







def loadUiType(uiFile):
        """
        Pyside lacks the "loadUiType" command, so we have to convert the ui file to py code in-memory first
        and then execute it in a special frame to retrieve the form_class.
        """
        parsed = xml.parse(uiFile)
        widget_class = parsed.find('widget').get('class')
        form_class = parsed.find('class').text
    
        with open(uiFile, 'r') as f:
            o = StringIO()
            frame = {}
            
            pysideuic.compileUi(f, o, indent=0)
            pyc = compile(o.getvalue(), '<string>', 'exec')
            exec pyc in frame
            
            #Fetch the base_class and form class based on their type in the xml from designer
            form_class = frame['Ui_%s'%form_class]
            base_class = eval('QtGui.%s'%widget_class)
        return form_class, base_class 
    

class TestSortFilterProxyModel(QtGui.QSortFilterProxyModel):
    def __init__(self, parent=None):
        super(TestSortFilterProxyModel, self).__init__(parent)
        self.filter = ['folder0/file0', 'folder1/file1'];

    def filterAcceptsRow(self, source_row, source_parent):
        index0 = self.sourceModel().index(source_row, 0, source_parent)
        filePath = self.sourceModel().filePath(index0) 

        for folder in self.filter:
            if filePath.startswith(folder) or folder.startswith(filePath):
                return True;        
        return False  

class CheckableDirModel(QtGui.QDirModel):
    def __init__(self, parent=None):
        QtGui.QDirModel.__init__(self, None)
        self.checks = {}
    
    def data(self, index, role=QtCore.Qt.DisplayRole):
        if role != QtCore.Qt.CheckStateRole:
            return QtGui.QDirModel.data(self, index, role)
        else:
            if index.column() == 0:
                return self.checkState(index)
    
    def flags(self, index):
        return QtGui.QDirModel.flags(self, index) | QtCore.Qt.ItemIsUserCheckable
    
    def checkState(self, index):
        if index in self.checks:
            return self.checks[index]
        else:
            return QtCore.Qt.Unchecked
    
    def setData(self, index, value, role):
        if (role == QtCore.Qt.CheckStateRole and index.column() == 0):
            self.checks[index] = value
            self.emit(QtCore.SIGNAL("dataChanged(QModelIndex,QModelIndex)"), index, index)
            return True 
        return QtGui.QDirModel.setData(self, index, value, role)







listExample_form, listExample_base = loadUiType(os.path.join(SCRIPT_DIRECTORY, 'mainwindow.ui'))
class MainWindow(listExample_form, listExample_base):
    def __init__(self, parent=getMayaWindow()):
        super(MainWindow, self).__init__(parent)
        self.setupUi(self)
        self.starPG = starPG()
        #self.pushButton_copyTexture.clicked.connect(self.copyTextures)
        
        #QObject.connect(self.pushButton_copyTexture, SIGNAL("clicked()"), self.copyTextures)
        self.connect_interface()
        
        
    def connect_interface(self):
        self.lineEdit_textureDirectoryPath.setText(materialPath)
        QtCore.QObject.connect(self.pushButton_setPersCamera, QtCore.SIGNAL("clicked()"), self.starPG.setPerspectiveCamera)
        QtCore.QObject.connect(self.pushButton_setSDRProperties, QtCore.SIGNAL("clicked()"), self.starPG.setSDRProperties)
        QtCore.QObject.connect(self.pushButton_groupBasedOnMaterial, QtCore.SIGNAL("clicked()"), self.starPG.groupBasedOnMaterials)
        QtCore.QObject.connect(self.pushButton_copyTexture, QtCore.SIGNAL("clicked()"), self.copyTextures)
        QtCore.QObject.connect(self.pushButton_changeTexturePath, QtCore.SIGNAL("clicked()"), self.changeTexturePaths)
        QtCore.QObject.connect(self.pushButton_divideGroupAndSetShader, QtCore.SIGNAL("clicked()"), self.starPG.divideGroupAndSetShader)
        QtCore.QObject.connect(self.pushButton_prefixSceneName, QtCore.SIGNAL("clicked()"), self.prefixSceneName)
        QtCore.QObject.connect(self.pushButton_refreshTextures, QtCore.SIGNAL("clicked()"), self.refreshTextures)
        QtCore.QObject.connect(self.pushButton_exportChecks, QtCore.SIGNAL("clicked()"), self.starPG.exportChecks)
        QtCore.QObject.connect(self.pushButton_exportScene, QtCore.SIGNAL("clicked()"), self.checkAndExportScene)
        
        
        
        #model = QtGui.QFileSystemModel(self)
        #model.setRootPath(QtCore.QDir.currentPath())
        #model.setRootPath( os.getenv("HOME") )
        #proxy = TestSortFilterProxyModel(self)
        #proxy.setSourceModel(model)     

        #self.view = QtGui.QTreeView()
        #self.treeView_files.setModel(proxy)

        #self.setCentralWidget(self.treeView_files)
        
        #model = CheckableDirModel()
        #self.treeView_files.setModel(model)
        
        
        #model = QtGui.QDirModel()
        model = QtGui.QFileSystemModel()
        #model. 
        model.setRootPath(os.getenv("HOME"))
        #tree = QtGui.QTreeView()
        self.treeView_files.setModel(model)
        
    
        self.treeView_files.setAnimated(False)
        self.treeView_files.setIndentation(20)
        self.treeView_files.setSortingEnabled(True)
    
        self.treeView_files.setWindowTitle("Dir View")
        #self.treeView_files.resize(640, 480)
        #tree.show()
        
        
        
    
    def copyTextures(self):
        print self.starPG.copyUsedTexturesTo(destDir=self.lineEdit_textureDirectoryPath.text())     
        
    def changeTexturePaths(self):
        print self.starPG.changeTexturePath(destDir=self.lineEdit_textureDirectoryPath.text())            
        #groupBasedOnMaterials
        #QtCore.QObject.connect(self.tableWidget_id, QtCore.SIGNAL("itemClicked(QTableWidgetItem*)"), self.loadInfoFromSelectedId)
        #QtCore.QObject.connect(self.tableWidget_id, SIGNAL("itemSelectionChanged()"), self.loadInfoFromSelectedId)
        #QtCore.QObject.connect(self.pushButton_addDuplicate, SIGNAL("clicked()"), self.addDuplicate)
        #QtCore.QObject.connect(self.pushButton_removeDuplicate, SIGNAL("clicked()"), self.removeDuplicate)
        #self.tableWidget_id.resizeColumnsToContents()
        
    def prefixSceneName(self):
        scenePath = cmds.file(sceneName=True,query=True)
        sceneName = scenePath.split("/")[-1].split(".")[0].replace("_scene","")     
        print self.starPG.prefixDAG(prefix=sceneName)
        print self.starPG.prefixLambert(prefix=sceneName)
        print self.starPG.prefixTextures(prefix=sceneName)
        
    def refreshTextures(self):
        scenePath = cmds.file(q=True,sn=True)
        if not (scenePath==""): 
            sceneDirectory = scenePath.rsplit("/",1)[0]
            cmds.workspace( q=True, dir=True )
            cmds.workspace(dir=sceneDirectory)
            melEval("setProject \""+ sceneDirectory +"\";")
        else:
            print "open a scene first"       
            #sceneName = scenePath.split("/")[-1].split(".")[0].replace("_scene","")   
              
           
    def load_texture_directory(self):
        '''
        load_texture_directory() :
        This function open the browse dialog to select the texture directory for SDR export.
        '''
        if str(self.lineEdit_filepath.text()) == "":
            fd = QtGui.QFileDialog()
            defaultDirectory = materialPath
            try:
                filename = fd.getOpenFileNames(None, "Select texture directry", defaultDirectory, "JSon (*.json )");
            except:
                filename = fd.getOpenFileNames(None, "Select json file to open", "/home", "JSon (*.json )");
            print str(filename[0])
            self.lineEdit_filepath.setText(filename[0])
        fileHandle = open(str(self.lineEdit_filepath.text())).read()
        jsonData = json.loads(fileHandle)
        
    def checkAndExportScene(self):
        check = self.starPG.exportChecks()
        if check==True:
            sceneNodeName,mObj = self.starPG.findSceneNode()
            cmds.select(sceneNodeName)
            cmds.SdrExportScene(mo=True,ma=True)
            subprocess.Popen(r'explorer /select,'+ os.environ['SDR_PROJECT_ROOT'].replace("/","\\") + "\\resSrc\\scenes")
            try:
                subprocess.Popen('explorer /select,"W:\\Art\\Chayan\\exports"')

            except:
                pass


        


  

















    

    @QtCore.Slot(bool)
    def on_clickMe_clicked(self, is_checked):
        if is_checked:
            message = self.trUtf8(b'I am checked now.')
        else:
            message = self.trUtf8(b'I am unchecked now.')
        QtGui.QMessageBox.information(self, self.trUtf8(b'You clicked me'), message)

    @QtCore.Slot()
    def on_actionHello_triggered(self):
        QtGui.QMessageBox.information(self, self.trUtf8(b'Hello world'),
                                self.trUtf8(b'Greetings to the world.'))


def main():
	#app = QtGui.QApplication(sys.argv)
    
	window = MainWindow(getMayaWindow())
	if cmds.dockControl(toolName+'Win_dock', q=1, ex=1):
		cmds.deleteUI(toolName+'Win_dock')
	allowedAreas = ['right', 'left']
	renderToolLayout = cmds.paneLayout(configuration='single', width=450)
	docControl = cmds.dockControl(toolName+'Win_dock', allowedArea=allowedAreas, area='right', content=renderToolLayout, label=toolName)
	try: 
		cmds.control(toolName, e=True, p=renderToolLayout)
	except:
		print sys.exc_info()
		pass
 
	#window.show()
	#app.exec_()


#if __name__ == '__main__':
main()