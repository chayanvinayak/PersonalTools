'''
There are three most important things about writing a plugin are : 
1. We should describe how to initialize/register plugin.
2. and how to un-initialize/de-register plugin.
3. What exactly the plugin would do.

What does the term initialize means : 
Initialize/ Register means sending something to the Core of Maya.

and 
term un-initialize/ De-register means remove something from core of Maya.

When we write a plugin we have to define un-initialize function with initialize function because if there will not be any un-initialize function 
May would not let that plugin be initialized.

eg : 

if a guest is going to come to your house, you will invite them inside your house only if you have some kind of idea that at some point they would leave.
you are not going to invite someone if you know that they are not going to leave, once they come in its their house as well.

so Maya thinks in a similar way.


'''


import sys
import maya.OpenMaya as OpenMaya
import maya.OpenMayaMPx as OpenMayaMPx
'''
OpenMayaMPx : MPx stands for Maya Proxies. OpenMayaMPx are the API classes designed for the cases in which user designs 
their own objects types such as commands, nodes or any other type of plugin 


'''
commandName = "pluginCommand"
class pluginCommand(OpenMayaMPx.MPxCommand):
    '''
    MPxCommand is the class used to create MEL commands, MPxCommand provides all the functionality necessary to make Maya think 
    that this command will also function like other built=in commands.  
    when we derive any class from MPxCommand, the derived class should always have doit function.
    in this example pluginCommand is the derived class.
    
    class DerivedClassName(BaseClassName):
    <statement-1>
    .
    .
    .
    <statement-N>
    '''
    def __init__(self):
        OpenMayaMPx.MPxCommand.__init__(self)
        '''
        this is the constructor of pluginCommand that means whenever we will initialize pluginCommand, this __init__ function will be executed.
        
        and we also called the constructor of MPxCommands inside this constructor i.e whenever we initialize pluginCommand MPxCommand.__init__ will also be called.
        
        '''
    
    def doIt(self,argList):
        ''' As we said that whenever we derive any class from MPxCommand, the derived class should have doIt function thats why we will declare this function.
        
        argList : 
        
        '''
        print "doIt..."
        
# Creator
def cmdCreator():
    return OpenMayaMPx.asMPxPtr( pluginCommand() )
    '''
    This command is used to attach a pointer to the instance of the class. We use asMPxPtr to create a pointer - as pointers really dont exist in Python.
    
    '''
    
# Initialize the script plug-in
def initializePlugin(mobject):
    mplugin = OpenMayaMPx.MFnPlugin(mobject)
    try:
        mplugin.registerCommand( commandName, cmdCreator )
        '''
        Now with the help of the pointer which we created, we will enter the comnand (instance) to the Maya Core which is also known as registering the command.
        
        
        '''
    except:
        sys.stderr.write( "Failed to register command: %s\n" % commandName )

# Uninitialize the script plug-in
def uninitializePlugin(mobject):
    mplugin = OpenMayaMPx.MFnPlugin(mobject)
    try:
        mplugin.deregisterCommand( commandName )
    except:
        sys.stderr.write( "Failed to unregister command: %s\n" % commandName )
    
    
    
