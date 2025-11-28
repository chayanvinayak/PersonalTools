import sys
import maya.OpenMaya as OpenMaya
import maya.OpenMayaMPx as OpenMayaMPx
import maya.OpenMayaFX as OpenMayaFX
import maya.cmds as cmds


commandName = "pluginCommand"

# Step 2 : We will define and set the flags here which we added in syntaxCreator().
# setting help flags.
kHelpFlag = "-h"
kHelpLongFlag = "-help"
helpMessage = "This command is to attach the particles to the vertex position of selected object"
kSparseFlag = "-sp"
kSparseLongFlag = "-sparse"

class pluginCommand(OpenMayaMPx.MPxCommand):
    sparse = None
    def __init__(self):
        OpenMayaMPx.MPxCommand.__init__(self)
        
        
    # Step 6 : In this function we will parse all the arguments using M
    def argumentParser(self,argList):
        # This will retrieve data from argument list (MArgList) based 
        # on the structure of syntax object(MSyntax)
        # syntax() function of MPxCommand gives the syntax object that was provided
        # to the registerCommand() function during the registration of the command.
        
        # 6a : We will first create MArgDataBase which will take 
        #      MSyntax object which has information of all define flags, argument and objects
        #      MArgLis which is the list of all passed flags,arguments and objects.
        
        parsedArg = OpenMaya.MArgDatabase(self.syntax(),argList)
        
        # 6b  : After parsing the Argument List we will check which flags and argument were passed
        #       and based on the value of arguments passed we will set member variables.
        if parsedArg.isFlagSet(kSparseFlag):
            self.sparse = parsedArg.flagArgumentDouble(kSparseFlag,0)
        if parsedArg.isFlagSet(kSparseLongFlag):
            self.sparse = parsedArg.flagArgumentDouble(kSparseLongFlag,0)            
        if parsedArg.isFlagSet(kHelpFlag):
            self.setResult(helpMessage)
            return OpenMaya.MStatus.kSuccess
        if parsedArg.isFlagSet(kHelpLongFlag):
            self.setResult(helpMessage)
            return OpenMaya.MStatus.kSuccess                          
 
 
 
    # Step 4 : Now we will define doIt, redoIt, isUndoable  and undoIt functions.
    def isUndoable(self):
        return True
    
    
    def undoIt(self):
        print "undo"        
        mFnDagNode = OpenMaya.MFnDagNode(self.mObj_particle)
        mDagMod = OpenMaya.MDagModifier()
        mDagMod.deleteNode(mFnDagNode.parent(0))
        mDagMod.doIt()
        return OpenMaya.MStatus.kSuccess
 
    
    # Step 5 : Here we will define doIt()
    #          When doIt function is called is receives the MArgList object 
    #          which is the list of all the arguments passed with the command
    def doIt(self,argList):
        print "doIt..."
        # 5a : First thing we are going to do here is we will parse all the arguments 
        #      supplied with command. For doing that we will create anew function and
        #      put it in doIt only as we dont have to parse all the arguments again 
        #      during redoIt
        self.argumentParser(argList)
        if self.sparse !=None:
            self.redoIt()
        return OpenMaya.MStatus.kSuccess
    
    
    def redoIt(self):
        mSel = OpenMaya.MSelectionList()
        mDagPath = OpenMaya.MDagPath()
        mFnMesh = OpenMaya.MFnMesh()
        #mSel.clear()
        OpenMaya.MGlobal.getActiveSelectionList(mSel)
        #mSel.add("pSphereShape1")
        print mSel.length()
        if mSel.length()>=1:  
            try:          
                mSel.getDagPath(0,mDagPath)
                mFnMesh.setObject(mDagPath)
            except:
                print "Select a poly mesh."
                return OpenMaya.MStatus.kUnknownParameter
        else:
            print "First select a mesh."
            return OpenMaya.MStatus.kUnknownParameter

        # Read vertex position of a polygonal mesh
        mFnMesh = OpenMaya.MFnMesh(mDagPath)
        mPointArray_vertices = OpenMaya.MPointArray()
        mFnMesh.getPoints(mPointArray_vertices,OpenMaya.MSpace.kWorld)
        #print mPointArray_vertices.length()

        # Create Particle System
        mFnParticle = OpenMayaFX.MFnParticleSystem()
        self.mObj_particle = mFnParticle.create()
        
        # To fix Maya bug
        mFnParticle = OpenMayaFX.MFnParticleSystem(self.mObj_particle)
        counter = 0
        for i in xrange(mPointArray_vertices.length()):
            if i%self.sparse==0:
                mFnParticle.emit(mPointArray_vertices[i])
                counter+=1
        print "Total Points :" + str(counter)
        mFnParticle.saveInitialState()    
        return OpenMaya.MStatus.kSuccess

    

# Creator
def cmdCreator():
    return OpenMayaMPx.asMPxPtr( pluginCommand() )

def syntaxCreator():
    # Step 1. We will define a syntaxCreator function which will create a MSyntax object
    #         in which we will collect all our flags and finally we will return 
    #         this MSyntax object which will be used during the registration of the command 
    
    # 1a. Create MSyntax Object
    syntax = OpenMaya.MSyntax()   
    # 1b. Start adding Flags
    # MSyntax.addFlag( shortName, longName, type of argument needed by the flag )
    syntax.addFlag(kHelpFlag,kHelpLongFlag) 
    syntax.addFlag(kSparseFlag,kSparseLongFlag,OpenMaya.MSyntax.kDouble)  
    # 1c. return MSyntax object
    return syntax
    
# Initialize the script plug-in
def initializePlugin(mobject):
    mplugin = OpenMayaMPx.MFnPlugin(mobject)
    try:
        # Step 3 : Use MSyntax object returned by syntaxCreator function to register the command.
        # The way we create a "cmdCreator" function to return the pointer to an instance of the class
        # In the same way we will create a "syntaxCreator" function to return the pointer to an object implements the syntax of the command.
        mplugin.registerCommand( commandName, cmdCreator, syntaxCreator )
    except:
        sys.stderr.write( "Failed to register command: %s\n" % commandName )

# Uninitialize the script plug-in
def uninitializePlugin(mobject):
    mplugin = OpenMayaMPx.MFnPlugin(mobject)
    try:
        mplugin.deregisterCommand( commandName )
    except:
        sys.stderr.write( "Failed to unregister command: %s\n" % commandName )
    
    
    
