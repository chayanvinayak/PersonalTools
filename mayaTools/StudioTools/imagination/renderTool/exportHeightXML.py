import sys
from math import fmod
#from xml.dom.minidom import parse, parseString
from xml.dom import minidom
from decimal import Decimal as Decimal
path = sys.path
new_path = "C:/Program Files/Autodesk/Maya2012/Python/lib/site-packages"
if not (new_path in path):
    sys.path.append(new_path)
try:
    import maya.cmds as cmds
    import maya.OpenMaya as OpenMaya
    import maya.OpenMayaMPx as OpenMayaMPx
except:
    print("\n\nOpen Maya Libraries not loaded\n\n") 
sys.path.remove(new_path)
'''
import maya.standalone
maya.standalone.initialize()
'''


def listMesh(m_objName):

    m_selectionList = OpenMaya.MSelectionList()     # create selectionList
    m_objPath = OpenMaya.MDagPath()                 # define MDagPath
    try:
        m_selectionList.add(m_objName)              # add object to selectionList
    except(RuntimeError):
        return("Not Found"), None
        
    # get first element in the selection list and connect with MDagPath
    m_selectionList.getDagPath(0, m_objPath)
    # create NULL dagIterator
    m_dagIterator = OpenMaya.MItDag(OpenMaya.MItDag.kDepthFirst, OpenMaya.MFn.kInvalid)
    # connect dagIterator with MDagPath
    m_dagIterator.reset(m_objPath.node(), OpenMaya.MItDag.kDepthFirst, OpenMaya.MFn.kInvalid)

    while not m_dagIterator.isDone(): # iterate
        try:
            m_objCurr = m_dagIterator.currentItem()    # current item
        except runtimeError:
            print "Not found"
            break
        
        if (m_objCurr.hasFn(OpenMaya.MFn.kMesh)):  # if current == kMesh
            return m_dagIterator.fullPathName(), m_objCurr # Debug info
        m_dagIterator.next() # next item
            
def getVertexInformation(m_objName):
 
    # get the active selection
    m_selectionList = OpenMaya.MSelectionList()
    m_objPath = OpenMaya.MDagPath() 
    try:
        m_selectionList.add(m_objName)              # add object to selectionList
    except(RuntimeError):
        return("Not Found"), None
    #OpenMaya.MGlobal.getActiveSelectionList( m_selectionList )
    iterSel = OpenMaya.MItSelectionList(m_selectionList, OpenMaya.MFn.kMesh)
 
    # go through selection
    while not iterSel.isDone():
 
        # get dagPath
        dagPath = OpenMaya.MDagPath()
        iterSel.getDagPath(dagPath)
 
        # create empty point array
        inMeshMPointArray = OpenMaya.MPointArray()
        # create empty color array
        inMeshMColorArray = OpenMaya.MColorArray()
 
        # create function set and get points in world space
        currentInMeshMFnMesh = OpenMaya.MFnMesh(dagPath)
        currentInMeshMFnMesh.getPoints(inMeshMPointArray, OpenMaya.MSpace.kWorld)
        # get vertex color information 
        currentInMeshMFnMesh.getFaceVertexColors(inMeshMColorArray)
        
         
        # put each point to a list
        positionList = []
        colorList = []
 
        for i in range(inMeshMPointArray.length()) : 
            positionList.append([inMeshMPointArray[i][0], inMeshMPointArray[i][1], inMeshMPointArray[i][2]])
        
        for i in range(inMeshMColorArray.length()) : 
            colorList.append([inMeshMColorArray[i][0], inMeshMColorArray[i][1], inMeshMColorArray[i][2], inMeshMColorArray[i][3]])

 
        return positionList, colorList

def roundInQuarter(value):
    ''' this function rounds the value in quarters
    eg. if value = 0.1  return = 0
        if value = 0.20 return = 0.25
        if value = 0.58 return = 0.50 
    '''
    return round(value * 4) / 4

def roundInonebyten(value):
    ''' this function rounds the value in quarters
    eg. if value = 0.12  return = .10
        if value = 0.28 return = 0.30
        if value = 0.58 return = 0.60 
    '''
    value = (round(value * 10)) / 10
    return Decimal(str(value)).quantize(Decimal('1.00'))


def colorCode(r, g, b):
    r = roundInonebyten(r)
    g = roundInonebyten(g)
    b = roundInonebyten(b)
    # Walkable - Green
    if r == Decimal(str(0.00)) and g == Decimal(str(1.00)) and b == Decimal(str(0.00)):
        #print "Walk"        
        return "1"
    # Blocking - Red
    elif r == Decimal(str(1.0)) and g == Decimal(str(0.0)) and b == Decimal(str(0.0)):
        #print "Block"
        return "5"
    # Water - Blue
    elif r == Decimal(str(0.0)) and g == Decimal(str(0.0)) and b == Decimal(str(1.0)):
        #print "Water"
        return "W"
    # Swimming - Light Blue
    elif r == Decimal(str(0.0)) and g == Decimal(str(0.80)) and b == Decimal(str(1.0)):
        #print "Swimming"
        return "7"    
    # Fishing - Aqua Blue
    elif r == Decimal(str(0.0)) and g == Decimal(str(0.70)) and b == Decimal(str(0.50)):
        #print "Fishing"
        return "10"
    # Snow - White
    elif r == Decimal(str(1.0)) and g == Decimal(str(1.0)) and b == Decimal(str(1.0)):
        #print "Snow"
        return "8"
    # Ice Skating - Darker White
    elif r == Decimal(str(0.5)) and g == Decimal(str(0.5)) and b == Decimal(str(0.5)):
        #print "IceSkating"
        return "9"
    # Skate Boarding - Darker White
    elif r == Decimal(str(0.9)) and g == Decimal(str(0.4)) and b == Decimal(str(0.0)):
        #print "Skate Boarding"
        return "15"
    # Dance - Light Black    
    elif r == Decimal(str(0.5)) and g == Decimal(str(0.0)) and b == Decimal(str(0.5)):
        #print "Dance"
        return "11"
    # Grinding - Darker White
    elif r == Decimal(str(0.2)) and g == Decimal(str(0.2)) and b == Decimal(str(0.4)):
        #print "Grinding"
        return "16" 
    # Mid Ramp - Light Black    
    elif r == Decimal(str(0.2)) and g == Decimal(str(0.2)) and b == Decimal(str(0.2)):
        #print "Mid Ramp"
        return "17"     
    # Ramp - Light Black    
    elif r == Decimal(str(0.2)) and g == Decimal(str(0.0)) and b == Decimal(str(0.2)):
        #print "Ramp"
        return "18"
    else:
        return "1"
    '''
    #print (str(r) + "," + str(g) + "," + str(b))
    if r == float(1) and g == float(1) and b == float(1):
        # "white" - Snow tiles
        return "8"
    elif r == 0.0 and g == 0.0 and b == 0.0:
        # "black" - Ice
        return "9"
    elif r == 1.0 and g == 0.0 and b == 0.0:
        # "red" - Blocking Tiles
        return "5"
    elif r == 0.0 and g == 1.0 and b == 0.0:
        # "green" - Walkable
        return "1"   
    elif r == 0.0 and g == 0.0 and b == 1.0:
        # "blue"
        return "7"
    elif r == 0.7 and g == 0.7 and b == 0.7:
        # "blue"
        return "9"
    else:
        #return "black"
        return "1"
    '''

def writeXML(fileName, newData):
    #doc = minidom.parseString(newData)
    #newHeightMap = doc.getElementsByTagName("heightmapexport")[0]
    
    doc = minidom.parse(fileName)
    try:
        oldHeightMap = doc.getElementsByTagName("heightmapexport")[0]
    except:
        oldHeightMap = minidom.parseString("<heightmapexport></heightmapexport>").getElementsByTagName("heightmapexport")[0]
        ''' no height map data existing inside xml file'''
    
    # replace Element
    ''' 
    1. convert complete xml into string : doc.toxml()
    2. oldHeightMap element into string : oldHeightMap.toxml()
    3. newHeightMap element into string : newHeightMap.toxml() 
    4. replace old HeightMap element with new HeighMap element into complete xml string
       doc.toxml().replace(oldHeightMap.toxml(),newHeightMap.toxml()) 
    5. convert complete xml into xml format 
    
    '''
    '''
    isinstance(newData, str) ; is newData an instance of string
    newDate can be : 
    1. String or 
    2. xml element (xml.dom.minodom.Document().createElement("elementName")
    '''
    if isinstance(newData, str):
        if oldHeightMap.toxml() == "<heightmapexport/>":
            newXML = minidom.parseString(doc.toxml().replace("</parallax>", "</parallax>\r\n\t\t" + newData))
        else:
            newXML = minidom.parseString(doc.toxml().replace(oldHeightMap.toxml(), newData))
    else:
        if oldHeightMap.toxml() == "<heightmapexport/>":
            newXML = minidom.parseString(doc.toxml().replace("</parallax>", "</parallax>\r\n\t\t" + newData.toprettyxml()))
        else:
            newXML = minidom.parseString(doc.toxml().replace(oldHeightMap.toxml(), newData.toprettyxml()))
  
    return newXML
    
    
    
    
    '''
    child = doc.childNodes
    for node in child:
            try:
                print node.toxml()
            except:
                pass
    print heightData.toxml()
    '''

def generateCode(fileName, division):
    if fileName == "":
         OpenMaya.MGlobal.displayError("No filename provider")
    if (division < 1) or (division > 64):
        OpenMaya.MGlobal.displayError("Divisions out of bound - must be between 1 and 64")
    else:
        ''' find MetaplaceMesh 
        cmds.ls("MetaplaceMesh) -------------------'''
        """
        INPUT:  m_objName = '|group2|skinnedMesh'
                full path to kTransform object stored in scene
        RETURN: True - if m_objName has any skinCluster, False - otherwise
        """
    
        
        ''' STEP 1 : Get Bounding Box of mesh '''            
        #print listMesh("MetaplaceHeightDataShape")
        
        meshFullPath, meshDagPath = listMesh("MetaplaceHeightDataShape")
        mesh = OpenMaya.MFnMesh(meshDagPath)
        numOfVertices = mesh.numVertices()
        #print meshFullPath
        #print meshDagPath
        
        
        ''' Finding the bounding box '''
        try:
            meshDagPath.extendToShape()
        except:
            pass
    
        fDagNode = OpenMaya.MFnDagNode(meshDagPath)
        bbox = fDagNode.boundingBox()
        min = OpenMaya.MPoint()
        max = OpenMaya.MPoint()
        min = bbox.min()
        max = bbox.max()
        
        minX = int(min.x / 100)
        minZ = int(min.z / 100)
        ''' 
        adding 1 bcz one column/width has 2 vertex
        and one row/height has 2 vertex as well
        so to read information of all the vertex
        we will have to add 1 in width and height
        '''
        width = (int(bbox.width() / 100) * int(division)) + 1 
        ''' X-axis'''
        height = (int(bbox.depth() / 100) * int(division)) + 1
        ''' 
        Z-axis 
        Maya's depth is Metaplace's height
        Maya's Y-axis is up and Metaplace's Z axis is up
        
        
        '''
        '''
        Temporarily using cmds. command, later needs to be changed to OpenMaya
        
        '''
        print "Division : " + str(division)
        print "Width : " + str(width)
        print "Height : " + str(height)
        try:
            width = cmds.getAttr('MetaplaceHeightDataPlane.subdivisionsWidth') + 1
            height = cmds.getAttr('MetaplaceHeightDataPlane.subdivisionsHeight') + 1
        except:
            print "----------------------------------------------------------------------"
            print "History is deleted on Height Map, It might look incorrect in the game"
            print "----------------------------------------------------------------------"
        numPixels = width * height
        
        ''' STEP 2 : Read all vertex position  and vertex color '''
        positionList = []
        colorList = []
        positionList, colorList = getVertexInformation("MetaplaceHeightDataShape")
        ''' Metaplace read the reversed rows and columns for vertex position and color 
            but reversing the array will only reverse the rows.
        '''
        positionList.reverse()
        #colorList.reverse()
        
        
        heightmapexportElement = minidom.Document().createElement("heightmapexport")
        '''
        1. minidom.parseString("<width>""</width") : to convert string to xml document
        2. getElementByTagName("width") : to convert xml Document into element bcz only element can be added as child (not complete document is added as child)
        3. getElementByTagName("width")[0] : if there are more than one "width" we need just the fisrt one
        4. appendChild : append the created element into heightmapexport xml Document
        
        '''
        heightmapexportElement.appendChild(minidom.parseString("<width>" + str(width) + "</width>\r\n").getElementsByTagName("width")[0])
        heightmapexportElement.appendChild(minidom.parseString("<height>" + str(height) + "</height>\r\n").getElementsByTagName("height")[0])
        heightmapexportElement.appendChild(minidom.parseString("<minx>" + str(minX) + "</minx>").getElementsByTagName("minx")[0])
        heightmapexportElement.appendChild(minidom.parseString("<miny>" + str(minZ) + "</miny>").getElementsByTagName("miny")[0])
        heightmapexportElement.appendChild(minidom.parseString("<divisions>" + str(division) + "</divisions>").getElementsByTagName("divisions")[0])
        
        heightmapexport = "<heightmapexport>\r\n"
        heightmapexport += "\t\t\t<width>" + str(width) + "</width>" + "\r\n"
        heightmapexport += "\t\t\t<height>" + str(height) + "</height>" + "\r\n"
        heightmapexport += "\t\t\t<minx>" + str(minX) + "</minx>" + "\r\n"
        heightmapexport += "\t\t\t<miny>" + str(minZ) + "</miny>" + "\r\n"
        heightmapexport += "\t\t\t<divisions>" + str(division) + "</divisions>" + "\r\n"
        
        
        heightData = "\t\t\t<heightdata>\r\n"
        
        for i in range(0, height):    
            ''' 
            rows = height
            column = width
            '''
            
            heightData += "\t\t\t\t<row" + str(i + 1).zfill(3) + "> " 
            columnValue = ""
            for j in range(0, width):
                '''
                1. use only position[j][1] - because we just need y- value ( position [j] = [x,y,z] ) 
                2. divide position[j][1] / 100 to convert it from cm to m
                3. round the value to only 6 digits after decimal
                4. we are using positionList[width- j] to reverse the column bcz metaplace read reversed rows and column.
                '''
                #columnValue += str((i * (width)) + ((width) - j)) + " "
                value = str(round((positionList[((i * (width)) + ((width) - j)) - 1][1]) / 100, 6))
                columnValue += str(Decimal(value).quantize(Decimal('1.000000'))) + " "      
            heightData += columnValue + "</row" + str(i + 1).zfill(3) + ">\r\n" 
        
        
        
        heightData += "\t\t\t</heightdata>\r\n"
        
        heightmapexportElement.appendChild(minidom.parseString(heightData).getElementsByTagName("heightdata")[0])
        
        
        """ this code is to read and write vertex colors to xml
        colorData = "\t\t\t<colorData>\r\n"
         
        for i in range(0, height):    
            ''' 
            rows = height
            column = width
            '''
            colorData += "\t\t\t\t<row" + str(i + 1).zfill(3) + ">" 
            columnValue = ""
            for j in range(0, width):
                '''
                1. use only position[j][1] - because we just need y- value ( position [j] = [x,y,z] ) 
                2. divide position[j][1] / 100 to convert it from cm to m
                3. round the value to only 6 digits after decimal
                4. we are using positionList[width- j] to reverse the column bcz metaplace read reversed rows and column.
                '''
                columnValue += str((colorList[(i * (width - 1)) + ((width - 1) - j) + 1])).zfill(6) + " " 
                
            colorData += columnValue.strip(",") + "</row" + str(i + 1).zfill(3) + ">\r\n" 
            colorData += "\t\t\t</colorData>\r\n"
        """
        
        
        colorData = "\t\t\t<colorData>\r\n"
        colorData += "\t\t\t\t<faces>" + str(len(colorList) / 4) + "</faces>\r\n" 
        
        columnValue = "\t\t\t\t<tiles>"
        for i in range(1, len(colorList) + 1):
            ''' Because we want to do calculation on each face 
                "if" condition is set to make sets of 4 vertices
                combined color is created by adding and averaging the color of all 4 vertices of a face.
            
            '''
            if (not (i == 0)) and (fmod(i, 4) == 0):
                r = (float(colorList[i - 1][0]) + float(colorList[i - 2][0]) + float(colorList[i - 3][0]) + float(colorList[i - 4][0])) / 4
                g = (float(colorList[i - 1][1]) + float(colorList[i - 2][1]) + float(colorList[i - 3][1]) + float(colorList[i - 4][1])) / 4
                b = (float(colorList[i - 1][2]) + float(colorList[i - 2][2]) + float(colorList[i - 3][2]) + float(colorList[i - 4][2])) / 4
                a = (float(colorList[i - 1][3]) + float(colorList[i - 2][3]) + float(colorList[i - 3][3]) + float(colorList[i - 4][3])) / 4
                columnValue += colorCode(r, g, b) + " "
        columnValue += "\r\n\t\t\t\t</tiles>\r\n"
        colorData += columnValue 
        colorData += "\t\t\t</colorData>\r\n"
        
        heightmapexportElement.appendChild(minidom.parseString(colorData).getElementsByTagName("colorData")[0])
    
        heightmapexport += heightData
        heightmapexport += colorData
        heightmapexport += "\t\t</heightmapexport>"
        
        newXML = writeXML(fileName, heightmapexport)
        #newXML = writeXML(fileName, heightmapexportElement)
        
        f = open(fileName, "w")
        f.write(newXML.toxml())
        f.close()
        return "successfully generated Heightmap data"
    return "failed to generate Heightmap data"
    
'''
How to use :
generateCode is the main function which takes 2 arguments
1. xmlfile : path of the file where you want to update the height data
2. density of generated code.

eg. 
generateCode("D:/height.xml", 1)
'''
    

