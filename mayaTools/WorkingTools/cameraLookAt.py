import maya.OpenMaya as OpenMaya

mObj = OpenMaya.MObject()
mDagPath = OpenMaya.MDagPath()
mSelectionList = OpenMaya.MSelectionList()
#mSelectionList.add("MetaplaceCamera")
mSelectionList.add("persp")

mSelectionList.getDependNode(0,mObj)
mSelectionList.getDagPath(0,mDagPath)

mFnCamera = OpenMaya.MFnCamera()       
mFnCamera.setObject(mDagPath)

applyOverscan = False
applySqueeze = False
applyPanZoom = False

windowAspect = mFnCamera.aspectRatio()

left = OpenMaya.MScriptUtil()
left.createFromDouble(0.0)
leftPtr = left.asDoublePtr()

right = OpenMaya.MScriptUtil()
right.createFromDouble(0.0)
rightPtr = right.asDoublePtr()

bottom = OpenMaya.MScriptUtil()
bottom.createFromDouble(0.0)
bottomPtr = bottom.asDoublePtr()

top = OpenMaya.MScriptUtil()
top.createFromDouble(0.0)
topPtr = top.asDoublePtr()

cam = OpenMaya.MDagPath()
cam.fullPathName()
mFnCamera.getPath(cam)

mFnCamera.getRenderingFrustum(windowAspect,leftPtr,rightPtr,bottomPtr,topPtr)

print OpenMaya.MScriptUtil().getDouble(leftPtr)
print OpenMaya.MScriptUtil().getDouble(rightPtr)
print OpenMaya.MScriptUtil().getDouble(bottomPtr)
print OpenMaya.MScriptUtil().getDouble(topPtr)

eyePoint = mFnCamera.eyePoint(OpenMaya.MSpace.kObject)
print eyePoint.x
print eyePoint.y
print eyePoint.z
print eyePoint.w

'''
http://njoubert.com/teaching/cs184_fa08/section/sec09_camera.pdf

Define the viewing transform:
void gluLookAt(eyeX,eyeY,eyeZ, centerX,centerY,centerZ, upX,upY,upZ)

PARAMETERS

eyeX    , eyeY    , eyeZ     - Specifies the position of the eye point.
centerX , centerY , centerZ  - Specifies the position of the reference point.
upX     , upY     , upZ      - Specifies the direction of the up vector.



http://www.opengl.org/wiki/GluLookAt_code


void glhLookAtf2( float *matrix, float *eyePosition3D,
                  float *center3D, float *upVector3D )
{
   float forward[3], side[3], up[3];
   float matrix2[16], resultMatrix[16];
   //------------------
   forward[0] = center3D[0] - eyePosition3D[0];
   forward[1] = center3D[1] - eyePosition3D[1];
   forward[2] = center3D[2] - eyePosition3D[2];
   NormalizeVector(forward);
   //------------------
   //Side = forward x up
   ComputeNormalOfPlane(side, forward, upVector3D);
   NormalizeVector(side);
   //------------------
   //Recompute up as: up = side x forward
   ComputeNormalOfPlane(up, side, forward);
   //------------------
   matrix2[0] = side[0];
   matrix2[4] = side[1];
   matrix2[8] = side[2];
   matrix2[12] = 0.0;
   //------------------
   matrix2[1] = up[0];
   matrix2[5] = up[1];
   matrix2[9] = up[2];
   matrix2[13] = 0.0;
   //------------------
   matrix2[2] = -forward[0];
   matrix2[6] = -forward[1];
   matrix2[10] = -forward[2];
   matrix2[14] = 0.0;
   //------------------
   matrix2[3] = matrix2[7] = matrix2[11] = 0.0;
   matrix2[15] = 1.0;
   //------------------
   MultiplyMatrices4by4OpenGL_FLOAT(resultMatrix, matrix, matrix2);
   glhTranslatef2(resultMatrix,
                  -eyePosition3D[0], -eyePosition3D[1], -eyePosition3D[2]);
   //------------------
   memcpy(matrix, resultMatrix, 16*sizeof(float));
}




'''


cameraMatrix = OpenMaya.MFnTransform.transformationMatrix(OpenMaya.MFnTransform(mObj))
eye = [eyePoint.x,eyePoint.y,eyePoint.z]





mObj_mesh = OpenMaya.MObject()
mDagPath_mesh = OpenMaya.MDagPath()
mSelectionList.add("item_penguin_bodyFull_213_SnowsuitBoy")
mSelectionList.getDependNode(1,mObj_mesh)
mSelectionList.getDagPath(1,mDagPath_mesh)


mFnMesh = OpenMaya.MFnMesh()
mFnMesh.setObject(mDagPath_mesh)

boundingBox = mFnMesh.boundingBox()
print boundingBox.width()
print boundingBox.height()


a = 3
b = a






c = []
c.append(a)
c.append(a[:])




