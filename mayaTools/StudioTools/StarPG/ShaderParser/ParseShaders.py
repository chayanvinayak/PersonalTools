'''
Author : Chayan V Goswami
Script : Shader Index Manipulation Script
Contact: chayan.goswami@disney.com

This script parse given shader files and extract required information ( IndexOrder, type of shader, render passes ) 
and write it ouputfile ( json and csv )

'''

import sys, os, getpass, shutil,subprocess,re, json, glob


import sys, os, getpass, shutil,subprocess,re, json, glob, pdb
from collections import OrderedDict
from _functools import partial
userid = getpass.getuser()

ShaderDirectory = "/Users/" + userid +"/src/starts-tools/AssetPipeline/Unity/ShaderDev/Assets/_shaders"
OutputDirectory = "/Users/" + userid + "/src/starts-tools/AssetPipeline/Unity/ShaderDev/Misc"

AllShaderInfoFile = "ShaderData.csv"
IndexOrderFile = "ShaderIndexOrder.csv"
IndexOrderJson = "ShaderIndexOrder.json"

def FindShaderType (fileContent):
    if( "void surf" in fileContent):
        return "Surface"
    elif ("frag" in fileContent and "vert" in fileContent):
        return "Fragment"
    else:
        return "ShaderLab"
    
def IndexNumber(IndexOrder):
    #Background  = 1000
    #Geometry    = 2000
    #AlphaTest   = 2450
    #Transparent = 3000
    #Overlay     = 4000

    indexNumber = 0
    match =  re.search(r'[a-zA-Z]*',IndexOrder)
    match = match.group(0)
    if match == "Background" :
        indexNumber  = 1000
    elif match == "Geometry" :
        indexNumber  = 2000
    elif match == "AlphaTest" :
        indexNumber  = 2450
    elif match == "Transparent" :
        indexNumber  = 3000
    elif match == "Overlay" :
        indexNumber  = 4000
    if("-" in IndexOrder):
        indexNumber -= int(IndexOrder.split("-")[1])
    elif("+" in IndexOrder):
        indexNumber += int(IndexOrder.split("+")[1])   
        
    return indexNumber

def BubbleSort(alist):
    for passnum in range(len(alist)-1,0,-1):
        for i in range(passnum):
            if alist[i]>alist[i+1]:
                temp = alist[i]
                alist[i] = alist[i+1]
                alist[i+1] = temp 

def SortShaderOrderDict(shaderQueue):                
    keys = {} 
    indexList = []
    for key, value in shaderQueue.iteritems() :
        num = IndexNumber(key)
        keys[num] =key
        if not (num in indexList):
            indexList.append(num)        
    BubbleSort(indexList)
    
    # Dictionary in python is unordered that means they are sorted on a hash table
    # so for this case we will need an ordered dictionary for keeping values sorted
    sortedshaderQueue = OrderedDict()
    for i in indexList:
        #print keys[i]
        sortedshaderQueue[keys[i]] = shaderQueue[keys[i]]
    return sortedshaderQueue              

def ReadFile(filePath):
    fileHandle = open(filePath,"r") 
    content = fileHandle.read()
    fileHandle.close()
    return content

def WriteFile(filePath,content):
    fileHandle = open(filePath,"w")
    fileHandle.write(content)
    fileHandle.close()

def ParseShaders(shaderFiles):
    shaderQueueDict = {}
    shaderData = ""
    for filePath in shaderFiles:
        fileName = filePath.split("/")[-1]
        content = ReadFile(filePath)
        lines = content.split("\n")
        ShaderType = FindShaderType(content)
        Pass = content.count('Pass')    
        shaderQueueName = ""
        for line in lines:
            if "Queue" in line:
                '''
                Want to match : Queue " = "Geometry *** " 
                Want to match : Queue " = "anything (-+) [0-9] "
                Reg Expression : 'Queue(\s)*"(\s)*=(\s)*"([a-zA-Z0-9\-])*(\s)*(\-+)?(\s)*[0-9](")?
                                
                Match Queue -  \s*  -  "  -  \s*  -  =  - \s* - [\S\s]* - (?=")
                      (\s)* = any (0 to n) number of white spaces
                      ([a-zA-Z0-9\-])* = any number of a-z or A-Z or 0-9
                      [\-\+]*  = any number of - or + sign
                      [0-9] = one 0-9
                      
                '''
                match =  re.search(r'Queue(\s)*(")*(\s)*=(\s)*(")*([a-zA-Z0-9\-])*(\s)*[\-\+]*(\s)*[0-9]*(")*',line)
                try:
                    shaderQueueName = match.group(0).split("=")[1].strip().replace("\"","").replace(" ","")
                    if shaderQueueDict.has_key(shaderQueueName):
                        #shaderQueueDict[shaderQueueName].append({"FileName" : fileName,"IndexNumber" : IndexNumber(shaderQueueName),"ShaderType" : ShaderType, "Pass" : Pass})
                        shaderQueueDict[shaderQueueName][fileName.split(".")[0]]= {"FileName" : fileName, "IndexNumber" : IndexNumber(shaderQueueName) ,"ShaderType" : ShaderType, "Pass" : Pass}
                    else:
                        shaderQueueDict[shaderQueueName] = {}                  
                        shaderQueueDict[shaderQueueName][fileName.split(".")[0]] = {"FileName" : fileName, "IndexNumber" : IndexNumber(shaderQueueName) ,"ShaderType" : ShaderType, "Pass" : Pass}
                except:
                    pass
        shaderData += fileName + "," + shaderQueueName + "," +ShaderType +"," + str(Pass) + "\n"
    return shaderQueueDict,shaderData

def ReadShaderDefs(shaderDirectory):    
    ShaderFiles =  glob.glob(shaderDirectory +"/*.shader")
    IndexOrder,ShaderData =  ParseShaders(ShaderFiles)
    SortedshaderQueue = SortShaderOrderDict(IndexOrder)
     
    Content = ""
    for key, value in SortedshaderQueue.iteritems() :
        shaders = []
        for val in SortedshaderQueue[key]:
            shaders.append(val)
        Content += key + "  ,  " + str(shaders).replace("[","").replace("]", "") + "\n"  
    
    WriteFile(os.path.join(OutputDirectory, AllShaderInfoFile),ShaderData)
    WriteFile(os.path.join(OutputDirectory, IndexOrderJson),json.dumps(SortedshaderQueue))
    WriteFile(os.path.join(OutputDirectory, IndexOrderFile),Content)

def WriteShaders(shaderIndexDef):
    if(".json" in shaderIndexDef):
        if(os.path.exists(shaderIndexDef)):
            json_data=open(shaderIndexDef).read()
            data = json.loads(json_data)
            for indexQueue in data:
                print indexQueue
                for shader in data[indexQueue]:
                    shaderPath = os.path.join(ShaderDirectory,shader+".shader")
                    if(os.path.exists(shaderPath)):
                        ChangeIndexQueue(shaderPath,indexQueue)
                    else:
                        print 'Not found ============'
    elif (".csv" in shaderIndexDef):
        # when .csv file is modified in Excel, it replaces \n with \r
        content = ReadFile(os.path.join(shaderIndexDef))
        lines = content.replace("\r","\n").split("\n")
        for line in lines:
            if not (line == ""):
                elements =  line.split(",")
                indexQueue = elements[0].strip()
                shaders = elements[1:]
                for shader in shaders:
                        if not (shader ==""):
                            shader = shader.strip().replace("\'","")
                            shaderPath = os.path.join(ShaderDirectory,shader+".shader")
                            if(os.path.exists(shaderPath)):
                                ChangeIndexQueue(shaderPath,indexQueue)
                            else:
                                print 'Not found ============'+ shader + " : "  +shaderPath
                        else:
                            print shader


def FindIndexQueue(text):
    match =  re.search(r'Queue(\s)*(")*(\s)*=(\s)*(")*([a-zA-Z0-9\-])*(\s)*[\-\+]*(\s)*[0-9]*(")*',text)
    try:
        return match.group(0).split("=")[1].strip().replace("\"","").replace(" ","")
    except:
        return ""
    
def ChangeIndexQueue(shaderPath,newIndex):
    content = ReadFile(shaderPath)
    for line in content.split("\n"):
        if "Queue" in line:
            indexQueue = FindIndexQueue(line)
            #print "Index Queue : " + indexQueue
            if not(indexQueue == ""):
                if not (indexQueue == newIndex):
                    print shaderPath, ("\""+ indexQueue +"\""), ("\""+newIndex+"\"")
                    content = content.replace(indexQueue,newIndex)
                    break
    WriteFile(shaderPath,content)
    
#ReadShaderDefs(ShaderDirectory)
#WriteShaders(os.path.join(OutputDirectory,IndexOrderJson))
WriteShaders(os.path.join(OutputDirectory,IndexOrderFile))

    
