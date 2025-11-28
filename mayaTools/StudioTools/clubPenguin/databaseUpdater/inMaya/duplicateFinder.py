######################################################################
##   Author : Chayan Vinayak Goswami
##   Contact : chayan.goswami@disney.com
##   Date of Creation : 2012 Dec 7
##   Purpose : Finding duplicate meshes for club Penguin
##
#####################################################################
'''
There are two steps fo finding the duplicates :
 1. Generate vertex data of all the scene file and write it to a text file.
 2. Read vertex data file and compare vertex positions and write a duplicate file
 
 Requirement : 
 1. Mesh name should be same as the file name.
 2. Naming convention of the filename should be  aaaaa_1111_aaaaa ( alphabet_numberic_alphabet )
 
 
 For Step 1 : 
      1. Define correct rootPath, directoryOFgeneratedFiles 
	  2. call generateAll() 
	  3. call createDuplicateFile()
	  
How to use :

	1.generateAll(rootPath,directoryOFgeneratedFiles)
	2.createDuplicateFile(directoryOFgeneratedFiles)
'''


from decimal import Decimal as Decimal
try:
    import maya.OpenMaya as OpenMaya
except:
    import maya.standalone
    maya.standalone.initialize()

import maya.cmds as cmds
import os, sys, math, subprocess


rootPath = r'Z:/pim/Maya/avatars/penguin/mesh/neck'
directoryOFgeneratedFiles = "D:/VertexComparision1/"

#generateAll(rootPath, directoryOFgeneratedFiles, True)
#createDuplicateFile(directoryOFgeneratedFiles)



		
		

def generateData(path, writeToFile="D:/test.txt", errorLog="D:/errorLog.txt"):
	''' 
	This function opens the maya scene file and generate vertex position data and writes it to a file
	'''
	try:
		cmds.file(path, open=True, f=True, prompt=False)
		path = path.replace("\\", "/")
		meshName = path.split("/")[-1].replace(".ma", "")
		#writePointInfo(path.split("\\")[-1],meshNameInScene(), fileName)
		writePointInfo(meshName, writeToFile, meshName)
	except:
		fileHandle = open(errorLog, "a")
		fileHandle.write(path)
		fileHandle.write("\r\n")
		fileHandle.close()
		fileHandle = open(errorLog.replace(".txt", ".log"), "a")
		fileHandle.write(path)
		fileHandle.write("\r\n")
		fileHandle.write(str(sys.exc_info()))
		fileHandle.write("\r\n")
		fileHandle.close()

def writePointInfo(meshName, writeToFile="", fileName=""):
    '''
    This function writes the postions of all the vertices of the supplied mesh to a given text file.
    '''
    mSelectionList = OpenMaya.MSelectionList()
    mDagPath = OpenMaya.MDagPath()
    mObj = OpenMaya.MObject()
    mSelectionList.add(meshName)
    mSelectionList.getDagPath(0, mDagPath)
    mSelectionList.getDependNode(0, mObj)
    
    mPointArray = OpenMaya.MPointArray()
    currentInMeshMFnMesh = OpenMaya.MFnMesh(mDagPath)
    currentInMeshMFnMesh.getPoints(mPointArray, OpenMaya.MSpace.kObject)
    '''
    mFnTransform = OpenMaya.MFnTransform()
    mFnTransform.setObject(mDagPath)
    
    mFnTransform.setScalePivot(mPointArray[0], OpenMaya.MSpace.kObject, True)
    mFnTransform.setRotatePivot(mPointArray[0], OpenMaya.MSpace.kObject, True)
    
    currentInMeshMFnMesh.getPoints(mPointArray, OpenMaya.MSpace.kObject)
    '''
    ''' Getting UV information '''
    mFloatArray_U = OpenMaya.MFloatArray()
    mFloatArray_V = OpenMaya.MFloatArray()
    currentInMeshMFnMesh.getUVs(mFloatArray_U, mFloatArray_V)
    
    
    ''' 
    Write :
        1. File Name.
        2. Full name of the Mesh.
        3. Number of vertices.
        4. Vertex positions.
        5. UV positions.
    '''
    if writeToFile != "":
        fileHandle = open(writeToFile, "a")            
        fileHandle.write(str(fileName) + ":" + str(mDagPath.fullPathName()) + ":" + str(mPointArray.length()) + ":")
        for i in xrange(mPointArray.length()):
            #fileHandle.write("["+str(mPointArray[i].x)+","+str(mPointArray[i].y)+","+str(mPointArray[i].z)+"]")
            if i == 0:
                fileHandle.write("[[" + quantize(mPointArray[i].x) + "," + quantize(mPointArray[i].y) + "," + quantize(mPointArray[i].z) + "]")
            fileHandle.write(",[" + quantize(mPointArray[i].x) + "," + quantize(mPointArray[i].y) + "," + quantize(mPointArray[i].z) + "]")
        fileHandle.write(":" + str(mFloatArray_U) + ":" + str(mFloatArray_V))
        fileHandle.write("]\n")
        fileHandle.close()
    else:
        #for i in range(0,mPointArray.length()):
            #print (str(i)+" : " +"["+quantize(mPointArray[i].x)+","+quantize(mPointArray[i].y)+","+quantize(mPointArray[i].z)+"]")
        print "Write to file is not given"



def meshNameInScene():
	'''
	This function traverses the scene and returns the single mesh name present in the scene
	Note : if more than one mesh is present in the scene name of the last traversed mesh will be returned 
	'''
	
	# Traversing full Scene
	dagIterator = OpenMaya.MItDag(OpenMaya.MItDag.kDepthFirst, OpenMaya.MFn.kMesh)
	dagNodeFn = OpenMaya.MFnDagNode()
	meshName = ""
	# Traverse the scene.
	while(not dagIterator.isDone()):            
		# Obtain the current item.
		currentObj = dagIterator.currentItem()
		depth = dagIterator.depth()
		# Make our dag node function set operate on the current object.
		dagNodeFn.setObject(currentObj)         
		# Extract the dag node information to print.
		name = dagNodeFn.name()
		meshMFn = OpenMaya.MFnMesh(currentObj)
		parentObj = meshMFn.parent(0)
		dependNodeFn = OpenMaya.MFnDependencyNode(parentObj)
		parentName = dependNodeFn.name()
		type = currentObj.apiTypeStr()
		path = dagNodeFn.fullPathName() 
		# generate our output by first incrementing the tabs based on the depth
		# of the current object. This formats our output nicely.
		output = ''
		for i in range(0, depth):
			output += '\t'   
			output += name + ': ' + type + ' [' + path + ']'
			#print output
		# Increment to the next item.
		meshName = parentName
		dagIterator.next()
	return meshName


def quantize(value, decimals="1.0"):
    return str(Decimal(str(value)).quantize(Decimal(decimals)))
	

import re
def findDuplicates(fileName, writeToFile):  
    fileHandle = open(fileName, "r")
    content1 = fileHandle.read()
    content2 = content1[:]
    duplicates = []
    dupe = ""
    lines = content1.split("\n")
    for lineNum1 in xrange(len(lines) - 1):
        if lines[lineNum1] != "":    

            fileName1, name1, vertexNum1, vertexInfo1, u_info1, v_info1 = lines[lineNum1].split(":")
            cleanFileName1 = fileName1.strip(" ").replace(".ma", "")
            cleanMeshName1 = name1.strip(" ").lstrip("|").lstrip("group|")
            #print str(lineNum1) + " : " +fileName1 +" : " + vertexNum1
            if cleanFileName1 != cleanMeshName1 :
                print cleanFileName1
                print cleanMeshName1
            dupe = re.findall(r'[0-9]+', cleanFileName1)[0]
            
            for lineNum2 in xrange(lineNum1 + 1, len(lines)):
                if lines[lineNum2] != "":
                    ##print lines[lineNum2]
                    fileName2, name2, vertexNum2, vertexInfo2, u_info2, v_info2 = lines[lineNum2].split(":")
                    if not (fileName1 == fileName2): 
                        if vertexNum1 == vertexNum2:
                            cleanFileName2 = fileName2.strip(" ").replace(".ma", "")
                            #print cleanFileName1 + " : " +cleanFileName2 + " : " + str(vertexNum1)
                            ''' if either all the vertex positions are same
                                or 
                                all the UV positions are same
                            '''
                            if vertexInfo1 == vertexInfo2 or (u_info1 == u_info2 and v_info1 == v_info2):
                                #print str( "L1 :  ")+cleanFileName1+ vertexInfo1 
                                #print str( "L2 :  ")+cleanFileName2+ vertexInfo2
                                dupe += "," + re.findall(r'[0-9]+', cleanFileName2)[0]
                                lines[lineNum2] = ""
            if "," in dupe:
                duplicates.append(dupe)
    if writeToFile != "":
        try:
            fileHandle = open(writeToFile, "a")
            fileName = fileName.replace("\\", "/")
            fileHandle.write(str(fileName.split("/")[-1]))
            fileHandle.write("\r\n")
            fileHandle.write(str(duplicates))
            fileHandle.write("\r\n")
            fileHandle.close()
            print " File Written" 
        except:
            print sys.exc_info()
            pass
    else:
        print "Duplicates :" 
        print duplicates

		

def createDuplicateFile(directoryOFgeneratedFiles):

    print "CreateDuplicateFile"        

    files = os.listdir(directoryOFgeneratedFiles)                   
    for num in xrange(len(files)):                        
        if ("error" not in str.lower(files[num])) and ("duplicate" not in str.lower(files[num])) :
            fileName = directoryOFgeneratedFiles.rstrip("/") + "/" + files[num]
            try:
                findDuplicates(fileName=fileName, writeToFile=directoryOFgeneratedFiles + "/Duplicates.txt")
            except :
                print fileName
                print sys.exc_info()
    # sorting Duplicate file
    # - I am adding this here because it was an additional feature
    # - the values can be sorted out while writing it into Duplicate file
    
    print "Sorting Duplicate File"
    fileHandle = open(directoryOFgeneratedFiles + "Duplicates.txt", "r")
    content = fileHandle.read()
    fileHandle.close()
    lines = content.split("\n")
    newContent = ""
    for num in xrange(len(lines)):
        if ".txt" in lines[num]:
            newContent += (lines[num].replace(".txt", "").capitalize() + "\n")
        else:
            #values = lines[num].split("\',")
            values = lines[num].replace("\',", " || ").replace("\'", "").replace("]", "").replace("[", "").replace("\r", "").split("||")
            totalDuplicatesofCategory = 0
            for i in xrange(len(values)):
                sortedValue = values[i].split(",")
                totalDuplicatesofCategory += len(sortedValue) - 1
                for j in xrange(len(sortedValue)):
                    try:
                        sortedValue[j] = int(sortedValue[j].replace(" ", ""))
                    except:
                        print("Error : Non-integer value for integer conversion" + sortedValue[j])
                    
                sortedValue.sort()
                #print sortedValue
                newContent += (str(sortedValue) + " , ")
                if i == len(values) - 1:
                    newContent = newContent.rstrip(" , ")
            newContent += ("   Total Duplicates :" + str(totalDuplicatesofCategory) + "\r\n")

    fileHandle = open(directoryOFgeneratedFiles + "DuplicatesSorted.txt", "w")
    content = fileHandle.write(newContent)
    fileHandle.close()
	

	
def generateAll(rootPath, directoryOFgeneratedFiles, includeArchive=False):
    if os.path.exists(rootPath) and os.path.exists(directoryOFgeneratedFiles):
        import datetime
        now = datetime.datetime.now()
        start = str(now.hour) + ":" + str(now.minute) + ":" + str(now.second)

        directories = os.listdir(rootPath)
        directoryOFgeneratedFiles = directoryOFgeneratedFiles.replace("\\", "/")
        directoryOFgeneratedFiles = directoryOFgeneratedFiles.rstrip("/") + "/"
        rootPath = rootPath.replace("\\", "/")
        rootPath = rootPath.rstrip("/") + "/"
        
        
        if not os.path.exists(directoryOFgeneratedFiles):
            os.mkdir(directoryOFgeneratedFiles)   
                        
        totalFiles = ""
        filesInCategory = 0
        if(len(directories)<=1):
            summary = subprocess.Popen("dir \""+rootPath.replace("/", "\\")+"\" /s" , shell=True, stdout=subprocess.PIPE)
            out, err = summary.communicate()
            result = out.split("\n")
            files = []
            directory = ""
            for line in xrange(len(result)):
                if "Directory of " in result[line]:
                    directory= result[line].strip("\r\n").split("Directory of ")[-1]
                if (".ma" in result[line]) or (".mb" in result[line]) :
                    fileName = result[line].strip("\r\n").split(" ")[-1]
                    if len(fileName) > 1:
                        files.append(directory+"\\"+fileName) 
            print files
            for num in xrange(len(files)):                                       
                try:
                    if (".ma" in files[i]) and   (not "_rig" in files[i]):
                        print "Write to file : "+ directoryOFgeneratedFiles + "All" + ".txt" 
                        generateData(files[num], writeToFile=(directoryOFgeneratedFiles + "All" + ".txt"), errorLog=(directoryOFgeneratedFiles + "All_" + "Error.txt"))                              
                except :
                    print fileName
                    print sys.exc_info()
        else:
            for count in xrange(len(directories)):
                if not ("." in directories[count]):
                    totalFiles += directories[count]
                    path = rootPath + "/" + directories[count]
                    path = path.replace("\\", "/")
                    #mayafiles = [os.path.join(root, name) for root, dirs, files in os.walk(path) for name in files  if name.endswith((".ma", ".mb"))]
                    files = os.listdir(path)
                    filesInCategory = 0
                    moreFiles = []
                    for i in xrange(len(files)):
                        if (".ma" in files[i]) and   (not "_rig" in files[i]):
                            #print re.findall(r'[0-9]+', files[i])[0]
                            filesInCategory += 1  
                            generateData(path + "/" + files[i], writeToFile=(directoryOFgeneratedFiles + directories[count] + ".txt"), errorLog=(directoryOFgeneratedFiles + directories[count] + "Error.txt"))    
                    if includeArchive:                   
                        if os.path.exists(path + "/_archive"):
                            moreFiles = os.listdir(path + "/_archive")
                            for i in xrange(len(moreFiles)):
                                if (".ma" in moreFiles[i]) and   (not "_rig" in moreFiles[i]):
                                    #print re.findall(r'[0-9]+', moreFiles[i])[0] 
                                    filesInCategory += 1 
                                    generateData(path + "/_archive/" + moreFiles[i], writeToFile=(directoryOFgeneratedFiles + directories[count] + ".txt"), errorLog=(directoryOFgeneratedFiles + directories[count] + "Error.txt"))    
                    totalFiles += " : " + str(filesInCategory) + "\r\n"
                
    
                if (".ma" in directories[count]) and   (not "_rig" in directories[count]):
                    #print re.findall(r'[0-9]+', files[i])[0]
                    filesInCategory += 1
                    generateData(rootPath + "/" + directories[count], writeToFile=(directoryOFgeneratedFiles + rootPath.split("/")[-2] + ".txt"), errorLog=(directoryOFgeneratedFiles + rootPath.split("/")[-2] + "Error.txt"))    
                    
    
        now = datetime.datetime.now()
        end = str(now.hour) + ":" + str(now.minute) + ":" + str(now.second)
        print totalFiles
        print start
        print end
        createDuplicateFile(directoryOFgeneratedFiles)

    else:
        print "Directory paths provided do not exist" 	

