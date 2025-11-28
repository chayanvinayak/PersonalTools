object = "locator1"
cam = "camera1"
import math

def clamp(min, max, value):
    ''' Clamp function : as clamp function does not exist in Python Math library'''
    if value > max:
        return max
    elif value < min:
        return min
    else:
        return value



bbox = cmds.exactWorldBoundingBox(object, ignoreInvisible=True)
boundingBox = cmds.curve(d=1, p=[(bbox[0], bbox[4], bbox[5]), (bbox[3], bbox[4], bbox[5]), (bbox[3], bbox[4], bbox[2]), (bbox[0], bbox[4], bbox[2]), (bbox[0], bbox[1], bbox[5]), (bbox[3], bbox[1], bbox[5]), (bbox[3], bbox[1], bbox[2]), (bbox[0], bbox[1], bbox[2])])



#pos = cmds.xform(object, q=True, worldSpace=True, rotatePivot=True)
#pos = cmds.xform(object, q=True, worldSpace=True, matrix=True)

invCamMatrixList = cmds.getAttr("camera1" + ".worldInverseMatrix")
invCameraMatrix = OpenMaya.MFloatMatrix()
OpenMaya.MScriptUtil.createFloatMatrixFromList(invCamMatrixList,invCameraMatrix)

objectMatrixList = cmds.xform(object, q=True, objectSpace=True, matrix=True)
objectMatrix = OpenMaya.MFloatMatrix()
OpenMaya.MScriptUtil.createFloatMatrixFromList(objectMatrixList,objectMatrix)

#rotatePivotMatrix = OpenMaya.MMatrix()
#OpenMaya.MScriptUtil.createMatrixFromList([pos[0],pos[1],pos[2],1],rotatePivotMatrix)
result = OpenMaya.MFloatMatrix(invCameraMatrix * objectMatrix)

print result(3,0), result(3,1),result(3,2)

# center        : -0.0094443615526 0.0765980035067

# bottom left   :  12.2880754471 -9.20978832245 
# bottom right  : -12.1383914948 -9.20978832245 
# top left      : -11.4500522614  8.63094902039 
# top right     :  11.5597629547  8.70964241028 

hfv = float(cmds.camera(cam, q=True, hfv=True))
vfv = float(cmds.camera(cam, q=True, vfv=True))
fL = float(cmds.camera(cam, q=True, focalLength=True))
thfv = float(math.tan((math.radians(hfv))))
tvfv = float(math.tan((math.radians(vfv))))


ptx = ((result(3,0) \ (result(3,2))) \ thfv * fL ) 
pty = ((result(3,1) \ (result(3,2))) \ tvfv * fL  )
print ptx, pty 


return v2[0],v2[1]
    
for row in range(0,4):
	for col in range(0,4):		
		print "Row : " + str(row) + "  Col : "+str(col) + " : "  + str(result(row,col))


ptVecWs = [pos[0] * 100, pos[1] * 100, pos[2] * 100]

''' Grab the worldInverseMatrix from cam_main '''
invCamMatrix = cmds.getAttr("camera1" + ".worldInverseMatrix")

cM = invCamMatrix              
v1 = [ptVecWs[0], ptVecWs[1], ptVecWs[2], 1]

v2 = [(cM[0] * v1[0] + cM[4] * v1[1] + cM[8] * v1[2] + cM[12] * v1[3]) ,
      (cM[1] * v1[0] + cM[5] * v1[1] + cM[9] * v1[2] + cM[13] * v1[3]) ,
      (cM[2] * v1[0] + cM[6] * v1[1] + cM[10] * v1[2] + cM[14] * v1[3]) ,
      (cM[3] * v1[0] + cM[7] * v1[1] + cM[11] * v1[2] + cM[15] * v1[3]) ]

ptVecCs = [v2[0], v2[1], v2[2]]


hfv = float(cmds.camera(cam, q=True, hfv=True))
vfv = float(cmds.camera(cam, q=True, vfv=True))