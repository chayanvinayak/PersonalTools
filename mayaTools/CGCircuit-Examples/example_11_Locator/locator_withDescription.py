import sys
import maya.OpenMaya as OpenMaya
import maya.OpenMayaMPx as OpenMayaMPx
import maya.OpenMayaRender as OpenMayaRender

#nodeName = "LocatorNode"
nodeName = "LeftFoot"
nodeId = OpenMaya.MTypeId(0x100fff)

# What is a locator 
# Any shape that defines a point in 3d-space and is not renderable : is a Locator.
# Normally we only know about a 3d-plus sign as locator because this the default shape of locator provided by Autodesk.
# But we can create advanced shapes of locators using functionality of OpenGL.


# There are 3 things to consider when we are drawing a Locator :
#  1. Draw the shape of locator
#  2. Defining the bounding box of your locator
#      and if we are defining the bounding box we will have to also override isBounded() method to return True.  


# We will be drawing the locators using OpenGL function
# and to do so we will have to use a class that provides the wrappers for the basic OpenGL API functions.
# and the class is MGLFunctionTable()
# We can not directly use this class and starting drawing stuff.
# To utilize the OpenGL API functionality we will not create an instance of this class instead we will grab the pointer of this class from HarwareRenderer-class which has the information of already existing glFunctionTable class.


glRenderer = OpenMayaRender.MHardwareRenderer.theRenderer()
glFT = glRenderer.glFunctionTable()




# http://docs.autodesk.com/MAYAUL/2013/ENU/Maya-API-Documentation/index.html?url=cpp_ref/class_m_g_l_function_table.html,topicNumber=cpp_ref_class_m_g_l_function_table_html
#http://www.fevrierdorian.com/blog/post/2010/02/12/Creating-custom-locator-with-Maya-s-Python-API
class LocatorNode(OpenMayaMPx.MPxLocatorNode):
	size = OpenMaya.MObject()


	def __init__(self):
		OpenMayaMPx.MPxLocatorNode.__init__(self)    

	'''
	def compute(self, plug, dataBlock):
		return OpenMaya.kUnknownParameter 
	'''
	
	
	# draw :  draw method or function allows us to draw custom geometry using standard OpenGL calls.
	#         This function comes with MPxLocatorNode i.e. it is the part of MPxLocatorNode and we will override this method.
	#         When draw method is called it receives couple of parameters : 	
	#			3dView : it receives a 3Dview in which we will be drawing the OpenGL __________.
	#           path   : is the Dag Path of your locator
	#           style  : current style of the 3dview
	#						Style are the different modes of display we have in maya : 
	#                       kBoundingBox 	
    #                       kFlatShaded 	
    #                       kGouraudShaded
    #                       kWireFrame
    #                       kPoints 	
	#
	#
	#
	#           status :   status is the selection status of your object.
				
	def draw(self, view, path, style, status):
		#OpenMayaMPx.MPxManipContainer.draw(self, view, path, style, status)	
		
		
		
		# For those of you who are familiar with openGL, we use beginGL to let OpenGL know that we are going to begin drawing something.
		# In the similar way we will use M3dView.beginGL() to let our 3DView know that we are going to begin drawing something.	
		view.beginGL()



		
		# One of things of using OpenGL in Maya is that we will have to preserve OpenGL state before and after execution of the draw function.
		# In short "State" is the value of different attributes at a certain time.
		
		
		# Using glPushAttrib we will push the current OpenGL State and we will push the CURRENT_BIT using MGL_CURRENT_BIT 
		# and using CURRENT_BIT we are pushing the attributes like : Current RGBA Color, texture coordinates, raster positions etc, 
		# if you want to learn more about CURRENT_BIT you can take a look at microsoft's msdn page.
		# http://msdn.microsoft.com/en-us/library/windows/desktop/dd373980%28v=vs.85%29.aspx
		glFT.glPushAttrib(OpenMayaRender.MGL_CURRENT_BIT)
		
		# If we want to add the alpha on our locator, we will have to enable one mode of OpenGL which is : Blend Mode
		glFT.glEnable(OpenMayaRender.MGL_BLEND )
		
		# After enabling Blend Mode we will define the blend function 
		# A usual technique of Blending is to blend between the Alpha of the source and its 1-Alpha.		
		# You can learn more about these techniques in OpenGL 
		# http://www.andersriggelsen.dk/glblendfunc.php
		# http://jerome.jouvie.free.fr/opengl-tutorials/Lesson3.php
		glFT.glBlendFunc( OpenMayaRender.MGL_SRC_ALPHA, OpenMayaRender.MGL_ONE_MINUS_SRC_ALPHA )
		
		
		# After that we will check the status, that underwhich type of selection mode our locator is in.
		# this will help to define different colors to our locator under different selection modes.
		# eg. we want to make our locator look red when its selected
		#     and grey when it is not selected.
		#     and green when it is selected with something else.
		
		# kActive : When locator is selected
		# kLead : When locator is the last selected object
		# kDormant : When locator is not selected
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
		'''
		glFT.glVertex3f(0, 0, 0)
		glFT.glVertex3f(10, 10, 10)
		glFT.glVertex3f(5, 5, 10)
		'''
		glFT.glEnd()
		
		#if style == OpenMayaUI.M3dView.kFlatShaded or style == OpenMayaUI.M3dView.kGouraudShaded:

		# List of Status : http://docs.autodesk.com/MAYAUL/2013/ENU/Maya-API-Documentation/index.html?url=cpp_ref/class_m3d_view.html,topicNumber=cpp_ref_class_m3d_view_html,hash=ad9c34c5373567566950642c16a7c4bca

		if status == view.kActive:
			glFT.glColor4f( 0.2,0.5,0.1,1 )		
		elif status == view.kLead:
			glFT.glColor4f( 0.5,0.2,0.1,1 )
		elif status == view.kDormant:
			glFT.glColor4f( 0.1,0.1,0.1,1 )

					
		# We will also create a text for our locator and this locator will always be facing towards the camera.
		# 
		view.drawText("Left Foot",OpenMaya.MPoint(0,0,0),view.kLeft)
		
		# At this point our drawing is done and before exiting the draw function we will have to retain OpenGL state where it was previous to where we started.

		# We enabled Blend Mode so we will disable that.
		glFT.glDisable( OpenMayaRender.MGL_BLEND )
		# Using glPopAttrib we will pop the state which we pushed at the beginning of the function.
		glFT.glPopAttrib()

		# We will let 3DView know that we are done drawing.
		view.endGL()

	
	def isBounded(self):
		return True


	def boundingBox(self):
		# For creating a bounding box we will define two farthest points.
		'''
		thisNode = self.thisMObject()
		plug = OpenMaya.MPlug(thisNode, self.size)
			
		sizeVal = plug.asMDistance()			
		multiplier = sizeVal.asCentimeters()
		'''
		corner1 = OpenMaya.MPoint(-1.175, 0.0, -2.8)
		corner2 = OpenMaya.MPoint( 1.175, 0.0,  2.8)
		'''
		corner1 = corner1 * multiplier
		corner2 = corner2 * multiplier
		'''	
		bbox = OpenMaya.MBoundingBox( corner1, corner2 )
		return bbox


def nodeCreator():
	nodePtr = OpenMayaMPx.asMPxPtr(LocatorNode())
	return nodePtr

def nodeInitializer():
	pass
	'''
	mFnAttr = OpenMaya.MFnNumericAttribute()    
	LocatorNode.size = mFnAttr.create("size", "sz", OpenMaya.MFnNumericData.kFloat, 1.0)
	mFnAttr.setReadable(1)
	mFnAttr.setWritable(1)
	mFnAttr.setKeyable(1)
	mFnAttr.setStorable(1)
	mFnAttr.setHidden(0)

	
	LocatorNode.addAttribute(LocatorNode.inPut)
	LocatorNode.addAttribute(LocatorNode.outPut)
	LocatorNode.attributeAffects(LocatorNode.inPut, LocatorNode.outPut) 
	'''
    
    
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




