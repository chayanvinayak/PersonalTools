import maya.cmds
import maya.OpenMaya as OpenMaya
import math
cmds.select("pPlane1.vtx[4]", add = True)
def cross(a, b):
    c = OpenMaya.MVector()
    c.x =  a.y * b.z - a.z * b.y
    c.y =  a.z * b.x - a.x * b.z
    c.z =  a.x * b.y - a.y * b.x
    return c
    
def string(v):
    v = str(v)
    if 'e' in v:
        v = "0.0"
    return v
    
def magnitude(v):
    return math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z)
    
def normalize(v):
    length = math.sqrt((v.x * v.x) + (v.y * v.y) + (v.z * v.z)) 
    v.x = v.x / length
    v.y = v.y / length
    v.z = v.z / length
    return v

def dot(a,b):
    dot = a.x * b.x + a.y * b.y + a.z * b.z
    return dot
    
def det(a,b):
    dot = a.x * b.x - a.y * b.y - a.z * b.z
    return dot    
 
def angle(v1, v2, n):
    angle = math.acos(dot(v1, v2))
    if dot(n, cross(v1, v2)) < 0:
      angle = -angle
    # radian to degress
    angle *= 180/math.pi
    
    # if angle is very small value 
    if 'e' in str(angle):
        angle = 0
    return str(angle)

       
def RotationAlongVector (mVectorArray_normals):
    mVector_rotAngle = OpenMaya.MVector()
    for i in xrange(mVectorArray_normals.length()):
        v = mVectorArray_normals[i]

        mVector_rotAngle.x += mVectorArray_normals[i].x
        mVector_rotAngle.y += mVectorArray_normals[i].y
        mVector_rotAngle.z += mVectorArray_normals[i].z

    mVector_rotAngle.x /= mVectorArray_normals.length()
    mVector_rotAngle.y /= mVectorArray_normals.length()
    mVector_rotAngle.z /= mVectorArray_normals.length()

    v = mVector_rotAngle
    vec_x = OpenMaya.MVector(1.0,0.0,0.0)
    vec_y = OpenMaya.MVector(0.0,1.0,0.0)
    vec_z = OpenMaya.MVector(0,0,1)
    
    print "\n\n-----------------------------------------------"
    print ( string(v.x) + " : " + string(v.y) + " : " + string(v.z))

    print "Cos Theta - " + (str(math.acos(dot(vec_x,v)) * 180.0/math.pi) + " : " 
         + str(math.acos(dot(vec_y,v)) * 180.0/math.pi) + " : " 
         + str(math.acos(dot(vec_z,v)) * 180.0/math.pi))
    
    print "Atan2 - " + (string(math.atan2(magnitude(cross(vec_x,v)), dot(vec_x,v)) * 180.0/math.pi) + " : " 
         + string(math.atan2(magnitude(cross(vec_y,v)), dot(vec_y,v)) * 180.0/math.pi) + " : " 
         + string(math.atan2(magnitude(cross(vec_z,v)), dot(vec_z,v)) * 180.0/math.pi))
    
    print "Signed Angle: " + angle(vec_x,v,vec_y) + " : " + angle(vec_y,v, vec_x) + " : " + angle(vec_z,v, vec_y)
    
    
    #print (string(math.atan(v.x) * 180.0/math.pi) + " : " + string(math.atan(v.y)* 180.0/math.pi) + " : " + string(math.atan(v.z)* 180.0/math.pi))
    #print (string(math.atan2(v.z,v.y) * 180.0/math.pi) + " : " + string(math.atan2(v.z,v.x)* 180.0/math.pi) + " : " + string(math.atan2(v.x, v.y)* 180.0/math.pi))

    print "-----------------------------------------------\n\n"
    return mVector_rotAngle
    

activeSelectionList = OpenMaya.MSelectionList()
OpenMaya.MGlobal.getActiveSelectionList(activeSelectionList)
for i in xrange(activeSelectionList.length()):
    mDagPath = OpenMaya.MDagPath()
    mObj = OpenMaya.MObject()
    mFnTrans_mesh = OpenMaya.MFnTransform()
    activeSelectionList.getDagPath(i, mDagPath, mObj)
    if (mObj.apiTypeStr() == "kMeshVertComponent"):
        meshIt = OpenMaya.MItMeshVertex(mDagPath, mObj)
        while not meshIt.isDone():
            mVectorArray_normals = OpenMaya.MVectorArray()
            meshIt.getNormals(mVectorArray_normals, OpenMaya.MSpace.kWorld)
            mVector_rotAngle = RotationAlongVector(mVectorArray_normals)
            meshIt.next()