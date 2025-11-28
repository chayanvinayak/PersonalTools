import os,sys,re
sys.path.append(r'C:\Program Files\Autodesk\Maya2012\Python\lib\site-packages')
sys.path.append(r'Z:\Art_Tools\maya\python\clubPenguin\IglooAutomationTool')
import maya.cmds as cmds
import maya.OpenMaya as OpenMaya
import maya.OpenMayaAnim as OpenMayaAnim
import cpMayafy


dir = r'C:\Users\cgoswami\AppData\Roaming\BACON\Local Store\working\ig_furniture_360_clam_room\en_US\all_platforms\meshcontent\igloofurnitureios\flacontent\ig_furniture_360_clam_room'
files = os.listdir(dir)
objFiles = []
rotation =0
version =0

for i in xrange(len(files)):
    if ".obj" in files[i]:
        objFiles.append(files[i])
        rot = int(re.findall(r'_r[0-9]+_' , files[i])[0].replace("_","").replace("r",""))
        ver = int(re.findall(r'_v[0-9]+_' , files[i])[0].replace("_","").replace("v",""))
        if rot>rotation:
            rotation=rot
        if ver>version:
            version=ver

    
rotationFiles = []
for i in xrange(rotation):
    rotationFiles.append([])
   
for j in xrange(len(objFiles)):
    item = objFiles.pop()
    rotation = int(re.findall(r'_r[0-9]+_' , item)[0].replace("_","").replace("r",""))
    rotationFiles[rotation-1].append(item)
   

for i in  xrange(len(rotationFiles)):
    rotationFiles[i].reverse()
    counter=0
    cmds.file(new=True,force=True)
    cmds.file(rename=dir + "\\_r" + str(i) + "_.ma")
    for j in xrange(len(rotationFiles[i])):
        print "Counter : "  + str(counter)
        mesh = cpMayafy.importObj(dir + "\\" + rotationFiles[i][j])
        # Setting keyFrames
        mSel = OpenMaya.MSelectionList()
        mDagPath = OpenMaya.MDagPath()
        mObj = OpenMaya.MObject()
        
        mSel.add(mesh)
        mSel.getDagPath(0,mDagPath)
        mSel.getDependNode(0,mObj)
                
        mFnDependNode = OpenMaya.MFnDependencyNode(mObj)
        mPlug = mFnDependNode.findPlug("visibility")
        mObj_attr = mPlug.attribute()
        mAnimCurve = OpenMayaAnim.MFnAnimCurve()
        mObj_animCurve = mAnimCurve.create( mObj, mObj_attr ); 
        mAnimCurve.addKeyframe(OpenMaya.MTime(j),0.0)
        mAnimCurve.addKeyframe(OpenMaya.MTime(j+1),1.0)
        mAnimCurve.addKeyframe(OpenMaya.MTime(j+2),0.0)
        counter+=1
    cmds.file(save=True)