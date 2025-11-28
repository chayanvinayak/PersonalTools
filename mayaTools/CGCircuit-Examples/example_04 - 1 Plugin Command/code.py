import sys
import maya.OpenMaya as OpenMaya
import maya.OpenMayaMPx as OpenMayaMPx

commandName = "pluginCommand"
class pluginCommand(OpenMayaMPx.MPxCommand):

    def __init__(self):
        OpenMayaMPx.MPxCommand.__init__(self)

    
    def doIt(self,argList):
        print "doIt..."
        
# Creator
def cmdCreator():
    return OpenMayaMPx.asMPxPtr( pluginCommand() )
    
# Initialize the script plug-in
def initializePlugin(mobject):
    mplugin = OpenMayaMPx.MFnPlugin(mobject)
    try:
        mplugin.registerCommand( commandName, cmdCreator )
    except:
        sys.stderr.write( "Failed to register command: %s\n" % commandName )

# Uninitialize the script plug-in
def uninitializePlugin(mobject):
    mplugin = OpenMayaMPx.MFnPlugin(mobject)
    try:
        mplugin.deregisterCommand( commandName )
    except:
        sys.stderr.write( "Failed to unregister command: %s\n" % commandName )
    
    
    
