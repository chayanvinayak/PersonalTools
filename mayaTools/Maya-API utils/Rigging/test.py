import maya.OpenMaya as OpenMaya
import maya.cmds as cmds
import sys
sys.path.append(r'C:\gitRepo\mayaTools\Maya-API utils\Rigging')

def FixTexturePaths(splitTexturePathFrom = "sourceimages"):
    projectDirPath = cmds.workspace( q=True, dir=True ).replace("/scenes/","").rstrip("/")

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
                newPath = newPath.replace("\\","/")
                print newPath
                mPlug_file.setString(newPath)
            else:
                notReplaced += path + " : " + texturePath + "\n"
            
        dependencyNodeIterator.next()
    print "Not Replaced --------- \n"
    print notReplaced