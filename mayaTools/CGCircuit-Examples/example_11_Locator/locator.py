import sys
import maya.OpenMaya as OpenMaya
import maya.OpenMayaMPx as OpenMayaMPx
import maya.OpenMayaRender as OpenMayaRender

nodeName = "LeftFoot"
nodeId = OpenMaya.MTypeId(0x100fff)

glRenderer = OpenMayaRender.MHardwareRenderer.theRenderer()
glFT = glRenderer.glFunctionTable()


class LocatorNode(OpenMayaMPx.MPxLocatorNode):
	size = OpenMaya.MObject()


	def __init__(self):
		OpenMayaMPx.MPxLocatorNode.__init__(self)    


	def compute(self, plug, dataBlock):
		return OpenMaya.kUnknownParameter 

			
	def draw(self, view, path, style, status):

		view.beginGL()
		glFT.glPushAttrib(OpenMayaRender.MGL_CURRENT_BIT)
		glFT.glEnable(OpenMayaRender.MGL_BLEND )
		glFT.glBlendFunc( OpenMayaRender.MGL_SRC_ALPHA, OpenMayaRender.MGL_ONE_MINUS_SRC_ALPHA )
		
		if status == view.kActive:
			glFT.glColor4f( 0.2,0.5,0.1,0.3 )		
		elif status == view.kLead:
			glFT.glColor4f( 0.5,0.2,0.1,0.3 )
		elif status == view.kDormant:
			glFT.glColor4f( 0.1,0.1,0.1,0.3 )

		
		glFT.glBegin( OpenMayaRender.MGL_POLYGON )
		glFT.glVertex3f(-0.031, 0  , -2.875) 
		glFT.glVertex3f(-0.939, 0.1, -2.370) 
		glFT.glVertex3f(-1.175, 0.2, -1.731)
		glFT.glVertex3f(-0.603, 0.3,  1.060)
		glFT.glVertex3f( 0.473, 0.3,  1.026)
		glFT.glVertex3f( 0.977, 0.2, -1.731)
		glFT.glVertex3f( 0.809, 0.1, -2.337)
		glFT.glVertex3f( 0.035, 0  , -2.807)
		glFT.glEnd()
		
		glFT.glBegin( OpenMayaRender.MGL_POLYGON )				
		glFT.glVertex3f( -0.587, 0.3, 1.33)
		glFT.glVertex3f(  0.442, 0.3, 1.33)
		glFT.glVertex3f(  0.442, 0.3, 1.92)
		glFT.glVertex3f(  0.230, 0.3, 2.24)
		glFT.glVertex3f( -0.442, 0.3, 2.25)
		glFT.glVertex3f( -0.635, 0.3, 1.92)
		glFT.glVertex3f( -0.567, 0.3, 1.35)
		glFT.glEnd()
		
		if status == view.kActive:
			glFT.glColor4f( 0.2,0.5,0.1,1 )		
		elif status == view.kLead:
			glFT.glColor4f( 0.5,0.2,0.1,1 )
		elif status == view.kDormant:
			glFT.glColor4f( 0.1,0.1,0.1,1 )

		view.drawText("Left Foot",OpenMaya.MPoint(0,0,0),view.kLeft)
		glFT.glDisable( OpenMayaRender.MGL_BLEND )
		glFT.glPopAttrib()

		view.endGL()

	
	def isBounded(self):
		return True


	def boundingBox(self):
		corner1 = OpenMaya.MPoint(-1.175, 0.0, -2.8)
		corner2 = OpenMaya.MPoint( 1.175, 0.0,  2.8)
		bbox = OpenMaya.MBoundingBox( corner1, corner2 )
		return bbox


def nodeCreator():
	nodePtr = OpenMayaMPx.asMPxPtr(LocatorNode())
	return nodePtr

def nodeInitializer():
	pass
      
def initializePlugin(mobject):
    mplugin = OpenMayaMPx.MFnPlugin(mobject)
    try:
    	# Specify which type of node it is : MPxNode.kLocatorNode
        mplugin.registerNode(nodeName, nodeId, nodeCreator, nodeInitializer,OpenMayaMPx.MPxNode.kLocatorNode)
    except:
        sys.stderr.write("Failed to register node: %s" % LocatorNode)
        raise

def uninitializePlugin(mobject):
    mplugin = OpenMayaMPx.MFnPlugin(mobject)
    try:
        mplugin.deregisterNode(nodeId)
    except:
        sys.stderr.write("Failed to deregister node: %s" % LocatorNode)
        raise




