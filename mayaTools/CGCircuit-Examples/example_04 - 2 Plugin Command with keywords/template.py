import sys
import maya.OpenMaya as OpenMaya
import maya.OpenMayaMPx as OpenMayaMPx

commandName = "curvetolocator"



# setting help flags.
kHelpFlag = "-h"
kHelpLongFlag = "-help"
helpMessage = "This command is to attach the particles to the vertex position of selected object"
kSparseFlag = "-sp"
kSparseLongFlag = "-sparse"




class pluginCommand(OpenMayaMPx.MPxCommand):

    sparse = 1
    def __init__(self):
        OpenMayaMPx.MPxCommand.__init__(self)

    def argumentParser(self,argList):
        # This will retrieve data from argument list (MArgList) based on the structure of syntax object(MSyntax)
        # syntax() function of MPxCommand gives the syntax object that was given during the registration of the command.
        parsedArg = OpenMaya.MArgDatabase(self.syntax(),argList)
        if parsedArg.isFlagSet(kSparseFlag):
            self.sparse = parsedArg.flagArgumentDouble(kSparseFlag,0)
            return OpenMaya.MStatus.kSuccess
        if parsedArg.isFlagSet(kSparseLongFlag):
            self.sparse = parsedArg.flagArgumentDouble(kSparseLongFlag,0)
            return OpenMaya.MStatus.kSuccess
        if parsedArg.isFlagSet(kHelpFlag):
            self.setResult(helpMessage)
            return OpenMaya.MStatus.kSuccess
        if parsedArg.isFlagSet(kHelpLongFlag):
            self.setResult(helpMessage)
            return OpenMaya.MStatus.kSuccess                     
            
    # argList passed to doIt function is of MArgList type.
    def doIt(self,argList):
        print "doIt..."
        self.argumentParser(argList)
        print self.sparse

   
# Creator
def cmdCreator():
    return OpenMayaMPx.asMPxPtr( pluginCommand() )

def syntaxCreator():
    syntax = OpenMaya.MSyntax()   
    # adding help flag to MSyntax. 
    syntax.addFlag(kHelpFlag,kHelpLongFlag) 
    
    # adding sparse flag. 
    syntax.addFlag(kSparseFlag,kSparseLongFlag,OpenMaya.MSyntax.kDouble)     
    return syntax

    
        
# Initialize the script plug-in
def initializePlugin(mobject):
    mplugin = OpenMayaMPx.MFnPlugin(mobject)
    try:
        # The way we create a "cmdCreator" function to return the pointer to an instance of the class
        # In the same way we will create a "syntaxCreator" function to return the pointer to an object implements the syntax of the command.
        mplugin.registerCommand( commandName, cmdCreator, syntaxCreator )
    except:
        sys.stderr.write( "Failed to register command: %s\n" % commandName )

# Uninitialize the script plug-in
def uninitializePlugin(mobject):
    mplugin = OpenMayaMPx.MFnPlugin(mobject)
    try:
        mplugin.deregisterCommand( commandName )
    except:
        sys.stderr.write( "Failed to unregister command: %s\n" % commandName )
    
    
    
