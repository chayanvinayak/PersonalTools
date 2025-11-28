#import normal modules for python and maya
import maya.OpenMaya as OpenMaya
import maya.OpenMayaMPx as OpenMayaMPx
import sys,os
#print os.path.dirname(__file__).replace("\\", "/")
import imageBlender.imageBlender as iB

# intialize script plugins
def initializePlugin(obj):
	plugin = OpenMayaMPx.MFnPlugin(obj, "meljunky", "1.0", "Any")
	try:
		plugin.registerCommand( iB.nodeName, iB.nodeCreator, iB.syntaxCreator)
		sys.stderr.write( "Register command complete: %s\n" % iB.nodeName )
	except:
		sys.stderr.write("Failed to register command %s \n" % iB.nodeName)
	raise 

#unitialize script plugins
def uninitializePlugin(obj):
	mplugin = OpenMayaMPx.MFnPlugin(obj)
	try:
		mplugin.deregisterCommand(iB.nodeName)
	except:
		sys.stderr.write("Failed to unregister command %s\n" % iB.nodeName)
	raise
