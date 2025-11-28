polyBezier = True
writeTangents = False

import maya.OpenMaya as OpenMaya
import maya.OpenMayaAnim as OpenMayaAnim
import maya.OpenMayaMPx as OpenMayaMPx
import math

TANGENT_THRESHOLD = 0.5

propertyTrans = ['translate', 'transform']
propertyRotate = ['rotate', 'transform.rotation']
propertyScale = ['scale', 'transform.scale']


def fps():
    fpsStr = cmds.currentUnit( query=True, time=True )
    if fpsStr == 'game':
        return 15
    elif fpsStr == 'film':
        return 24
    elif fpsStr == 'pal':
        return 25
    elif fpsStr == 'ntsc':
        return 30 
    elif fpsStr == 'show':
        return 48      
    elif fpsStr == 'palf':
        return 50
    elif fpsStr == 'ntscf':
        return 60


def FindJointsInScene():
    dagIterator = OpenMaya.MItDag( OpenMaya.MItDag.kDepthFirst,OpenMaya.MFn.kJoint)
    dagNodeFn = OpenMaya.MFnDagNode()
    jointNodes = []
    while( not dagIterator.isDone() ):            
        # Obtain the current item.
        currentObj = dagIterator.currentItem()
        # Make our dag node function set operate on the current object.
        dagNodeFn.setObject( currentObj )
        # Extract the dag node information to print.
        name = dagNodeFn.name()
        type = currentObj.apiTypeStr()
        path = dagNodeFn.fullPathName()
        print type + " : " + path
        jointNodes.append(currentObj)
        dagIterator.next()
    return jointNodes


dagIterator = OpenMaya.MItDag( OpenMaya.MItDag.kDepthFirst,OpenMaya.MFn.kJoint)
dagNodeFn = OpenMaya.MFnDagNode()
jointNodes = []
while( not dagIterator.isDone() ):            
    # Obtain the current item.
    currentObj = dagIterator.currentItem()
    # Make our dag node function set operate on the current object.
    dagNodeFn.setObject( currentObj )
    # Extract the dag node information to print.
    name = dagNodeFn.name()
    type = currentObj.apiTypeStr()
    path = dagNodeFn.fullPathName()
    print type + " : " + path
    jointNodes.append(currentObj)

    dagIterator.next()

print "\n"
animCurves = []    
jointKeys = {}

def FindValueOfPropertyAtTime(time, mPlugNode, unit, propertyName):
    timeval = OpenMaya.MTime(time)
    OpenMaya.MGlobal.viewFrame(timeval)

    if "rotate" in propertyName:
        # Radian to degree
        keyValue = mPlugNode.asFloat()#math.degrees(mPlugNode.asFloat())
        keyValue = round(keyValue, 4)
    else:
        keyValue = round(mFnAnimCurve.value(i)/unit, 4)
        
    return keyValue

    

# -- Joints
for jointNode in jointNodes:
    attributes = ["translateX","translateY", "translateZ","rotateX","rotateY","rotateZ","scaleX","scaleY","scaleZ"]
    mFnDependNode = OpenMaya.MFnDependencyNode(jointNode)
    jointName = mFnDependNode.name()
    
    jointKeys[jointName] = []
    
    attribs = {}
    # Attributes 
    for attrib in attributes: 
        mPlug = mFnDependNode.findPlug(attrib)
        mPlugArray = OpenMaya.MPlugArray()
        mPlug.connectedTo(mPlugArray,True,False)
        mAnimCurve=""
        value = mPlug.asDouble()
        mFnAnimCurve = OpenMayaAnim.MFnAnimCurve()
        
         
        # If animation curve is already attached to plug then use it for keying
        if mPlugArray.length() > 0:
            if not mPlugArray[0].node().apiTypeStr() == None:
                if "kAnimCurve" in mPlugArray[0].node().apiTypeStr():
                    mFnAnimCurve.setObject(mPlugArray[0].node())
                    animCurves.append(mFnAnimCurve)
                    
                    #print "Anim Curve Exists : "+ mFnAnimCurve.name() + " : " + "Num Keys " + str(mFnAnimCurve.numKeyframes())
                    numKeys = mFnAnimCurve.numKeyframes()
                    mscriptUtil = OpenMaya.MScriptUtil()
                    
                    tangentInMAngle = OpenMaya.MAngle()
                    tangentInWeightPtr = mscriptUtil.asDoublePtr()
                    tangentOutMAngle = OpenMaya.MAngle()
                    tangentOutWeightPtr = mscriptUtil.asDoublePtr()
                    
                    mscriptUtil_tangInX = maya.OpenMaya.MScriptUtil()
                    tangentIn_x_ptr = mscriptUtil_tangInX.asFloatPtr()
                    mscriptUtil_tangInY = maya.OpenMaya.MScriptUtil()
                    tangentIn_y_ptr = mscriptUtil_tangInY.asFloatPtr()
                    mscriptUtil_tangOutX = maya.OpenMaya.MScriptUtil()
                    tangentOut_x_ptr = mscriptUtil_tangOutX.asFloatPtr()
                    mscriptUtil_tangOutY = maya.OpenMaya.MScriptUtil()
                    tangentOut_y_ptr = mscriptUtil_tangOutY.asFloatPtr()
                    
                    scriptUtil = OpenMaya.MScriptUtil()
                    curveWeightPtr = scriptUtil.asDoublePtr()
                    
                    keyTimeTangentValues = []
                    for i in xrange(numKeys):
                        
                        mFnAnimCurve.getTangent(i, tangentInMAngle, tangentInWeightPtr, True)
                        mFnAnimCurve.getTangent(i, tangentOutMAngle, tangentOutWeightPtr, False)
                        
                        mFnAnimCurve.getTangent(i, tangentIn_x_ptr, tangentIn_y_ptr, True)
                        mFnAnimCurve.getTangent(i, tangentOut_x_ptr, tangentOut_y_ptr, False)
                        
                        tangentInAngle = round(tangentInMAngle.asRadians() , 4)
                        tangentOutAngle = round(tangentOutMAngle.asRadians() , 4)
                        tangentInWeight = scriptUtil.getDouble(tangentInWeightPtr)
                        tangentOutWeight = scriptUtil.getDouble(tangentOutWeightPtr)
                        
                        tangentIn_xy = [mscriptUtil_tangInX.getFloat(tangentIn_x_ptr), mscriptUtil_tangInY.getFloat(tangentIn_y_ptr)]
                        tangentOut_xy = [mscriptUtil_tangOutX.getFloat(tangentOut_x_ptr), mscriptUtil_tangOutY.getFloat(tangentOut_y_ptr)]
                        
                        #print str(tangentInAngle) + " : " + str(tangentOutAngle) + " - " + str(round(tangentInWeight,4)) + " : " + str(round(tangentOutWeight,4)) + " : " + str(tangentIn_xy) + " : " + str(tangentOut_xy)
                        
                        unit = 1
                        keyValue = None
                        keyTime = mFnAnimCurve.time(i).value()
                        if (keyTime > lastKeyFrame):
                            lastKeyFrame = keyTime
                        if "rotate" in mFnAnimCurve.name():
                            # Radian to degree
                            keyValue = mFnAnimCurve.value(i)#math.degrees(mFnAnimCurve.value(i))
                            keyValue = round(keyValue, 4)
                            #print mFnAnimCurve.name() + " : " + str(keyValue)
                        else:
                            keyValue = round(mFnAnimCurve.value(i)/unit, 4)
                            
                        if polyBezier: 
                            if i == 0 and not keyTime == 0:
                                keyValueAtZero = round(FindValueOfPropertyAtTime(0, mPlugArray[0], unit, mFnAnimCurve.name()), 4)
                                keyTimeTangentValues.append([0, keyValueAtZero])
                            
                        keyTimeTangentValues.append([keyTime, keyValue, tangentInAngle, tangentOutAngle, tangentInWeight, tangentOutWeight, tangentIn_xy, tangentOut_xy])
                        
                                                
                    attribs[mFnAnimCurve.name()] = keyTimeTangentValues
    jointKeys[jointName] = attribs
       
    print "\n"
print "\n\n\n"

# Require timeline value

scriptOutput = ""


jointsAdded = []
scriptJointNode = ""
sceneHierarchy  =  "var Scene = require(\'Scene\');\n"
sceneHierarchy +=  "var Animation = require(\'Animation\');\n"
sceneHierarchy +=  "var device = Scene.root.child('Device');\n"
sceneHierarchy += "var camera = device.child('Camera');\n"
sceneHierarchy += "var focalDistance = camera.child('Focal Distance');\n" 


for jointNode in jointNodes:
    dagNodeFn.setObject(jointNode)
    path = dagNodeFn.fullPathName()
    jointNames = path.split("|")
    # First element is always empty
    jointNames.pop(0)
    if len(jointNames) == 1:
        sceneHierarchy += "var " + jointNames[0] + " = focalDistance.find(\"" + jointNames[0] + "\");\n"
        jointsAdded.append(jointNames[0])
    else:
        for i in xrange(len(jointNames) - 1):
            if not jointNames[i + 1] in jointsAdded:
                if jointNames[i] == jointNames[0]:
                    sceneHierarchy += "var " + jointNames[i + 1] + " = " + jointNames[i] + ".find(\"" + jointNames[i + 1] + "\");\n"
                else:
                    sceneHierarchy += "var " + jointNames[i + 1] + " = " + jointNames[i] + ".child(\"" + jointNames[i + 1] + "\");\n"
                jointsAdded.append(jointNames[i + 1])
        
     
lastKeyFrame = 0;
for key,val in jointKeys.items():
    for key1,val1 in val.items():
        if len(val1) > 1:

            
            if not polyBezier:
                scriptJointNode = "var " + str(key1) + " = Animation.samplers.sequence({\n"
                scriptJointNode += "    samplers:\n"
                scriptJointNode += "    [\n"
                
                knots = [0]
                countKeys = 0
                currentKey = 0
                for i in xrange(len(val1) -1 ):
                        #if not val1[currentKey][1] == val1[i + 1][1]: 
                        
                        frameNum = float(val1[i + 1][0]);
                        if frameNum > lastKeyFrame:
                            lastKeyFrame = frameNum
                        
                        timeInSec = round(frameNum / float(fps()), 2)
                        knots.append(timeInSec)
                        
                        tangentValues = [val1[currentKey][2],val1[i+1][2]]
                        
                        animationType = "easeInOutQuad"
                        if tangentValues[0] > TANGENT_THRESHOLD and tangentValues[1] > TANGENT_THRESHOLD:
                            animationType = "linear"
                        elif tangentValues[0] > TANGENT_THRESHOLD and tangentValues[1] < TANGENT_THRESHOLD:
                            animationType = "easeOutSine"
                        elif tangentValues[0] < TANGENT_THRESHOLD and tangentValues[1] > TANGENT_THRESHOLD:
                            animationType = "easeInSine"
                        scriptJointNode += "        Animation.samplers." + animationType + "( " + str(val1[currentKey][1]) + ", " + str(val1[i + 1][1]) +" ),\n"
                        countKeys +=1
                        currentKey = i + 1
                            
                scriptJointNode.rstrip(",")
                scriptJointNode += "    ],\n"
                scriptJointNode += "    knots: " + str(knots) + " \n"
                scriptJointNode += "});\n"
            else:
          
                uniqueKeys = []
                knots = []
                currentKey = None
                countKeys = 0
                tangents = []
                for i in xrange(len(val1)):
                    # if there are muliple keys for the same value
                    # then accept first and last keys and ignore all the intermediate keys.
                    #if not (currentKey == val1[i] and len(val1) <= i+1 and val1[i+1] == val[i]):
                    #[keyTime, keyValue, tangentInAngle, tangentOutAngle, tangentInWeight, tangentOutWeight]
                    
                    frameNum = float(val1[i][0]);
                    if frameNum > lastKeyFrame:
                        lastKeyFrame = frameNum
                    
                    timeInSec = round(frameNum / float(fps()), 2)
                    knots.append(timeInSec)
                    
                    #tangentOutAngle = val1[i][3]
                    #tangentOutWeight =  round(val1[i][5], 4)
                    
                    if (len(val1[i]) > 2): 
                        tangentOutAngle = val1[i][3] 
                        tangentOutWeight =  round(val1[i][5], 4) 
                         
                        tangentIn_xy = val1[i][6] 
                        tangentOut_xy = val1[i][7] 
                         
                        tangent_y_by_x = tangentIn_xy[1]#/tangentIn_xy[0] 
                        #print str(tangentIn_xy[1]) + " : " + str(tangentIn_xy[0]) 
      
                        tangents.append(tangent_y_by_x) 
                    else: 
                        # no tangent info 
                        tangents.append(0) 
                    #sinTheta = round(math.sin(tangentOutAngle), 4) 
                    #cosTheta = round(math.cos(tangentOutAngle), 4) 
                    #tangents.append(math.cos(tangentOutAngle) * tangentOutWeight)
                    
                    #tangents.append([cosTheta, sinTheta])
                    #tangents.append(val1[i][3])
                    uniqueKeys.append(val1[i][1])
                    countKeys +=1
                    currentKey = val1[i]
                keyString = ""
                for i in uniqueKeys:
                    keyString += str(i) + ","
                keyString = keyString.rstrip(",")
                scriptJointNode = "var " + str(key1) + " = Animation.samplers.polybezier" + "({ \n" 
                                        
                #scriptJointNode.rstrip(",")
                scriptJointNode += "    keyframes: [" + keyString + "], \n"
                if writeTangents:
                    scriptJointNode += "    knots: " + str(knots) + ", \n"
                    scriptJointNode += "    tangents: " + str(tangents) + " \n"
                else:
                    scriptJointNode += "    knots: " + str(knots) + " \n"
                scriptJointNode += "});\n"

            
            attributeName = key1.rsplit("_",1)[1]
            property = attributeName[:-1]

            if property == propertyTrans[0]:
                property = propertyTrans[1]
                axis = attributeName[-1]
                scriptJointNode += key + "." + property + "."+ axis.lower() +" = Animation.animate(driver, " + str(key1) + ");\n\n"
                
            elif property == propertyRotate[0]:
                property = propertyRotate[1]
                axis = attributeName[-1]
                propertyAndAxis = property + axis
                scriptJointNode += key + "." + propertyAndAxis +" = Animation.animate(driver, " + str(key1) + ");\n\n"
                
            elif property == propertyScale[0]:
                property = propertyScale[1]
                axis = attributeName[-1]
                propertyAndAxis = property + axis
                scriptJointNode += key + "." + propertyAndAxis +" = Animation.animate(driver, " + str(key1) + ");\n\n"
            
            if countKeys > 0:
                lastKeyTimeInSec = int((lastKeyFrame/fps()) * 1000)
                scriptOutput += "var driver = Animation.timeDriver({durationMilliseconds : animDuration" + ", loopCount : Infinity});\n"
                scriptOutput += scriptJointNode
                
scriptOutput = "var animDuration = "+ str(lastKeyTimeInSec) + " ;\n" + sceneHierarchy + scriptOutput
scriptOutput += "\ndriver.start();\n"
print scriptOutput


