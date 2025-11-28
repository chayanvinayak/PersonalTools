import maya.OpenMaya as OpenMaya
import maya.OpenMayaAnim as OpenMayaAnim
object = "pSphere1"
mObj = OpenMaya.MObject()
mSel = OpenMaya.MSelectionList()
mSel.add(object)
mSel.getDependNode(0,mObj)

# Adding KeyFrame at current Time
attributes = ["translateX","translateY","rotateX","rotateY","rotateZ","translateZ","scaleX","scaleY","scaleZ","visibility"]
mFnDependNode = OpenMaya.MFnDependencyNode(mObj)
for attrib in attributes: 
	mPlug = mFnDependNode.findPlug(attrib)
	mPlugArray = OpenMaya.MPlugArray()
	mPlug.connectedTo(mPlugArray,True,False)
	mAnimCurve=""
	value = mPlug.asDouble()
	mFnAnimCurve = OpenMayaAnim.MFnAnimCurve()
	try: 
		# If animation curve is already attached to plug then use it for keying
		if "kAnimCurve" in mPlugArray[0].node().apiTypeStr():
			mFnAnimCurve.setObject(mPlugArray[0].node())
			print "Anim Curve Exists : "+ mFnAnimCurve.name()
	except:
		# Else create animation curve and use it for keying
		# mAnimCurve.create(mPlug_jointAttr ) - does not work
		mFnAnimCurve = OpenMayaAnim.MFnAnimCurve(mFnAnimCurve.create(mPlug ) )
		print "Anim Curve Created : "+ mFnAnimCurve.name()
	
	mTime_currentTime = OpenMayaAnim.MAnimControl.currentTime()
	mPlug.setDouble(value)
	try:
		mFnAnimCurve.addKeyframe(mTime_currentTime,value)#,mFnAnimCurve_joint.kTangentStep,mFnAnimCurve_joint.kTangentStep )
		print "KeyFrame Added"
	except:
		print "Could not add keyFrame on "+ mFnAnimCurve.name()
        
        
# Removing KeyFrams at current Time
attributes = ["translateX","translateY","rotateX","rotateY","rotateZ","translateZ","scaleX","scaleY","scaleZ","visibility"]
mFnDependNode = OpenMaya.MFnDependencyNode(mObj)
for attrib in attributes: 
	mPlug = mFnDependNode.findPlug(attrib)
	mPlugArray = OpenMaya.MPlugArray()
	mPlug.connectedTo(mPlugArray,True,False)
	mAnimCurve=""
	value = mPlug.asDouble()
	mFnAnimCurve = OpenMayaAnim.MFnAnimCurve()
	try: 
		# If animation curve is already attached to plug then use it for keying
		if "kAnimCurve" in mPlugArray[0].node().apiTypeStr():
			mFnAnimCurve.setObject(mPlugArray[0].node())
			print "Anim Curve Exists : "+ mFnAnimCurve.name()
			mTime_currentTime = OpenMayaAnim.MAnimControl.currentTime()
			mPlug.setDouble(value)
			mScriptUtil = OpenMaya.MScriptUtil()
			keyIndex = mScriptUtil.asUintPtr()
			# find key index of animation curve at current time
			mFnAnimCurve.find(mTime_currentTime,keyIndex)
			# remove key 
			try:
				mFnAnimCurve.remove(mScriptUtil.getUint(keyIndex))
			except:
				print "No key found at current time"
			# remove anim curve itself
			'''
			try:
				mDGModifier = OpenMaya.MDGModifier()
				mDGModifier.deleteNode(mPlugArray[0].node())
				mDGModifier.doIt()
			except:
				pass
			'''
	except:
		print "No key found on "+ mPlug.name()