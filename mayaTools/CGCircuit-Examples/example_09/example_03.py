import sys
import maya.OpenMaya as OpenMaya
import maya.OpenMayaUI as OpenMayaUI
import maya.OpenMayaMPx as OpenMayaMPx

# Count the number of times this command has been instantiated.
commandInstanceCounter = 1

##########################################################
# Plug-in 
##########################################################
class SampleSceneCommand(OpenMayaMPx.MPxCommand):
    
    def __init__(self):
        ''' Constructor. '''
        OpenMayaMPx.MPxCommand.__init__(self)
        
        # We keep track of the number of times the command was instantiated, and we label this particular
        # instance of the command with it. This will help us name the objects manipulated by this particular instance 
        # of the command.
        global commandInstanceCounter
        self.commandExecution = commandInstanceCounter
        commandInstanceCounter = commandInstanceCounter + 1
    
    
    def doIt(self):
        ''' Set up the objects which the command will use. '''
        
        # This MDagModifier object will allow us to undo and redo the creation of DAG nodes in our command.
        self.dagModifier = OpenMaya.MDagModifier()
        
        # We first create the required MObjects using the MDagModifer assigned to self.dagModifier.
        #   (!) The 'transform', 'spotLight' and 'camera' strings are recognized by the MDagModifier as valid node type names. 
        #       For a complete list of node type names, consult the Maya User Guide  > Technical Documentation > Nodes section.
        #self.meshTransformObj = self.dagModifier.createNode( 'transform' )
        #self.meshShapeObj = self.createHouseMesh() # This function will create a mesh under the self.meshTransformObj node.
        
        self.lightTransformObj = self.dagModifier.createNode( 'transform' )
        self.lightShapeObj = self.dagModifier.createNode( 'spotLight', self.lightTransformObj )
        
        self.cameraTransformObj = self.dagModifier.createNode( 'transform' )
        self.cameraShapeObj = self.dagModifier.createNode( 'camera', self.cameraTransformObj )
        
        # Create the shading node.
        self.shadingNodeName = 'myMaterial' + str( self.commandExecution )
        self.dagModifier.commandToExecute( 'shadingNode -asShader -name ' + self.shadingNodeName + ' phong;' )
        self.dagModifier.commandToExecute( 'setAttr "' + self.shadingNodeName + '.color" -type double3 0.7 0.2 0.15;')
        
        # Create the shading group.
        self.shadingGroupName = 'myShadingGroup' + str( self.commandExecution )
        self.dagModifier.commandToExecute( 'sets -renderable true -noSurfaceShader true -empty -name ' + self.shadingGroupName + ';')
        self.dagModifier.commandToExecute( 'connectAttr -f ' + self.shadingNodeName + '.outColor ' + self.shadingGroupName + '.surfaceShader;' )
        
        # Invoke the command's redoIt() function to actually create and manipulate these objects.
        #self.redoIt()
    
    
         
    
    def redoIt(self):
        ''' 
        Manipulate the objects created in doIt(). This function is also called by Maya when
        the user re-does the operation after undoing it.
        '''
        
        # Perform the operations enqueued within our reference to MDagModifier.
        self.dagModifier.doIt()
        
   
        
    

                


##########################################################
# Sample usage.
##########################################################

tt.doIt()
tt = SampleSceneCommand()
