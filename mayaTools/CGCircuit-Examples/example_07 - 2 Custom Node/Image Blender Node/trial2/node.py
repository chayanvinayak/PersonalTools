import maya.OpenMayaMPx as OpenMayaMPx
import maya.OpenMaya as OpenMaya

# 1. Create a Node
newNode = OpenMayaMPx.MPxNode()

# 2. Add attributes
numericAttribute = OpenMaya.MFnNumericAttribute()
newNode.inConnection1 = numericAttribute.create("inConnection1","iC1",OpenMaya.MFnNumericData().kFloat,1.0)
numericAttribute.setStorable(True)
numericAttribute.setKeyable(True)
numericAttribute.setReadable(True)
numericAttribute.setWritable(True)
    
    
newNode.inConnection2 = numericAttribute.create("inConnection2","iC2",OpenMaya.MFnNumericData().kFloat,1.0)
numericAttribute.setStorable(True)
numericAttribute.setKeyable(True)
numericAttribute.setReadable(True)
numericAttribute.setWritable(True

newNode.outConnection = numericAttribute.create("outConnection","oC",OpenMaya.MFnNumericData().kFloat,1.0)
numericAttribute.setStorable(True)
numericAttribute.setKeyable(True)
numericAttribute.setReadable(True)
numericAttribute.setWritable(True)




