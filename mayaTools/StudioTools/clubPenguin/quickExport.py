import maya.cmds as cmds
scenePath = ""
mmaFilePath = ""
mmfFilePath = ""
if len(cmds.ls(sl=True))>=1:
	scenePath = cmds.ls(sl=True)[0]
	mmaFilePath = "C:/temp/alpineExport/"+scenePath +".mma"
	mmfFilePath = "C:/temp/alpineExport/"+scenePath +".mmf"
else:
	scenePath = cmds.file(q=True,sceneName=True)
	mmaFilePath = "C:/temp/alpineExport/"+scenePath.rsplit("/",1)[1].split(".")[0] +".mma"
	mmfFilePath = "C:/temp/alpineExport/"+scenePath.rsplit("/",1)[1].split(".")[0] +".mmf"

# Export All 

cmds.file(mmaFilePath,force=True,typ="Alpine Animation",pr=True,ea=True,options="-exportSkeleton=true;-exportSkinningData=true;-jointPrefix=def_;-hardpointPrefix=hpj_;-skeletonSegment=;-exportLODs=true;-exportBlendShapes=true;-onlySkinnedGeometry=false;-mergeMeshes=false;-export2DOrder=true;-genBumpSpec=false;-useDebugTextures=false;-mergeBlendShapeTargets=false;-exportNormals=true;-exportTangents=true;-exportBinormals=false;-exportColors=true;-encodeNormals=2;-encodeTangents=2;-encodeBinormals=2;-encodeUVs=2;-encodeColors=2;-encodeWeights=2;-tolerance=0.001;-tempDirectory=C:/Temp/;-png2atfPath=Z:/Art_Tools/bin/png2atf.exe;-frameSkip=0;-startFrame=-1;-endFrame=-1;-fileCompression=1;-exportingScale=4;-textureCompression=3;-atfBlockCompression=false;-atfQuantization=30;-atfFlex=0;-pvrBPP=1;-pvrQuality=4;-pvrDoDither=false;-etcQuality=1;-etcDoDither=false;-dxtDoDither=false;-animationTransform=1;-generateMipmaps=false;")
cmds.file(mmfFilePath,force=True,typ="Alpine Model" ,pr=True,ea=True,options="-exportSkeleton=true;-exportSkinningData=true;-jointPrefix=def_;-hardpointPrefix=hpj_;-skeletonSegment=;-exportLODs=true;-exportBlendShapes=true;-onlySkinnedGeometry=false;-mergeMeshes=false;-export2DOrder=true;-genBumpSpec=false;-useDebugTextures=false;-mergeBlendShapeTargets=false;-exportNormals=true;-exportTangents=true;-exportBinormals=false;-exportColors=true;-encodeNormals=2;-encodeTangents=2;-encodeBinormals=2;-encodeUVs=2;-encodeColors=2;-encodeWeights=2;-tolerance=0.001;-tempDirectory=C:/Temp/;-png2atfPath=Z:/Art_Tools/bin/png2atf.exe;-frameSkip=0;-startFrame=-1;-endFrame=-1;-fileCompression=1;-exportingScale=4;-textureCompression=3;-atfBlockCompression=false;-atfQuantization=30;-atfFlex=0;-pvrBPP=1;-pvrQuality=4;-pvrDoDither=false;-etcQuality=1;-etcDoDither=false;-dxtDoDither=false;-animationTransform=1;-generateMipmaps=false;")

# Export Selected 

cmds.file(mmaFilePath,force=True,typ="Alpine Animation",pr=True,es=True,options="-exportSkeleton=true;-exportSkinningData=true;-jointPrefix=def_;-hardpointPrefix=hpj_;-skeletonSegment=;-exportLODs=true;-exportBlendShapes=true;-onlySkinnedGeometry=false;-mergeMeshes=false;-export2DOrder=true;-genBumpSpec=false;-useDebugTextures=false;-mergeBlendShapeTargets=false;-exportNormals=true;-exportTangents=true;-exportBinormals=false;-exportColors=true;-encodeNormals=2;-encodeTangents=2;-encodeBinormals=2;-encodeUVs=2;-encodeColors=2;-encodeWeights=2;-tolerance=0.001;-tempDirectory=C:/Temp/;-png2atfPath=Z:/Art_Tools/bin/png2atf.exe;-frameSkip=0;-startFrame=-1;-endFrame=-1;-fileCompression=1;-exportingScale=4;-textureCompression=3;-atfBlockCompression=false;-atfQuantization=30;-atfFlex=0;-pvrBPP=1;-pvrQuality=4;-pvrDoDither=false;-etcQuality=1;-etcDoDither=false;-dxtDoDither=false;-animationTransform=1;-generateMipmaps=false;")
cmds.file(mmfFilePath,force=True,typ="Alpine Model" ,pr=True,es=True,options="-exportSkeleton=true;-exportSkinningData=true;-jointPrefix=def_;-hardpointPrefix=hpj_;-skeletonSegment=;-exportLODs=true;-exportBlendShapes=true;-onlySkinnedGeometry=false;-mergeMeshes=false;-export2DOrder=true;-genBumpSpec=false;-useDebugTextures=false;-mergeBlendShapeTargets=false;-exportNormals=true;-exportTangents=true;-exportBinormals=false;-exportColors=true;-encodeNormals=2;-encodeTangents=2;-encodeBinormals=2;-encodeUVs=2;-encodeColors=2;-encodeWeights=2;-tolerance=0.001;-tempDirectory=C:/Temp/;-png2atfPath=Z:/Art_Tools/bin/png2atf.exe;-frameSkip=0;-startFrame=-1;-endFrame=-1;-fileCompression=1;-exportingScale=4;-textureCompression=3;-atfBlockCompression=false;-atfQuantization=30;-atfFlex=0;-pvrBPP=1;-pvrQuality=4;-pvrDoDither=false;-etcQuality=1;-etcDoDither=false;-dxtDoDither=false;-animationTransform=1;-generateMipmaps=false;")






# -- Mesh
import maya.cmds as cmds
sceneName = cmds.ls(sl=True)[0]
#cmds.select(hierarchy=True)
mmf = sceneName + ".mmf"
folder= 'C:/temp/alpineExport/'
cmds.file(folder + sceneName , force=True, options= "-exportSkeleton=true;-exportSkinningData=true;-jointPrefix=def_;-hardpointPrefix=hpj_;-skeletonSegment=;-export2DOrder=true;-exportLODs=false;-exportBlendShapes=false;-onlySkinnedGeometry=false;-mergeMeshes=false;-genBumpSpec=false;-useDebugTextures=false;-mergeBlendShapeTargets=false;-exportNormals=true;-exportTangents=true;-exportBinormals=false;-exportColors=false;-encodeNormals=2;-encodeTangents=2;-encodeBinormals=2;-encodeUVs=2;-encodeColors=2;-encodeWeights=2;-tolerance=0.001;-tempDirectory=C:/Temp/;-png2atfPath=Z:/Art_Tools/bin/png2atf.exe;-frameSkip=0;-startFrame=1;-endFrame=24;-fileCompression=1;-exportingScale=4;-textureCompression=3;-atfBlockCompression=false;-atfQuantization=30;-atfFlex=0;-pvrBPP=1;-pvrQuality=4;-pvrDoDither=false;-etcQuality=1;-etcDoDither=false;-dxtDoDither=false;-animationTransform=1;-generateMipmaps=false;", typ="Alpine Model", pr=True, es=True )



# -- Group
import maya.cmds as cmds
sceneName = cmds.ls(sl=True)[0]
cmds.select(hierarchy=True)
mmf = sceneName + ".mmf"
folder= 'C:/temp/alpineExport/'
cmds.file(folder + sceneName , force=True, options= "-exportSkeleton=true;-exportSkinningData=true;-jointPrefix=def_;-hardpointPrefix=hpj_;-skeletonSegment=;-export2DOrder=true;-exportLODs=false;-exportBlendShapes=false;-onlySkinnedGeometry=false;-mergeMeshes=false;-genBumpSpec=false;-useDebugTextures=false;-mergeBlendShapeTargets=false;-exportNormals=true;-exportTangents=true;-exportBinormals=false;-exportColors=false;-encodeNormals=2;-encodeTangents=2;-encodeBinormals=2;-encodeUVs=2;-encodeColors=2;-encodeWeights=2;-tolerance=0.001;-tempDirectory=C:/Temp/;-png2atfPath=Z:/Art_Tools/bin/png2atf.exe;-frameSkip=0;-startFrame=1;-endFrame=24;-fileCompression=1;-exportingScale=4;-textureCompression=3;-atfBlockCompression=false;-atfQuantization=30;-atfFlex=0;-pvrBPP=1;-pvrQuality=4;-pvrDoDither=false;-etcQuality=1;-etcDoDither=false;-dxtDoDither=false;-animationTransform=1;-generateMipmaps=false;", typ="Alpine Model", pr=True, es=True )





