#import normal modules for python and maya
import maya.OpenMaya as OpenMaya
import maya.OpenMayaMPx as OpenMayaMPx
import sys,os
#print os.path.dirname(__file__).replace("\\", "/")
sys.path.append(os.path.dirname(__file__).replace("\\", "/"))
import imageBlender.imageBlender as iB
sys.path.remove(os.path.dirname(__file__).replace("\\", "/"))

# intialize script plugins
def initializePlugin(obj):
	plugin = OpenMayaMPx.MFnPlugin(obj, "meljunky", "1.0", "Any")
	try:
		plugin.registerCommand( iB.kPluginCmdName, iB.cmdCreator, iB.syntaxCreator)
		sys.stderr.write( "Register command complete: %s\n" % iB.kPluginCmdName )
	except:
		sys.stderr.write("Failed to register command %s \n" % iB.kPluginCmdName)
	raise 

#unitialize script plugins
def uninitializePlugin(obj):
	mplugin = OpenMayaMPx.MFnPlugin(obj)
	try:
		mplugin.deregisterCommand(iB.kPluginCmdName)
	except:
		sys.stderr.write("Failed to unregister command %s\n" % iB.kPluginCmdName)
	raise
