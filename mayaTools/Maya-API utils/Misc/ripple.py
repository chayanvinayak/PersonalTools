'''
What is a deformer node 
 
A DG node that takes one or more than one geometry as an input and apply a deformation algorithm on the input information 
and outputs the result of the algorithm .
The result might be in the form of change of vertex positions, CVs or normals etc.

What makes Deformer node different from a Custom DG node ?

 - Deformer node unlike Custom DG-node comes with some already existing attributes.
     - Input (Array of Inputs )
       which contains InputGeometry 
     - outputgeometry ( Array of Inputs )
     - weightList ( Array of Inputs )
     - envelope

 - and some already existing functions 
     - compute() 
     - and empty deform() 

'''
import sys
import maya.OpenMaya as OpenMaya
import maya.OpenMayaMPx as OpenMayaMPx
import math

nodeName = "RippleDeformer"
nodeId = OpenMaya.MTypeId(0x101fff)


class Ripple(OpenMayaMPx.MPxDeformerNode):  
    '''
    Like we inherited MPxCommand Class for creating MEL Commands
                      MPxNode Class for creating Custom/ DG Node
    We are inheriting MPxDeformerNode form creating Deformer

    '''  
    amplitudeValue = OpenMaya.MObject()
    #collideMatrix = OpenMaya.MObject()
    displace = OpenMaya.MObject()


    def __init__(self):
        OpenMayaMPx.MPxDeformerNode.__init__(self)
  
    def deform(self,dataBlock,geoIterator,matrix,geometryIndex):
        
        '''
        Explanation : Step 2
        
        We will get the MObject handle of input attribute of the node same way we we got the handle of outputGeom.        
        '''
        
        input = OpenMayaMPx.cvar.MPxDeformerNode_input
        dataHandleInputArray = dataBlock.inputArrayValue(input)
        dataHandleInputArray.jumpToElement(geometryIndex)
        dataHandleInputElement = dataHandleInputArray.inputValue()
        
        inputGeom = OpenMayaMPx.cvar.MPxDeformerNode_inputGeom        
        dataHandleInputGeom = dataHandleInputElement.child(inputGeom)
        inMesh = dataHandleInputGeom.asMesh()
        
        
        
        '''
        
        Deformer Nodes are very computation heavy Nodes, we would try to optimize the operations of this node as much as possible.
        
        One of the tricks we can do here is :
        
        Compute () : We know that compute function does all the calculations for a node, its a processing core of a node.
        with that :
        
        compute function also ensures that the data of the plug is updated or not , in other words plug is clean or dirty
        and then the dependency graph evaluation occurs.
        
        The point where compute() function ensures the plug is clean or dirty is :
        MDataBlock.inputValue()
        MArrayDataHandle.inpurArrayValue()
        
        
        so whenever we get data from dataBlock as input : it checks the plug is clean or dirty and 
                                                           if the plug is dirty, Dependency graph evaluation will occur
        give example of Black Board.
                                                           
        only difference between :
        MDataBlock.inputValue() and MDataHandle.outputValue() is that 
        
        in 
        MDataBlock.outputValue() = No dependency Graph Evaluation Occurs
        and in
        MDataBlock.inputValue() = Dependency Graph Evaluation Occurs.
        
        So far when have written our own Compute() in which we did some computation and then we set the plug as clean.
        
        But in this case we are already getting the compute node which has these instructions to verify the plug and evaluating the dependency graph
        so why re-evaluate the Dependency graph 

        and to prevent recomputation or re-evaluation we will change the inputArrayValue and inputValue to outputArrayValue and outputValue.
        
        '''
        '''
        input = OpenMayaMPx.cvar.MPxDeformerNode_input
        dataHandleInputArray = dataBlock.outputArrayValue(input)
        dataHandleInputArray.jumpToElement(geometryIndex)
        dataHandleInputElement = dataHandleInputArray.outputValue()         
        
        inputGeom = OpenMayaMPx.cvar.MPxDeformerNode_inputGeom        
        dataHandleInputGeom = dataHandleInputElement.child(inputGeom)
        inMesh = dataHandleInputGeom.asMesh()
        '''
        if inMesh.isNull():
            return OpenMaya.kSuccess;

        
        # Envelope Attribute
        envelope = OpenMayaMPx.cvar.MPxDeformerNode_envelope
        dataHandleEnvelope = dataBlock.inputValue(envelope)
        envelopeValue = dataHandleEnvelope.asFloat()        

        # Weight Attribute
        envelope = OpenMayaMPx.cvar.MPxDeformerNode_envelope
        dataHandleEnvelope = dataBlock.inputValue(envelope)
        envelopeValue = dataHandleEnvelope.asFloat()   
        
        # Amplitude Attribute 
        dataHandleAmplitudeValue = dataBlock.inputValue(Ripple.amplitudeValue)
        amplitudeValue = dataHandleAmplitudeValue.asFloat()
        
        # Displace Attribute
        dataHandleDisplaceValue = dataBlock.inputValue(Ripple.displace)
        displaceValue = dataHandleDisplaceValue.asFloat()
        
        mFloatVectorArray_normals = OpenMaya.MFloatVectorArray()
        mFnMesh = OpenMaya.MFnMesh(inMesh)
        #mFnMesh.getPoints(mPointArrayAttachedMesh)
        mFnMesh.getVertexNormals( False, mFloatVectorArray_normals, OpenMaya.MSpace.kTransform )     
        
            
        '''
        if not inMesh:
            return OpenMaya.kUnknownParameter  
        '''
        while( not geoIterator.isDone() ):  
            '''
            iterator is working on outPut Mesh          
            '''
            pointPosition = geoIterator.position()
            ''' following command returns MVector'''
            #outMeshPoint = mPointArraySourceMesh[geoIterator.index()] - outMeshPoint
            #weight = self.weightValue(dataBlock,geometryIndex,geoIterator.index())
            #normal = OpenMaya.MVector(mFloatVectorArray_normals[geoIterator.index()])
            #newPosition = (pointPosition  + ( normal * amplitudeValue * envelopeValue ))  + math.sin(geoIterator.index() + displaceValue)

            pointPosition.x = pointPosition.x + ( math.sin(geoIterator.index()+displaceValue) * mFloatVectorArray_normals[geoIterator.index()].x * amplitudeValue * envelopeValue)
            pointPosition.y = pointPosition.y + ( math.sin(geoIterator.index()+displaceValue) * mFloatVectorArray_normals[geoIterator.index()].y * amplitudeValue * envelopeValue)
            pointPosition.z = pointPosition.z + ( math.sin(geoIterator.index()+displaceValue) * mFloatVectorArray_normals[geoIterator.index()].z * amplitudeValue * envelopeValue)
            geoIterator.setPosition(pointPosition)
            geoIterator.next()
        #geoIterator.setAllPositions(mPointArrayOutputMesh)
        

     
def deformerCreator():
    nodePtr = OpenMayaMPx.asMPxPtr(Ripple())
    return nodePtr

def nodeInitializer():
    
    '''
    Explanation : Step 1 
    
    MFnAttribute - as the name states its a function set that works on Attributes. ( Dependency Nodes )
    
    http://docs.autodesk.com/MAYAUL/2013/ENU/Maya-API-Documentation/index.html?url=cpp_ref/class_m_fn_attribute.html,topicNumber=cpp_ref_class_m_fn_attribute_html
    
    MFnNumericAttribute() - In the previous example we have used MFnNumericAttribute() which is a function set of the Attributes which store numeric values.
    '''
    
    mFnAttr = OpenMaya.MFnNumericAttribute()
    
    '''
    Now we will create our AMPLITUDE attribute of the node which will be a numeric type attribute.
    
    '''
    Ripple.amplitudeValue = mFnAttr.create("amplitudeValue", "amplitudeVal", OpenMaya.MFnNumericData.kFloat, 0.0)
    '''
    By Default Attributes are : 
    -Readable.
    -Writable.
    -Connectable.
    -Storable.
    -Cached.
    -Not keyable.
    -Not hidden.   
    
    You can see the complete list here :
    http://docs.autodesk.com/MAYAUL/2013/ENU/Maya-API-Documentation/index.html?url=cpp_ref/class_m_fn_attribute.html,topicNumber=cpp_ref_class_m_fn_attribute_html
    
    so in this example we are not going to use 
    
    setReadable(1)
    setWritable(1) - because by default these both properties are true, in the previous example I showed it to you so that you can understand these properties.
    
    AMPLITUDE is going to be an input attribute so 
    
    we want to make it : keyable   
    we want to set the range of this between 0-1.    
    '''
    mFnAttr.setKeyable(1)
    mFnAttr.setMin(0.0) 
    mFnAttr.setMax(1.0)


    '''
    We want to create DISPLACE attribute which is alos a numeric type attribute.
    
    we want to make it : keyable   
    we want to set the range of this between 0-10.    
    '''

    Ripple.displace = mFnAttr.create("displace", "disp", OpenMaya.MFnNumericData.kFloat, 0.0)
    mFnAttr.setKeyable(1)
    mFnAttr.setMin(0.0) 
    mFnAttr.setMax(10.0)
    
    '''
    Now, we will attach teh attributes to the node by using "addAttribute()"    
    
    '''
    Ripple.addAttribute(Ripple.amplitudeValue)
    Ripple.addAttribute(Ripple.displace)    
    
    '''
    Then we will design the circuitry of the node.
    
    At this point we know that Deform node/MPxDeformerNode comes with couple of attributes and one of them is the
    outputGeom
    
    How we can use that attribute which comes with the node 
    
    if we will write :    
    Ripple.outputGeom = mFnAttr.create()    
    Maya will think that its a user-defined or user-created attribute.
    
    The attributes that come with the Deformer Node can be accessed through SWIG : "Simplified Wrapper Interface Generator" are the tools that allow developer to wrap C/C++ functions with scripting languages.
    
    We will have to use SWIG/SWIG-generated variables because thats the way Autodesk has implemented the access of there built-in attributes in Python.
    
    OpenMayaMPx.cvar.MPxDeformerNode_outputGeom will return MObj of the "outputGeom" attribute
    
    run Maya and give example 
    mObj = OpenMayaMPx.cvar.MPxDeformerNode_envelope
    mObj.apiTypeStr()

    '''
    
    outputGeom = OpenMayaMPx.cvar.MPxDeformerNode_outputGeom
    
    '''
    As we the have Mobj   of "outputGeom" node 
    We can design the circuitry of the node.
    
    '''
    Ripple.attributeAffects(Ripple.amplitudeValue, outputGeom)  
    Ripple.attributeAffects(Ripple.displace, outputGeom)  

    
def initializePlugin(mobject):
    mplugin = OpenMayaMPx.MFnPlugin(mobject,"Chayan Vinayak","1.08")
    try:
        '''
        If we take a look at the definition of the registerNode()
        http://docs.autodesk.com/MAYAUL/2013/ENU/Maya-API-Documentation/index.html?url=cpp_ref/class_m_fn_plugin.html,topicNumber=cpp_ref_class_m_fn_plugin_html
        
        we see that its takes an argument which defines MPxNode type and the default value of it is : MPxNode.kDependNode
        
        but in this case we can not use default value because we are not creating a Dependency Node but we are creating a Deform Node instead.
        
        so we will pass an extra argument which "OpenMayaMPx.MPxNode.kDeformerNode"
        
        '''
        mplugin.registerNode(nodeName, nodeId, deformerCreator, nodeInitializer,OpenMayaMPx.MPxNode.kDeformerNode)
        #OpenMaya.MGlobal.executeCommand( "makePaintable -attrType multiFloat -sm deformer "+nodeName+" weights;" );
        # API equivalent 
        #mDgMod = OpenMaya.MDGModifier()
        #mDgMod.commandToExecute("makePaintable -attrType multiFloat -sm deformer "+nodeName+" weights;" )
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




