##################################################################
#
#    CP Igloo Mesh Optimizer
#    matt.antoski@disney.com
#
#    Will take any uncompressed mesh generated from Mortify 
#    and optimize it by converting border edges to a CV and
#    doing a poly planar.
#    
##################################################################
import maya.cmds as cmds
import maya.mel as mel

ROUND_DECIMAL_PLACE = 2

class curveList():
        
    def __init__(self):
        self.curve = []
            
    def append(self,curve):
        self.curve.append(curve)
                           
    def getCurves(self):
        return self.curve 
        

def findHolesInMesh(meshBorderEdges,meshCurve):
    "find if there are holes in the mesh"
    meshBorderVertsBuffer = cmds.polyListComponentConversion(meshBorderEdges, fe=True, tv=True)
    cmds.select(meshBorderVertsBuffer, r=True)
    meshBorderVerts = cmds.ls(sl=True,fl=True)
    meshCurveCVBuffer = (meshCurve + '.cv["*"]')
    mel.eval('select -r ' + meshCurveCVBuffer) 
    meshCurveCV = cmds.ls(sl=True,fl=True)

    vertsToRemove = []

    for crvCv in meshCurveCV:
        crvPos = cmds.xform(crvCv,q=True,t=True,ws=True)
        crvPosX = round(crvPos[0], ROUND_DECIMAL_PLACE)
        crvPosY = round(crvPos[1], ROUND_DECIMAL_PLACE)
          
        for mshVrt in meshBorderVerts:
            mshPos = cmds.xform(mshVrt,q=True,t=True,ws=True)
            mshPosX = round(mshPos[0], ROUND_DECIMAL_PLACE)
            mshPosY = round(mshPos[1], ROUND_DECIMAL_PLACE)            
            
            if mshPosX == crvPosX and mshPosY == crvPosY:
                vertsToRemove.append(mshVrt)           

    for vtr in vertsToRemove:
        if vtr in meshBorderVerts:      
            meshBorderVerts.remove(vtr)
       
    cmds.select(clear=True)
    meshHoleEdges = []
    
    if meshBorderVerts:
        meshHoleEdges = cmds.polyListComponentConversion( meshBorderVerts, fv=True, te=True, internal=True)

    if meshHoleEdges:
        return meshHoleEdges
    else: 
        return None
    
def meshOptimize(mesh,meshBorderEdges=None):
    "optimizes mesh"
    #select the parameter edge.
    if not meshBorderEdges:        
        mel.eval('resetPolySelectConstraint;')
        meshEdges = (mesh + '.e["*"]')    
        mel.eval('select -r ' + meshEdges)  
        cmds.polySelectConstraint(m=2,bo=True,sh=False)
        meshBorderEdges = cmds.ls(sl=True)
        mel.eval('resetPolySelectConstraint;')    
    else:
        cmds.select(meshBorderEdges, r=True)                
        
    meshCurve = mel.eval('polyToCurve -form 0 -degree 1;')    
    cList.append(str(meshCurve[0]))    
    #find if there are holes
    
    meshHoleEdges = findHolesInMesh(meshBorderEdges,meshCurve[0])
    
    if meshHoleEdges:
        meshOptimize(mesh,meshHoleEdges)        
    else:    
        meshCurves = cList.getCurves()
        cmds.planarSrf(meshCurves,ch=True,d=3,ko=False,tol=0.000001,po=True)    
        #clean up
        cmds.delete(meshCurves)
        cmds.delete(mesh)
    
cList = curveList()    
meshOptimize(cmds.ls(sl=True,fl=True)[0])     