import maya.cmds as cmds
import maya.OpenMaya as OpenMaya
import math

# Based on the resolution of ipad2
# Resolution : 1024 x 768
# Pixels per inch : 132

resolution = [1024,768]
ppi = 132.0
ppcm = ppi/2.54


(1024/float(ppcm))*float(2.54)

# Step 1 : Crete Camera

cameraNode = cmds.camera(name="gameCamera")
#plane = cmds.polyPlane(w=7.758,h=5.818,ax=[0,0,1])
plane = cmds.polyPlane(w=resolution[0]/float(ppcm),h=resolution[1]/float(ppcm),ax=[0,0,1])

# Step 2 : Set resolution
cmds.setAttr("defaultResolution.width", resolution[0])
cmds.setAttr("defaultResolution.height", resolution[1])

# Step 3 : Set pixels per inch

cmds.setAttr("defaultResolution.dotsPerInch",ppi)
cmds.setAttr("defaultResolution.deviceAspectRatio", (resolution[0] / float(resolution[1])))

# Step 4 : Move the camera
aov_degrees = 75
aov_radian = (math.pi/180) * aov_degrees 
height_in_pixels = resolution[0]
distance_in_pixels = resolution[0]/(2 * math.tan(aov_radian/2))
distance_in_inch = distance_in_pixels/float(ppi)
distance_in_cm = distance_in_inch*2.54

# Step 4 : Set angle of view
aov = 75
# aov = focalLength formula??
cmds.setAttr(cameraNode[1]+".focalLength",23.458)

# Step 6 : Move the camera 
cmds.setAttr(cameraNode[0]+".translateZ",distance_in_cm)
