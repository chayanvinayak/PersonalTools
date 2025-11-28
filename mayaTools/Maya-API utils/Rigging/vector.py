import math

class Point:
    def __init__(self):
        self.x = 0.0
        self.y = 0.0
        self.z = 0.0


def Cross(a, b):
    c = Point()
    c.x =  a.y * b.z - a.z * b.y
    c.y =  a.z * b.x - a.x * b.z
    c.z =  a.x * b.y - a.y * b.x
    return c
       
def Magnitude(v):
    return math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z)
    
def Normalize(v):
    length = math.sqrt((v.x * v.x) + (v.y * v.y) + (v.z * v.z)) 
    v.x = v.x / length
    v.y = v.y / length
    v.z = v.z / length
    return v

def Dot(a,b):
    dot = a.x * b.x + a.y * b.y + a.z * b.z
    return dot
    
def Determinant(a,b):
    dot = a.x * b.x - a.y * b.y - a.z * b.z
    return dot    

def LookAtVector(mVector_selfPos, mVector_lookAtPos):
    return mVector_lookAtPos - mVector_selfPos 

def Lerp(v0, v1, t):
    x =  0
    y =  0
    z =  0
    if t <= 0.0:
        x =  v0.x
        y =  v0.y
        z =  v0.z
    elif t >= 1.0:
        x =  v1.x
        y =  v1.y
        z =  v1.z
    else:    			
        x =  (1.0 - t) * v0.x + t * v1.x
        y =  (1.0 - t) * v0.y + t * v1.y
        z =  (1.0 - t) * v0.z + t * v1.z
    return (x,y,z)

def Angle(v1, v2, upVec, radian = True):
    # If you imagine the from and to vectors as lines on a piece of paper, 
    # both originating from the same point, then the axis/vector would 
    # point up out of the paper.

    # unsigned angle
    angle = math.acos(Dot(v1, v2))

    # direction check between Cross-product vector and up-vector
    if Dot(upVec, Cross(v1, v2)) < 0:
      angle = -angle

    if radian == False:
        # radian to degress
        angle *= 180/math.pi
    
    # if angle is very small value 
    if 'e' in str(angle):
        angle = 0
    return angle