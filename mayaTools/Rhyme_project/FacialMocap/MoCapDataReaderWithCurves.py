# To auto load plugins in a folder add these lines in maya.env file located 
# at C:\Users\Valued Customer\Documents\maya\2022
# CVGPLUGINS = D:\gitRepo\PersonalTools\mayaTools\Rhyme_project\FacialMocap;D:\gitRepo\PersonalTools\mayaTools\Maya-API utils\IKFK_BlendNode
# MAYA_PLUG_IN_PATH = %REDSHIFT_PLUG_IN_PATH%;%CVGPLUGINS%
#
# MocapDataReader:  plugin to interpolate two matrix and the output is a poseLerped matrix 


import sys
import maya.OpenMaya as OpenMaya
import maya.OpenMayaMPx as OpenMayaMPx

import maya.cmds as cmds
import maya.mel as mel

# MEL code as a string
MEL_AE_TEMPLATE = """
global proc AEMocapDataReaderWithCurveTemplate( string $nodeName )
{
    editorTemplate -beginScrollLayout;
    
    // Basic Controls Section
    editorTemplate -beginLayout "Basic Controls" -collapse 0;
        editorTemplate -addControl "enabled";
        editorTemplate -addControl "outputZeroAtZeroFrame";
        editorTemplate -addControl "currentFrame";
        editorTemplate -addControl "frameOffset";
        editorTemplate -addControl "filePath";
    editorTemplate -endLayout;
    
    // ARKit Pose Weights Output Section (Read-only)
    editorTemplate -beginLayout "ARKit Pose Weights (Output)" -collapse 1;
        // Brow controls
        editorTemplate -addControl "arKitPoseNames.browDown_L";
        editorTemplate -addControl "arKitPoseNames.browDown_R";
        editorTemplate -addControl "arKitPoseNames.browInnerUp";
        editorTemplate -addControl "arKitPoseNames.browOuterUp_L";
        editorTemplate -addControl "arKitPoseNames.browOuterUp_R";
        
        // Cheek controls
        editorTemplate -addControl "arKitPoseNames.cheekPuff";
        editorTemplate -addControl "arKitPoseNames.cheekSquint_L";
        editorTemplate -addControl "arKitPoseNames.cheekSquint_R";
        
        // Eye controls
        editorTemplate -addControl "arKitPoseNames.eyeBlink_L";
        editorTemplate -addControl "arKitPoseNames.eyeBlink_R";
        editorTemplate -addControl "arKitPoseNames.eyeLookDown_L";
        editorTemplate -addControl "arKitPoseNames.eyeLookDown_R";
        editorTemplate -addControl "arKitPoseNames.eyeLookIn_L";
        editorTemplate -addControl "arKitPoseNames.eyeLookIn_R";
        editorTemplate -addControl "arKitPoseNames.eyeLookOut_L";
        editorTemplate -addControl "arKitPoseNames.eyeLookOut_R";
        editorTemplate -addControl "arKitPoseNames.eyeLookUp_L";
        editorTemplate -addControl "arKitPoseNames.eyeLookUp_R";
        editorTemplate -addControl "arKitPoseNames.eyeSquint_L";
        editorTemplate -addControl "arKitPoseNames.eyeSquint_R";
        editorTemplate -addControl "arKitPoseNames.eyeWide_L";
        editorTemplate -addControl "arKitPoseNames.eyeWide_R";
        
        // Jaw controls
        editorTemplate -addControl "arKitPoseNames.jawForward";
        editorTemplate -addControl "arKitPoseNames.jaw_L";
        editorTemplate -addControl "arKitPoseNames.jawOpen";
        editorTemplate -addControl "arKitPoseNames.jaw_R";
        
        // Mouth controls
        editorTemplate -addControl "arKitPoseNames.mouthClose";
        editorTemplate -addControl "arKitPoseNames.mouthDimple_L";
        editorTemplate -addControl "arKitPoseNames.mouthDimple_R";
        editorTemplate -addControl "arKitPoseNames.mouthFrown_L";
        editorTemplate -addControl "arKitPoseNames.mouthFrown_R";
        editorTemplate -addControl "arKitPoseNames.mouthFunnel";
        editorTemplate -addControl "arKitPoseNames.mouth_L";
        editorTemplate -addControl "arKitPoseNames.mouthLowerDown_L";
        editorTemplate -addControl "arKitPoseNames.mouthLowerDown_R";
        editorTemplate -addControl "arKitPoseNames.mouthPress_L";
        editorTemplate -addControl "arKitPoseNames.mouthPress_R";
        editorTemplate -addControl "arKitPoseNames.mouthPucker";
        editorTemplate -addControl "arKitPoseNames.mouth_R";
        editorTemplate -addControl "arKitPoseNames.mouthRollLower";
        editorTemplate -addControl "arKitPoseNames.mouthRollUpper";
        editorTemplate -addControl "arKitPoseNames.mouthShrugLower";
        editorTemplate -addControl "arKitPoseNames.mouthShrugUpper";
        editorTemplate -addControl "arKitPoseNames.mouthSmile_L";
        editorTemplate -addControl "arKitPoseNames.mouthSmile_R";
        editorTemplate -addControl "arKitPoseNames.mouthStretch_L";
        editorTemplate -addControl "arKitPoseNames.mouthStretch_R";
        editorTemplate -addControl "arKitPoseNames.mouthUpperUp_L";
        editorTemplate -addControl "arKitPoseNames.mouthUpperUp_R";
        
        // Nose controls
        editorTemplate -addControl "arKitPoseNames.noseSneer_L";
        editorTemplate -addControl "arKitPoseNames.noseSneer_R";
        
        // Tongue controls
        editorTemplate -addControl "arKitPoseNames.tongueOut";
    editorTemplate -endLayout;
    
    // ARKit Pose Remap Curves Section
    editorTemplate -beginLayout "ARKit Pose Remap Curves" -collapse 0;
            AEaddRampControl(($nodeName + ".browDown_L_curve"));
            AEaddRampControl(($nodeName + ".browDown_R_curve"));
            AEaddRampControl(($nodeName + ".browInnerUp_curve"));
            AEaddRampControl(($nodeName + ".browOuterUp_L_curve"));
            AEaddRampControl(($nodeName + ".browOuterUp_R_curve"));
            AEaddRampControl(($nodeName + ".cheekPuff_curve"));
            AEaddRampControl(($nodeName + ".cheekSquint_L_curve"));
            AEaddRampControl(($nodeName + ".cheekSquint_R_curve"));
            AEaddRampControl(($nodeName + ".eyeBlink_L_curve"));
            AEaddRampControl(($nodeName + ".eyeBlink_R_curve"));
            AEaddRampControl(($nodeName + ".eyeLookDown_L_curve"));
            AEaddRampControl(($nodeName + ".eyeLookDown_R_curve"));
            AEaddRampControl(($nodeName + ".eyeLookIn_L_curve"));
            AEaddRampControl(($nodeName + ".eyeLookIn_R_curve"));
            AEaddRampControl(($nodeName + ".eyeLookOut_L_curve"));
            AEaddRampControl(($nodeName + ".eyeLookOut_R_curve"));
            AEaddRampControl(($nodeName + ".eyeLookUp_L_curve"));
            AEaddRampControl(($nodeName + ".eyeLookUp_R_curve"));
            AEaddRampControl(($nodeName + ".eyeSquint_L_curve"));
            AEaddRampControl(($nodeName + ".eyeSquint_R_curve"));
            AEaddRampControl(($nodeName + ".eyeWide_L_curve"));
            AEaddRampControl(($nodeName + ".eyeWide_R_curve"));
            AEaddRampControl(($nodeName + ".jawForward_curve"));
            AEaddRampControl(($nodeName + ".jaw_L_curve"));
            AEaddRampControl(($nodeName + ".jawOpen_curve"));
            AEaddRampControl(($nodeName + ".jaw_R_curve"));
            AEaddRampControl(($nodeName + ".mouthClose_curve"));
            AEaddRampControl(($nodeName + ".mouthDimple_L_curve"));
            AEaddRampControl(($nodeName + ".mouthDimple_R_curve"));
            AEaddRampControl(($nodeName + ".mouthFrown_L_curve"));
            AEaddRampControl(($nodeName + ".mouthFrown_R_curve"));
            AEaddRampControl(($nodeName + ".mouthFunnel_curve"));
            AEaddRampControl(($nodeName + ".mouth_L_curve"));
            AEaddRampControl(($nodeName + ".mouthLowerDown_L_curve"));
            AEaddRampControl(($nodeName + ".mouthLowerDown_R_curve"));
            AEaddRampControl(($nodeName + ".mouthPress_L_curve"));
            AEaddRampControl(($nodeName + ".mouthPress_R_curve"));
            AEaddRampControl(($nodeName + ".mouthPucker_curve"));
            AEaddRampControl(($nodeName + ".mouth_R_curve"));
            AEaddRampControl(($nodeName + ".mouthRollLower_curve"));
            AEaddRampControl(($nodeName + ".mouthRollUpper_curve"));
            AEaddRampControl(($nodeName + ".mouthShrugLower_curve"));
            AEaddRampControl(($nodeName + ".mouthShrugUpper_curve"));
            AEaddRampControl(($nodeName + ".mouthSmile_L_curve"));
            AEaddRampControl(($nodeName + ".mouthSmile_R_curve"));
            AEaddRampControl(($nodeName + ".mouthStretch_L_curve"));
            AEaddRampControl(($nodeName + ".mouthStretch_R_curve"));
            AEaddRampControl(($nodeName + ".mouthUpperUp_L_curve"));
            AEaddRampControl(($nodeName + ".mouthUpperUp_R_curve"));
            AEaddRampControl(($nodeName + ".noseSneer_L_curve"));
            AEaddRampControl(($nodeName + ".noseSneer_R_curve"));
            AEaddRampControl(($nodeName + ".tongueOut_curve"));        
    editorTemplate -endLayout;
    
    // Suppress any remaining attributes
    editorTemplate -addExtraControls;
    editorTemplate -endScrollLayout;
}
"""
mel.eval(MEL_AE_TEMPLATE)


# ============================================================================
# PLUGIN CODE
# ============================================================================


nodeName = "MocapDataReaderWithCurve"
nodeId = OpenMaya.MTypeId(0x00136591)

class MocapDataReader(OpenMayaMPx.MPxNode):
    kAuthor = "Chayan Vinayak"
    kVersion = '1.0'

    enabled = OpenMaya.MObject()
    outputZeroAtZeroFrame = OpenMaya.MObject()
    currentFrame = OpenMaya.MObject()
    frameOffset = OpenMaya.MObject()
    filePath = OpenMaya.MObject()
    poseLerp = OpenMaya.MObject()
    poseRemapRange     = OpenMaya.MObject()
    arkitPoseWeights = OpenMaya.MObject()
    arkitPoseRemapCurves = OpenMaya.MObject()
    
    __tempLerp__ = OpenMaya.MFloatVector()
    fileData = ""
    framebyframeData = ""
    currentFilePath = ""
    
    # 1. Constructor
    def __init__(self):
        OpenMayaMPx.MPxNode.__init__(self)

    def readFile(self, filePath):
        try:
            fileHandle = open(filePath, 'r')
            self.fileData = fileHandle.read()
            fileHandle.close()
            if "\n" in self.fileData:
                self.framebyframeData = self.fileData.split("\n")
        except:
            print(sys.exc_info())


    def remapRange(self, start1, end1, start2, end2, value):
        # if value <= start1:
        #     return start2
        # elif value >= end1:
        #     return end2        
        t = (value - start1) / (end1 - start1)
        return start2 + (end2 - start2) * t


        
    def postConstructor(self):
        thisObj = self.thisMObject()
        fnNode = OpenMaya.MFnDependencyNode( thisObj )
        #fnNode.setName('jiggleShape#')
        
        # Connect time1.outTime to MoCapDataReader.currentFrame
        mPlug_currentFrame = fnNode.findPlug('currentFrame')
        timeDepNode = OpenMaya.MItDependencyNodes( OpenMaya.MFn.kTime )
        if not timeDepNode.isDone():
            timeObj = timeDepNode.thisNode()
            fnNode.setObject(timeObj)
            outTimePlug = fnNode.findPlug('outTime')
            dgMod = OpenMaya.MDGModifier()
            dgMod.connect(outTimePlug, mPlug_currentFrame)
            dgMod.doIt()
        else:
            print('Cannot find time node in the scene.')

        # set default value of Curve to 1 at pos 0
        try:
            thisNode = self.thisMObject()

            fnNode = OpenMaya.MFnDependencyNode()
            fnNode.setObject(thisNode)  # Important fix

            compoundPlug = fnNode.findPlug("arKitPoseCurves")

            if compoundPlug.isCompound:
                for i in range(compoundPlug.numChildren()):
                    childPlug = compoundPlug.child(i)
                    try:
                        rampAttr = OpenMaya.MRampAttribute(childPlug)

                        pos = OpenMaya.MFloatArray()
                        val = OpenMaya.MFloatArray()
                        interp = OpenMaya.MIntArray()

                        pos.append(1.0)
                        val.append(1.0)
                        interp.append(OpenMaya.MRampAttribute.kSpline)
                        rampAttr.setValueAtIndex(1.0,0)

                    except RuntimeError as e:
                        OpenMaya.MGlobal.displayWarning(f"Ramp setup failed on {childPlug.name()}: {e}")

        except Exception as e:
            OpenMaya.MGlobal.displayError(f"postConstructor error: {e}")


            
    def compute(self, plug, dataBlock):
        #print(plug.name())
        # if plug != self.arkitPoseWeights:
        #     return OpenMaya.kUnknownParameter

        enabled = dataBlock.inputValue(MocapDataReader.enabled).asBool()
        outputZeroAtZeroFrame = dataBlock.inputValue(MocapDataReader.enabled).asBool()
        if not enabled:
            return

        currentFrame = dataBlock.inputValue(MocapDataReader.currentFrame).asTime().value()
        frameOffset = dataBlock.inputValue(MocapDataReader.frameOffset).asInt()
        filePath = dataBlock.inputValue(MocapDataReader.filePath).asString()

        if filePath != self.currentFilePath or not self.fileData:
            print("Read")
            self.readFile(filePath)
            self.currentFilePath = filePath

        currentFrame = int(currentFrame)
        offseted_frame = currentFrame - int(frameOffset)
        remapRangeMax = 1.0
        # Each line is data for a frame 
        # line contains the value of all the poses separated by ","
        # line1 (frame 1 data) = pose1, pose2, pose3, ....
        # line2 (frame 2 data) = pose1, pose2, pose3, ....
        if outputZeroAtZeroFrame and currentFrame <= 0:
            # for i in range(arrayDataHandle_poseLerp.elementCount()):
            #     arrayDataHandle_poseLerp.jumpToArrayElement(i)
            #     arrayDataHandle_poseLerp.outputValue().setDouble(float(0))
            dataBlock.setClean(plug)
            return
        if offseted_frame >= 0 and len(self.framebyframeData) > 0 and offseted_frame < len(self.framebyframeData):
            frameData = self.framebyframeData[offseted_frame]
            # if outputZeroAtZeroFrame and currentFrame == 0:
            #         for i in range(arrayDataHandle_poseLerp.elementCount()):
            #         arrayDataHandle_poseLerp.jumpToArrayElement(i)
            #         arrayDataHandle_poseLerp.outputValue().setDouble(float(0))
            #     dataBlock.setClean(plug)

            if frameData:
                poseWeightsArray = frameData.split(",")
                setArKitPoseCompoundAttrValue(self.thisMObject(), poseWeightsArray, dataBlock, MocapDataReader.arkitPoseWeights, MocapDataReader.arkitPoseRemapCurves)  
                dataBlock.setClean(plug)

        
def createArKitPoseWeightsCompoundAttr(array, compound_name, attr_type=OpenMaya.MFnNumericData.kDouble):
    """
    Creates a compound attribute with child attributes based on an input array.
    
    Args:
        array (list): Input array to determine the number and names of child attributes
        compound_name (str): Long name of the compound attribute
        compound_short_name (str): Short name of the compound attribute
        attr_type (int): Maya numeric data type (default: kFloat)
        
    Returns:
        MObject: The created compound attribute
    """
    # Initialize attribute creators
    nAttr = OpenMaya.MFnNumericAttribute()
    cAttr = OpenMaya.MFnCompoundAttribute()
    
    # Create compound attribute
    compound_attr = cAttr.create(compound_name, compound_name)
    cAttr.setWritable(False)
    cAttr.setStorable(False)
    cAttr.setReadable(True)
    cAttr.setChannelBox(True)
    cAttr.setCached(False)
    
    # Create child attributes based on array elements
    for i, element in enumerate(array):
        # Use element as attribute name (or index if element is not a string)
        attr_name = str(element)
         
        # Create child attribute
        # No default value is given here, otherwise all the blend plugs will be set to default 
	    # whenever the dependency graph is evaluated. 
        child_attr = nAttr.create(attr_name, attr_name, attr_type)
        nAttr.setWritable(False)
        nAttr.setStorable(False)
        nAttr.setReadable(True)
        nAttr.setChannelBox(True)
        nAttr.setCached(False)
        #nAttr.setCached(True)
        
        # Add child to compound attribute
        cAttr.addChild(child_attr)
    return compound_attr


def createArKitPoseWeightsRemapCurveCompoundAttr(array, compound_name, attr_type=OpenMaya.MFnNumericData.kDouble):
    """
    Creates a compound attribute with child attributes based on an input array.
    
    Args:
        array (list): Input array to determine the number and names of child attributes
        compound_name (str): Long name of the compound attribute
        compound_short_name (str): Short name of the compound attribute
        attr_type (int): Maya numeric data type (default: kFloat)
        
    Returns:
        MObject: The created compound attribute
    """
    # Initialize attribute creators
    rampAttr = OpenMaya.MRampAttribute()

    cAttr = OpenMaya.MFnCompoundAttribute()
    
    # Create compound attribute
    compound_attr = cAttr.create(compound_name, compound_name)
    cAttr.setWritable(True)     # Can receive input connections
    cAttr.setReadable(True)     # Can be read in compute()
    cAttr.setStorable(True)     # Save with scene
    cAttr.setKeyable(False)     # Usually False for compounds
    cAttr.setConnectable(True)  # Allow connections
    cAttr.setCached(True) 
    
    # Create child attributes based on array elements
    for i, element in enumerate(array):
        # Use element as attribute name (or index if element is not a string)
        attr_name = str(element)
         
        # Create child attribute
        # No default value is given here, otherwise all the blend plugs will be set to default 
	    # whenever the dependency graph is evaluated. 
        
        child_attr = rampAttr.createCurveRamp(attr_name + "_curve", attr_name + "_curve")
        rampAttrFn = OpenMaya.MFnAttribute(child_attr)
        # If a rampAttribute is set as setChannelBox(True)
        # Maya will not create its Ramp Control in Attribute Editor
        #rampAttrFn.setChannelBox(True)
        rampAttrFn.setWritable(True)
        rampAttrFn.setStorable(True)
        rampAttrFn.setReadable(True)
        rampAttrFn.setKeyable(True)
        rampAttrFn.setCached(True)
        rampAttrFn.setHidden(False)
        
        # Add child to compound attribute
        cAttr.addChild(child_attr)
    
    return compound_attr

def GetValueFromRampCurve(rampAttr, samplePosition):
    util = OpenMaya.MScriptUtil()
    util.createFromDouble(0.0)
    valuePtr = util.asFloatPtr()
    rampAttr.getValueAtPosition(samplePosition, valuePtr)
    return util.getFloat(valuePtr)


def setArKitPoseCompoundAttrValue(node, poseWeightsArray, dataBlock, arKitPoseCompAttr, arkitPoseCurvesCompAttr):
    try:
        # Create MFnCompoundAttribute to work with the compound attribute
        arkitPoseWeightsDataHandle = dataBlock.outputValue(arKitPoseCompAttr)
        arkitPoseCurvesDataHandle = dataBlock.inputValue(arkitPoseCurvesCompAttr)
        
        arkitPoseWeightCompAttrFn = OpenMaya.MFnCompoundAttribute(arkitPoseWeightsDataHandle.attribute())
        arkitPoseCurvesCompAttrFn = OpenMaya.MFnCompoundAttribute(arkitPoseCurvesDataHandle.attribute())

        numChildren = arkitPoseWeightCompAttrFn.numChildren()
        
        # # Verify array length matches number of children
        # if len(poseWeightsArray) != numChildren:
        #     OpenMaya.MGlobal.displayError(
        #         f"Array length ({len(poseWeightsArray)}) does not match number of child attributes ({numChildren})"
        #     )
        #     return False

        for i in range(numChildren):
            poseWeightChildAttr = arkitPoseWeightCompAttrFn.child(i)
            poseCurveChildAttr = arkitPoseCurvesCompAttrFn.child(i)
            arkitPoseWeightCompAttrFn
 
            # Clamp position to [0, 1]
            samplePosition = max(0.0, min(1.0, float(poseWeightsArray[i])))
            
            # Evaluate ramp curve
            # Create MRampAttribute directly from the child MObject and node
            # We need the node's MObject to create the ramp attribute
            rampAttr = OpenMaya.MRampAttribute(node, poseCurveChildAttr)
            
            # Sample the ramp curve
            curveValue = GetValueFromRampCurve(rampAttr, samplePosition)

            poseWeightChildPlug = arkitPoseWeightsDataHandle.child(poseWeightChildAttr)
            # print(str(curveValue[0]) + " : " + poseWeightsArray[i])
            # poseWeightChildPlug.setFloat(float(curveValue))
            poseWeightChildPlug.setFloat(float(curveValue) * float(samplePosition))
                      
        arkitPoseWeightsDataHandle.setClean()
        return True
        
    except Exception as e:
        OpenMaya.MGlobal.displayError(f"Error setting compound children: {str(e)}")
        return False
    
def nodeCreator():
    nodePrt = OpenMayaMPx.asMPxPtr(MocapDataReader())
    return nodePrt

def nodeInitializer():
    nAttr = OpenMaya.MFnNumericAttribute()
    tAttr = OpenMaya.MFnTypedAttribute()
    uAttr = OpenMaya.MFnUnitAttribute()
    
    MocapDataReader.enabled = nAttr.create("enabled", "enabled",OpenMaya.MFnNumericData.kBoolean, 0)
    nAttr.setStorable(1)
    nAttr.setKeyable(1)
    nAttr.setWritable(1)
    nAttr.setReadable(1)

    MocapDataReader.outputZeroAtZeroFrame = nAttr.create("outputZeroAtZeroFrame", "outputZeroAtZeroFrame",OpenMaya.MFnNumericData.kBoolean, 0)
    nAttr.setStorable(1)
    nAttr.setKeyable(1)
    nAttr.setWritable(1)
    nAttr.setReadable(1)

    MocapDataReader.currentFrame = uAttr.create("currentFrame", "currentF",OpenMaya.MFnUnitAttribute.kTime, 0.0)
    uAttr.setStorable(1)
    uAttr.setKeyable(1)
    uAttr.setWritable(1)
    uAttr.setReadable(1)

    MocapDataReader.frameOffset = nAttr.create("frameOffset", "offset", OpenMaya.MFnNumericData.kInt, 0)
    nAttr.setStorable(1)
    nAttr.setKeyable(1)
    nAttr.setWritable(1)
    nAttr.setReadable(1)

    MocapDataReader.filePath = tAttr.create('filePath', 'filePath', OpenMaya.MFnData.kString)
    tAttr.setWritable(True)
    tAttr.setStorable(True)
    tAttr.setReadable(True)
    tAttr.setKeyable(True)

    arKitPoseNames = [
    "browDown_L","browDown_R", "browInnerUp","browOuterUp_L","browOuterUp_R",
    "cheekPuff","cheekSquint_L","cheekSquint_R","eyeBlink_L", "eyeBlink_R", 
    "eyeLookDown_L", "eyeLookDown_R", "eyeLookIn_L", "eyeLookIn_R", "eyeLookOut_L", 
    "eyeLookOut_R", "eyeLookUp_L","eyeLookUp_R","eyeSquint_L","eyeSquint_R","eyeWide_L",
    "eyeWide_R","jawForward","jaw_L","jawOpen","jaw_R","mouthClose","mouthDimple_L",
    "mouthDimple_R","mouthFrown_L","mouthFrown_R","mouthFunnel","mouth_L","mouthLowerDown_L",
    "mouthLowerDown_R","mouthPress_L","mouthPress_R","mouthPucker","mouth_R","mouthRollLower",
    "mouthRollUpper","mouthShrugLower","mouthShrugUpper","mouthSmile_L","mouthSmile_R","mouthStretch_L",
    "mouthStretch_R","mouthUpperUp_L","mouthUpperUp_R","noseSneer_L","noseSneer_R","tongueOut"
    ]
        
    # Create dynamic compound attribute
    MocapDataReader.arkitPoseWeights = createArKitPoseWeightsCompoundAttr(
        array=arKitPoseNames,
        compound_name="arKitPoseNames",
        attr_type=OpenMaya.MFnNumericData.kFloat
    )

    MocapDataReader.arkitPoseRemapCurves = createArKitPoseWeightsRemapCurveCompoundAttr(
        array=arKitPoseNames,
        compound_name="arKitPoseCurves",
        attr_type=OpenMaya.MFnNumericData.kFloat
    )
    
    MocapDataReader.addAttribute(MocapDataReader.arkitPoseWeights)
    MocapDataReader.addAttribute(MocapDataReader.arkitPoseRemapCurves)
    MocapDataReader.addAttribute(MocapDataReader.enabled)
    MocapDataReader.addAttribute(MocapDataReader.outputZeroAtZeroFrame)
    MocapDataReader.addAttribute(MocapDataReader.currentFrame)
    MocapDataReader.addAttribute(MocapDataReader.frameOffset)
    MocapDataReader.addAttribute(MocapDataReader.filePath)
    
    # 3. Define Affects
    
    # All input attributes affects all Pose weights    
    arkitPoseWeightsFn = OpenMaya.MFnCompoundAttribute(MocapDataReader.arkitPoseWeights)
    for i in range(arkitPoseWeightsFn.numChildren()):
        childAttr = arkitPoseWeightsFn.child(i)
        MocapDataReader.attributeAffects(MocapDataReader.currentFrame, childAttr)
        MocapDataReader.attributeAffects(MocapDataReader.frameOffset, childAttr)
        MocapDataReader.attributeAffects(MocapDataReader.filePath, childAttr)
    
    # Curve of each pose affects the pose weight
    arkitPoseRemapCurvesFn =  OpenMaya.MFnCompoundAttribute(MocapDataReader.arkitPoseRemapCurves)
    for i in range(arkitPoseRemapCurvesFn.numChildren()):
        curveChildAttr = arkitPoseRemapCurvesFn.child(i)
        weightChildAttr = arkitPoseWeightsFn.child(i)
        MocapDataReader.attributeAffects(curveChildAttr, weightChildAttr)

    # MocapDataReader.attributeAffects(MocapDataReader.currentFrame, MocapDataReader.arkitPoseWeights)
    # MocapDataReader.attributeAffects(MocapDataReader.frameOffset, MocapDataReader.arkitPoseWeights)
    # MocapDataReader.attributeAffects(MocapDataReader.filePath, MocapDataReader.arkitPoseWeights)
    # MocapDataReader.attributeAffects(MocapDataReader.poseRemapRange, MocapDataReader.arkitPoseWeights)
    
    # MocapDataReader.attributeAffects(MocapDataReader.currentFrame, MocapDataReader.arkitPoseRemapCurves)
    # MocapDataReader.attributeAffects(MocapDataReader.frameOffset, MocapDataReader.arkitPoseRemapCurves)
    # MocapDataReader.attributeAffects(MocapDataReader.filePath, MocapDataReader.arkitPoseRemapCurves)
    # MocapDataReader.attributeAffects(MocapDataReader.poseRemapRange, MocapDataReader.arkitPoseRemapCurves)



def initializePlugin(mobject):
    mplugin = OpenMayaMPx.MFnPlugin(mobject, MocapDataReader.kAuthor, MocapDataReader.kVersion, '2018')
    try:
        mplugin.registerNode(nodeName, nodeId, nodeCreator, nodeInitializer)
        #mplugin.registerUI(AEMocapDataReaderWithCurveTemplate, None)
    except:
        sys.stderr.write("Failed to register node: %s" % nodeName)
        raise

# Uninitialize the script plug-in
def uninitializePlugin(mobject):
    mplugin = OpenMayaMPx.MFnPlugin(mobject)
    try:
        mplugin.deregisterNode(nodeId)
    except:
        sys.stderr.write("Failed to deregister node: %s" % nodeName)
        raise


