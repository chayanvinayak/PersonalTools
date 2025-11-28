import math

try:
    import maya.cmds as cmds
except ImportError:
    print 'WARNING: maya.cmds module not found - some functionality may be broken.'

import ob


def cap180XYZ (n):
    """
    Takes a sequence of numbers.
    Adds/subtracts multiples of 180 to bring each into range [-180, 180]
    Returns the modified sequence.
    """
    return [(abs(v) % 180) * (-1 if v < 0 else 1) for v in n]

def unitizeList (nums):
    """
    Scales a list of numbers so they add to 1.
    Uses the absolute of input numbers.
    Not useful for sequences with only 0 values.
    Behavior undefined for sequences with negative numbers.
    """
    nums = [abs(n) for n in nums]
    return [float(x) / sum(nums) for x in nums]

def addVectors (a, b):
    a = ob.resolveXYZPosition(a)
    b = ob.resolveXYZPosition(b)
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])

def subtractVectors (a, b):
    a = ob.resolveXYZPosition(a)
    b = ob.resolveXYZPosition(b)
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])

def reverseVector (a):
    a = ob.resolveXYZPosition(a)
    return (-a[0], -a[1], -a[2])

def averageVectors (vecs):
    """
    Averages indices of a sequence of number sequences.
    ((2, 1, 4), (-2, 3, 5)) returns [0.0, 2.0, 4.5]
    """
    return map(lambda x:float(x)/len(vecs), map(sum, zip(*vecs)))

def scaleVector (a, scale):
    a = ob.resolveXYZPosition(a)
    return (a[0] * scale, a[1] * scale, a[2] * scale)

def unitizeVector (a):
    a = ob.resolveXYZPosition(a)
    d = vectorDistance((0, 0, 0), a)
    return (a[0] / d, a[1] / d, a[2] / d)

def vectorDistance (a, b):
    a = ob.resolveXYZPosition(a)
    b = ob.resolveXYZPosition(b)
    return math.sqrt((a[0] - b[0]) * (a[0] - b[0]) + (a[1] - b[1]) * (a[1] - b[1]) + (a[2] - b[2]) * (a[2] - b[2]))

def showVector (a, b, offset=None):
    offset = ob.resolveXYZPosition(offset)
    a = addVectors(ob.resolveXYZPosition(a), offset)
    b = addVectors(ob.resolveXYZPosition(b), offset)
    cmds.curve(degree=1, point=(a, b), knot=(0, 1))

def dotProduct (a, b):
    a = ob.resolveXYZPosition(a)
    b = ob.resolveXYZPosition(b)
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]

def crossProduct (a, b):
    a = ob.resolveXYZPosition(a)
    b = ob.resolveXYZPosition(b)
    c = [a[1] * b[2] - a[2] * b[1],
         a[2] * b[0] - a[0] * b[2],
         a[0] * b[1] - a[1] * b[0]]
    return c

def vectorPlaneNormal (a, b, c):
    """Given a plane defined by 3 points (a, b, c), returns the non-unitized normal of that plane"""
    a = ob.resolveXYZPosition(a)
    b = ob.resolveXYZPosition(b)
    c = ob.resolveXYZPosition(c)
    v1 = subtractVectors(b, a)
    v2 = subtractVectors(c, a)
    return crossProduct(v1, v2)

def unitVectorPlaneNormal (a, b, c):
    """Given a plane defined by 3 points (a, b, c), returns a unitized normal of that plane"""
    return unitizeVector(vectorPlaneNormal(a, b, c))

def planeDeterminants (a, b, c):
    """Given 3 points as length-3 lists or tuples, or 3 objects in the Maya scene, returns (A, B, C, D) for Ax + By + Cz + D = 0"""
    # no idea if this is correct - based on maths found online
    x1, y1, z1 = ob.resolveXYZPosition(a)
    x2, y2, z2 = ob.resolveXYZPosition(b)
    x3, y3, z3 = ob.resolveXYZPosition(c)
    A = y1 * (z2 - z3) + y2 * (z3 - z1) + y3 * (z1 - z2)
    B = z1 * (x2 - x3) + z2 * (x3 - x1) + z3 * (x1 - x2)
    C = x1 * (y2 - y3) + x2 * (y3 - y1) + x3 * (y1 - y2)
    D = x1 * (y2 * z3 - y3 * z2) + x2 * (y3 * z1 - y1 * z3) + x3 * (y1 * z2 - y2 * z1)
    return (A, B, C, -D)

def projectPointOntoPlane (a, b, c, d):
    """Given a plane defined by 3 points (a, b, c), and a point d, returns closest point on plane to d"""
    # special thanks to Darren Ranalli and Gyedo Jeon of DIMG for their assistance in solving the math/logic in this function
    x1, y1, z1 = ob.resolveXYZPosition(a)
    x2, y2, z2 = ob.resolveXYZPosition(b)
    x3, y3, z3 = ob.resolveXYZPosition(c)
    Pn = unitVectorPlaneNormal(a, b, c) # normalized normal of plane
    A = ob.resolveXYZPosition(d) # point to be projected
    V = subtractVectors(A, (x1, y1, z1)) # vector from point to point on plane
    D = dotProduct(V, Pn) # shortest distance from plane to point
    R = subtractVectors(A, (scaleVector(Pn, D))) # projection of A onto plane
    return R

def pointBetweenPoints (pos0, pos1, time):
    """Given two length-3 tuple/list XYZ positions or Maya nodes, and a unit time, returns worldspace position at time between points"""
    if time == 0:
        return pos0
    if time == 1:
        return pos1
    if not 0 < time < 1:
        return None
    return addVectors(scaleVector(subtractVectors(pos1, pos0), time), pos0)

