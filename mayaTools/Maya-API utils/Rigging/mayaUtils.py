import maya.OpenMaya as OpenMaya
import maya.cmds as cmds
import sys
import importlib # for reload() a module in Python3

sys.path.append(r'C:\gitRepo\mayaTools\Maya-API utils\Rigging')
import dgGraph
import meshLib
import mayaLib

importlib.reload(meshLib)
importlib.reload(mayaLib)

def GetSelected():
    # Returns MDagPathArray of all selected transform nodes
    
    activeSelectionList = OpenMaya.MSelectionList()
    OpenMaya.MGlobal.getActiveSelectionList(activeSelectionList)
    mDagPathArray_items = OpenMaya.MDagPathArray()

    for i in range(activeSelectionList.length()):
        mDagPath = OpenMaya.MDagPath()
        mObj = OpenMaya.MObject()
        activeSelectionList.getDagPath(i, mDagPath, mObj)
        mDagPathArray_items.append(mDagPath)
    return mDagPathArray_items


def WriteSelectedTransformation():
    writeInfoFile = os.path.join(os.getenv("HOME"), "transformInfo.txt")

    fileHandle = open(writeInfoFile, "w")
    mDagPathArray_items = meshLib.GetSelected()
    content = ""
    for i in range(mDagPathArray_items.length()):
        mFnTransform = OpenMaya.MFnTransform(mDagPathArray_items[i])
        infoLine = mFnTransform.fullPathName()
        mVector_translation = mFnTransform.getTranslation(OpenMaya.MSpace.kWorld)
        infoLine += "/" + str(mVector_translation.x) + "~" + str(mVector_translation.y) + "~" + str(mVector_translation.z)

        mEules_rotation = mayaLib.GetRotation(mDagPathArray_items[i])
        infoLine += "/" + str(mEules_rotation.x) + "~" + str(mEules_rotation.y) + "~" + str(mEules_rotation.z)

        scale =  mayaLib.getScale(mDagPathArray_items[i])
        infoLine += "/" + str(scale[0]) + "~" + str(scale[1]) + "~" + str(scale[2]) + "\n"
        print (infoLine)
        content += infoLine

    fileHandle.write(content)
    fileHandle.close()

def FixTexturePaths(splitTexturePathFrom = "sourceimages"):
    #projectDirPath = cmds.workspace( q=True, dir=True ).replace("/scenes/","").rstrip("/")
    projectDirPath = cmds.file(q=True, sn=True).split("scenes")[0]
    print ("Project Path: " + projectDirPath)
    dependencyNodeIterator = OpenMaya.MItDependencyNodes()
    mFnDependNode_texture = OpenMaya.MFnDependencyNode()
    notReplaced = ""
    while( not dependencyNodeIterator.isDone() ):            
        # Obtain the current item.
        currentObj = dependencyNodeIterator.thisNode()
        #print currentObj.apiTypeStr()
        if currentObj.apiTypeStr() =="kFileTexture":
            # Make our dag node function set operate on the current object.
            mFnDependNode_texture.setObject( currentObj )
            # Extract the dag node information to print.
            name = mFnDependNode_texture.name()
            type = currentObj.apiTypeStr()
            path = mFnDependNode_texture.name()
            mPlug_file = mFnDependNode_texture.findPlug("fileTextureName")
            texturePath = mPlug_file.asString()

            if splitTexturePathFrom in texturePath:
                relativePath = texturePath.split(splitTexturePathFrom)[1].lstrip("/").lstrip("\\")

                newPath = os.path.join(projectDirPath, splitTexturePathFrom, relativePath)
                newPath = newPath.replace("Maya_setupShots", "Maya_setup")
                newPath = newPath.replace("\\","/")
                print(newPath)
                mPlug_file.setString(newPath)
            else:
                notReplaced += path + " : " + texturePath + "\n"
            
        dependencyNodeIterator.next()
    print ("Not Replaced --------- \n")
    print (notReplaced)
    
#dgGraph.copyUsedTexturesToFolderAndRelink(r"D:\Dropbox\Chayan-Only\Rhymes\04_Colors\Maya_setup_colors\sourceimages\Guitar")
