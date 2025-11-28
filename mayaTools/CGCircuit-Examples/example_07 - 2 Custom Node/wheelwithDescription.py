'''
What is custom node or DG node ?
Any node of Dependency Graph that has an ability of perform computation is a DG-node

Maya Node is composed of four parts : 
1. Arrtibutes
2. Plugs  - pointers to attributes.
3. Data block and 
4. Data Handles - pointers to data block

DataBlock hold the data of the node. Node doesn't hold the data for itself.


'''






















import sys
import maya.OpenMaya as OpenMaya
import maya.OpenMayaMPx as OpenMayaMPx

'''
OpenMayaMPx : MPx stands for Maya Proxies. OpenMayaMPx are the API classes designed for the cases in which user designs 
their own objects types such as commands, nodes or any other type of plugin 
'''

nodeName = "WheelNode"
nodeId = OpenMaya.MTypeId(0x100fff)
'''
Node Id is used to define a unique id that defines the node.

MTypeId : In Maya each type of object has a unique id 

eg: lights have an id.
    Transform nodes have different id
    Shape nodes have different id
    
so when we create a new node we have to define a unique id to it so that 
Maya can maintain that internally

'''

class WheelNode(OpenMayaMPx.MPxNode):
    '''
     - For creating a command we derived our class from OpenMayaMPx.MPxCommand
     - Here for creating custom nodes we will derive our class from OpenMayaMpx.MPxNode
    
        class DerivedClassName(BaseClassName):
        <statement-1>
        .
        .
        .
        <statement-N>
    '''
    '''
    Formula :
    rotate =  translate / (2 x 3.14 x radius) x -360;
    
              translate
    rotate = ----------  x (- 360)
             ( 2 x pie x r)
    
    Based on the formula, there are 3 variables that we need :
    Radius - Input
    Translate - Input
    Rotate - OutPut
    
    '''
    
    inRadius = OpenMaya.MObject()
    inTranslate = OpenMaya.MObject()
    outRotate = OpenMaya.MObject()
    
    ''' explain follwoing two functions later '''
	# 1. Constructor
    def __init__(self):
		OpenMayaMPx.MPxNode.__init__(self)    

        
        
        
    def compute(self, plug, dataBlock):
        
        ''' so when you designed the circuitry of the node using 'AttributeAffects' and whenever there is a change in the input value, Maya 
            will call compute function and based on the your circuitry, it will also send the plug of the output node and datablock containing 
            all the input values.
            eg. if we have defined that input1 (affects) ---> output1 then the plug of output1 attribute will be passed 
                to the compute function
                
                
             with the change of the value  Lazy Propagation '''
        if plug == WheelNode.outRotate:
            
            ''' At this point we have the dataBlock sent by Maya and its a container of input values 
                and now we have to extract the values from that container.
                And we will use dataHandles to extract these values, 
                so to extract those values we will also have to know the name of the attribute.            
            '''
            dataHandleRadius = dataBlock.inputValue(WheelNode.inRadius)
            dataHandleTranslate = dataBlock.inputValue(WheelNode.inTranslate)
            
            ''' dataHandle is a handle to dataBlock so we can't directly read the dataHandle
                We will have to ask the dataHandle to give the value in a certain form such as float, double
                
            '''
            inRadius = dataHandleRadius.asFloat()
            inTranslate = dataHandleTranslate.asFloat()
            
            ''' now we will perform our final calculations '''
            '''rotate =  translate / (2 x 3.14 x radius) x -360;'''
            
            outRotate = float(inTranslate) / float(2 * 3.14 * inRadius) * (-360)
            
            
            ''' Final value will be sent inside the same container
                so we will put our final value inside that container using dataHandle
             '''
            
            dataHandleRotation = dataBlock.outputValue(WheelNode.outRotate)
            
            ''' previously we used asFloat function to get human readable value from dataHandle
                
                asFloat                
                value <------------ dataHandle
                
                
                setFloat
                dataHandle --------> value
            
             '''
            dataHandleRotation.setFloat(outRotate)
            
            
            
            ''' after finishing our calculations we will set the plug as clean so that
               Dirty-propagation of Maya knows that this plug is clean now '''
            
            dataBlock.setClean(plug)
        else:
			return OpenMaya.kUnknownParameter          
                
                
    
    
    
    
    
def nodeCreator():
    nodePtr = OpenMayaMPx.asMPxPtr(WheelNode())
    return nodePtr

def nodeInitializer():
         
    ''' 1. Creating Function set of Numeric Attributes so that using this function set we can create different attributes. '''
    mFnAttr = OpenMaya.MFnNumericAttribute()
    
    ''' Creating attributes for all the input of the node ''' 
    
    WheelNode.inTranslate = mFnAttr.create("translate", "t", OpenMaya.MFnNumericData.kFloat, 0.0)
    
    ''' now we want this inTranslate in a way so that this can be a source as well as the destination in the dependency graph connection'''
    
    ''' to make the attribute so that it can be a SOURCE in the dependency graph connection
        i.e. it can be readable by another node.
     '''
    mFnAttr.setReadable(1) 
    
    ''' to make the attribute so that it can be a DESTINATION in the dependency graph connection
        i.e. it can be modified/ written by another node
    '''
    mFnAttr.setWritable(1)
    
    ''' makes the attribute keyable  i.e. attribute can be keyed '''
    
    mFnAttr.setKeyable(1)
    
    ''' attribute can be stored in the file with the node 
        set storable == False for output attribute so that they are not stored but calculated based on input attributes.
    '''
    
    mFnAttr.setStorable(1)
    
    
    
    WheelNode.inRadius = mFnAttr.create("radius", "r", OpenMaya.MFnNumericData.kFloat, 0.0)
    ''' We have to set the properties of the attributes every time we create the an attribute because each time we are working on a new MObject handle 
        and every time for a new MObject handle these properties are reset.
    '''
    mFnAttr.setReadable(1)
    mFnAttr.setWritable(1)
    mFnAttr.setKeyable(1)
    mFnAttr.setStorable(1)
    
        
    WheelNode.outRotate = mFnAttr.create("rotation", "rot", OpenMaya.MFnNumericData.kFloat)
    mFnAttr.setReadable(1)
    mFnAttr.setWritable(0)
    mFnAttr.setKeyable(0)
    mFnAttr.setStorable(0)
    mFnAttr.setHidden(0)
    
    ''' Attaching the MObj handles to the node '''
    
    WheelNode.addAttribute(WheelNode.inTranslate)
    WheelNode.addAttribute(WheelNode.inRadius)
    WheelNode.addAttribute(WheelNode.outRotate)
    
    ''' Setting the circuitry inside the node (for the attribute affects) and is used for dirty propagation '''
    
    WheelNode.attributeAffects(WheelNode.inTranslate, WheelNode.outRotate) 
    WheelNode.attributeAffects(WheelNode.inRadius, WheelNode.outRotate) 
    
    
def initializePlugin(mobject):
    mplugin = OpenMayaMPx.MFnPlugin(mobject)
    try:
        mplugin.registerNode(nodeName, nodeId, nodeCreator, nodeInitializer)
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




