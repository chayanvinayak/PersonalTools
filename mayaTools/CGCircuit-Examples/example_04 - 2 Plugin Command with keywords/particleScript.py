import maya.OpenMaya as OpenMaya
import maya.OpenMayaFX as OpenMayaFX


mSel = OpenMaya.MSelectionList()
mSel.add("pSphereShape1")
mDagPath = OpenMaya.MDagPath()
mSel.getDagPath(0,mDagPath)

# Read vertex position of a polygonal mesh
mFnMesh = OpenMaya.MFnMesh(mDagPath)
mPointArray_vertices = OpenMaya.MPointArray()
mFnMesh.getPoints(mPointArray_vertices)
print mPointArray_vertices.length()

# Create Particle System
mFnParticle = OpenMayaFX.MFnParticleSystem()
mFnParticle.create()


# Add particles from vertex locations read from polygonal mesh

mFnParticle.emit(mPointArray_vertices)