camera= "renderCamera"
def clamp(min, max, value):
    ''' Clamp function : as clamp function does not exist in Python Math library'''
    if value > max:
        return max
    elif value < min:
        return min
    else:
        return value

def getScreenSpaceFromPoint(pos):
    cam = camera
    ''' get the world space position of the point into a vector '''
    ''' multiply by 100 to convert units to centimeters, necessary for matrix multiplication '''
    ptVecWs = [pos[0] * 100, pos[1] * 100, pos[2] * 100]
    
    ''' Grab the worldInverseMatrix from cam_main '''
    invCamMatrix = cmds.getAttr(cam + ".worldInverseMatrix")
    
    cM = invCamMatrix              
    v1 = [ptVecWs[0], ptVecWs[1], ptVecWs[2], 1]
    
    v2 = [(cM[0] * v1[0] + cM[4] * v1[1] + cM[8] * v1[2] + cM[12] * v1[3]) ,
          (cM[1] * v1[0] + cM[5] * v1[1] + cM[9] * v1[2] + cM[13] * v1[3]) ,
          (cM[2] * v1[0] + cM[6] * v1[1] + cM[10] * v1[2] + cM[14] * v1[3]) ,
          (cM[3] * v1[0] + cM[7] * v1[1] + cM[11] * v1[2] + cM[15] * v1[3]) ]
    
    ptVecCs = [v2[0], v2[1], v2[2]]
    
    '''\\ Adjust the point's position for the camera perspective'''
    hfv = float(cmds.camera(cam, q=True, hfv=True))
    vfv = float(cmds.camera(cam, q=True, vfv=True))

    thfv = float(math.tan((math.radians(hfv \ 2))))
    tvfv = float(math.tan((math.radians(vfv \ 2))))
     
    xLocation = ((ptVecCs[0] \ (-ptVecCs[2])) \ thfv) \ 2.0 + 0.5
    yLocation =  ((ptVecCs[1] \ (-ptVecCs[2])) \ tvfv) \ 2.0 + 0.5
    
    ptx = clamp(0.0, 1.0,xLocation );
    pty = clamp(0.0, 1.0,yLocation );
    
    return [ptx, pty]; 

def myGetScreenSpaceFromPoint(pos):
    cam = camera
    ''' get the world space position of the point into a vector '''
    ''' multiply by 100 to convert units to centimeters, necessary for matrix multiplication '''
    ptVecWs = [pos[0] * 100, pos[1] * 100, pos[2] * 100]
    
    ''' Grab the worldInverseMatrix from cam_main '''
    invCamMatrix = cmds.getAttr(cam + ".worldInverseMatrix")
    
    cM = invCamMatrix              
    v1 = [ptVecWs[0], ptVecWs[1], ptVecWs[2], 1]
    
    v2 = [(cM[0] * v1[0] + cM[4] * v1[1] + cM[8] * v1[2] + cM[12] * v1[3]) ,
          (cM[1] * v1[0] + cM[5] * v1[1] + cM[9] * v1[2] + cM[13] * v1[3]) ,
          (cM[2] * v1[0] + cM[6] * v1[1] + cM[10] * v1[2] + cM[14] * v1[3]) ,
          (cM[3] * v1[0] + cM[7] * v1[1] + cM[11] * v1[2] + cM[15] * v1[3]) ]
    
    ptVecCs = [v2[0], v2[1], v2[2]]
    x = ptVecCs[0] 
    y = ptVecCs[1]
    z = ptVecCs[2]
       
    '''\\ Adjust the point's position for the camera perspective'''
    hfv = float(cmds.camera(cam, q=True, hfv=True))
    vfv = float(cmds.camera(cam, q=True, vfv=True))

	# From formula of Aspect Ratio
    xLength = float(math.tan((math.radians(vfv \ 2))))   
    yLength = float(math.tan((math.radians(hfv \ 2))))
    
         
    xLocation = ((x \ (-z)) \ yLength) \ 2.0 + 0.5
    yLocation = ((y \ (-z)) \ xLength) \ 2.0 + 0.5
    
    ptx = clamp(0.0, 1.0,xLocation );
    pty = clamp(0.0, 1.0,yLocation );
    
    return [ptx, pty]; 


import math
import maya.cmds as cmds


pos = cmds.xform('locator1', q=True, ws=True, t=True)
print getScreenSpaceFromPoint(pos)
print myGetScreenSpaceFromPoint(pos)


math.ta