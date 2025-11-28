def createLamberShader(name,texturePath,meshToApply=None):
	mFnLambert = OpenMaya.MFnLambertShader()
	mObj_lambert = mFnLambert.create()
	mFnLambert.setObject(mObj_lambert)
	mFnLambert.setName(name)
	
	
	
	mFnDependNode = OpenMaya.MFnDependencyNode()
	texNode = mFnDependNode.create(OpenMaya.MTypeId(1381254740),mFnLambert.name()+"_tex")
	texNode2d = mFnDependNode.create(OpenMaya.MTypeId(1380994098),mFnLambert.name()+"_tex2d")
	     
	mFnDependNode_texNode2d = OpenMaya.MFnDependencyNode(texNode2d)
	mFnDependNode_texNode = OpenMaya.MFnDependencyNode(texNode)
	mDGMod = OpenMaya.MDGModifier()   
	
	connections = [['coverage'],['translateFrame'],['rotateFrame'],['mirrorU'],['mirrorV'],['stagger'],['wrapU'],['wrapV'],['repeatUV'],['offset'],['rotateUV'],['noiseUV'],['vertexUvOne'],['vertexUvTwo'],['vertexUvThree'],['vertexCameraOne'],['outUV','uvCoord'],['outUvFilterSize','uvFilterSize']]
	
	for i in xrange(len(connections)):
		source=""
		destination=""
		try:
			source,destination = connections[i]
		except:
			source = connections[i][0]
			destination = connections[i][0]
		mPlug_texNode2d = mFnDependNode_texNode2d.findPlug(source)
		mPlug_texNode = mFnDependNode_texNode.findPlug(destination)
		mDGMod.connect(mPlug_texNode2d,mPlug_texNode)
		try:
			mDGMod.doIt()
		except:
			print i


	mPlug_material = mFnLambert.findPlug("color")
	mPlug_texNode = mFnDependNode_texNode.findPlug("outColor")
	mDGMod.connect(mPlug_texNode,mPlug_material)
	mDGMod.doIt()
	mPlug_material = mFnLambert.findPlug("transparency")
	mPlug_texNode = mFnDependNode_texNode.findPlug("outTransparency")
	mDGMod.connect(mPlug_texNode,mPlug_material)
	mDGMod.doIt()
    
	
	mPlug_texNode = mFnDependNode_texNode.findPlug("fileTextureName")
	mPlug_texNode.setString(texturePath)
	
	if not (meshToApply==None):
		mSel = OpenMaya.MSelectionList()
		try:
			mSel.add(meshToApply)
			OpenMaya.MGlobal.setActiveSelectionList(mSel)
			OpenMaya.MGlobal.executeCommand("sets -renderable true -noSurfaceShader true -empty -name "+mFnLambert.name()+"SG"+";")
			OpenMaya.MGlobal.executeCommand("connectAttr -f "+mFnLambert.name()+".outColor "+mFnLambert.name()+"SG"+".surfaceShader;")
			OpenMaya.MGlobal.executeCommand("sets -e -forceElement "+mFnLambert.name()+"SG;")	
		except:
			print sys.exc_info()

createLamberShader("name","D:/image/test_edge7.png","pCube1")