import maya.cmds as cmds
import maya.OpenMaya as OpenMaya

def SceneSetup():
    cmds.optionVar(sv=("workingUnitTime", "30fps"))
    cmds.currentUnit(t="30fps")
    cmds.setAttr("redshiftOptions.primaryGIEngine",4)
    cmds.setAttr("redshiftOptions.secondaryGIEngine",2)
    cmds.setAttr("redshiftOptions.unifiedMaxSamples",256)
    cmds.setAttr("redshiftOptions.unifiedAdaptiveErrorThreshold",0.001)
    cmds.setAttr("redshiftOptions.multipleScatteringSamplesOverrideEnable",1)
    cmds.setAttr("redshiftOptions.multipleScatteringSamplesOverrideReplace",1024)
    cmds.setAttr("redshiftOptions.percentageOfGPUMemoryToUse",95)
    cmds.setAttr("redshiftOptions.maxNumGPUMBForIrradiancePointCloudHierarchy",4096)
    cmds.setAttr("redshiftOptions.maxNumGPUMBForForICPHierarchy",1024)
    cmds.setAttr("redshiftOptions.percentageOfFreeMemoryUsedForTextureCache",50)
    cmds.setAttr("redshiftOptions.maxNumGPUMBForTextureCache",2048)
    cmds.setAttr("defaultResolution.width",4096)
    cmds.setAttr("defaultResolution.height",2306)


def DisconnectTransformsFromMoCap():
    exclude = ["hip", "face"]
    dagIterator = OpenMaya.MItDag( OpenMaya.MItDag.kDepthFirst, OpenMaya.MFn.kJoint)
    dagNodeFn = OpenMaya.MFnDagNode()
    mDagPathArray = OpenMaya.MDagPathArray()
    while( not dagIterator.isDone() ):            
        currentObj = dagIterator.currentItem()
        dagNodeFn.setObject( currentObj )
        mDagPath = OpenMaya.MDagPath()
        dagNodeFn.getPath(mDagPath)
        fullPath = mDagPath.fullPathName()
        jointName = fullPath.split("|")[-1]
        if not any(element.lower() in jointName for element in exclude):
            print(mDagPath.fullPathName())
        mDagPathArray.append(mDagPath)
        dagIterator.next()
    return mDagPathArray

