    
#-------------------------------------------------------
# To MDagPath of the root joint of a given joint :-
import maya.OpenMaya as OpenMaya


def findRootNode(mDag_path_someJoint):
    mDagPath_rootJnt = OpenMaya.MDagPath(mDag_path_someJoint)
    while (1):    
        try:
            mDagPath_temp = OpenMaya.MDagPath(mDagPath_rootJnt)
            mDagPath_temp.pop()
            if mDagPath_temp.fullPathName() == "":
                break
            mDagPath_rootJnt = mDagPath_temp
        except:
            break
    return mDagPath_rootJnt