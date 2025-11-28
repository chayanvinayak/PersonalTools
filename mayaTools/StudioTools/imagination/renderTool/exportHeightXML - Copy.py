import sys
#from xml.dom.minidom import parse, parseString
from xml.dom import minidom
path = sys.path
new_path = "C:/Program Files/Autodesk/Maya2012/Python/lib/site-packages"
if not (new_path in path):
    sys.path.append(new_path)
try:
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
            # create MObject and connect with current item
            m_objNameMObj = OpenMaya.MObject(m_objCurr)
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
 
    # go througt selection
    while not iterSel.isDone():
 
        # get dagPath
        dagPath = OpenMaya.MDagPath()
        iterSel.getDagPath(dagPath)
 
        # create empty point array
        inMeshMPointArray = OpenMaya.MPointArray()
        # create empty color array
        imMeshMColorArray = OpenMaya.MColorArray()
 
        # create function set and get points in world space
        currentInMeshMFnMesh = OpenMaya.MFnMesh(dagPath)
        currentInMeshMFnMesh.getPoints(inMeshMPointArray, OpenMaya.MSpace.kWorld)
        # get vertex color information 
        currentInMeshMFnMesh.getVertexColors(imMeshMColorArray)
        
         
        # put each point to a list
        positionList = []
        colorList = []
 
        for i in range(inMeshMPointArray.length()) : 
            positionList.append([inMeshMPointArray[i][0], inMeshMPointArray[i][1], inMeshMPointArray[i][2]])
        
        for i in range(inMeshMPointArray.length()) : 
            colorList.append([imMeshMColorArray[i][3], imMeshMColorArray[i][0], imMeshMColorArray[i][1], imMeshMColorArray[i][2]])

 
        return positionList, colorList


def writeXML(fileName, newData):
    
    #xml = "Z:/ThemePark/renders/environment/north/hub/nor_hub_mai/nor_hub_mai.xml"
    fileName = "Z:/ThemePark/renders/environment/north/hub/nor_hub_mai/nor_hub_mai.xml"
    doc = minidom.parse(fileName)
    node = doc.documentElement
    books = doc.getElementsByTagName("world")[0]
    heightData = books.getElementsByTagName("heightmapexport")[0]
    try:
        doc.replaceChild(heightData, "")
    except:
        pass
    child = doc.childNodes
    for node in child:
            try:
                print node.toxml()
            except:
                pass
    print heightData.toxml()


def generateCode(fileName, division):
    if fileName == "":
         OpenMaya.MGlobal.displayError("No filename provider")
    if (division < 1) or (division > 64):
        OpenMaya.MGlobal.displayError("Divisions out of bound - must be between 1 and 64")
        
    ''' find MetaplaceMesh 
    cmds.ls("MetaplaceMesh) -------------------'''
    """
    INPUT:  m_objName = '|group2|skinnedMesh'
            full path to kTransform object stored in scene
    RETURN: True - if m_objName has any skinCluster, False - otherwise
    """

    
    ''' STEP 1 : Get Bounding Box of mesh '''            
    print listMesh("MetaplaceHeightDataShape")
    
    meshFullPath, meshDagPath = listMesh("MetaplaceHeightDataShape")
    mesh = OpenMaya.MFnMesh(meshDagPath)
    numOfVertices = mesh.numVertices()
    print meshFullPath
    print meshDagPath
    
    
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
    width = int(bbox.width() / 100) + 1 
    #print width
    ''' X-axis'''
    height = int(bbox.depth() / 100) + 1
    #print height
    ''' 
    Z-axis 
    Maya's depth is Metaplace's height
    Maya's Y-axis is up and Metaplace's Z axis is up
    '''
    numPixels = width * height
    
    ''' STEP 2 : Read all vertex position  and vertex color '''
    positionList = []
    colorList = []
    positionList, colorList = getVertexInformation("MetaplaceHeightDataShape")
    ''' Metaplace read the reversed rows and columns for vertex position and color 
        but reversing the array will only reverse the rows.
    '''
    positionList.reverse()
    colorList.reverse()

    heightData = "<heightdata>\r\n"
    for i in range(0, height):    
        ''' 
        rows = height
        column = width
        '''
        heightData += "\t<row" + str(i + 1).zfill(3) + ">" 
        columnValue = ""
        for j in range(0, width):
            '''
            1. use only position[j][1] - because we just need y- value ( position [j] = [x,y,z] ) 
            2. divide position[j][1] / 100 to convert it from cm to m
            3. round the value to only 6 digits after decimal
            4. we are using positionList[width- j] to reverse the column bcz metaplace read reversed rows and column.
            '''
            columnValue += str(round((positionList[(i * (width - 1)) + ((width - 1) - j) + 1][1]) / 100, 6)) + " "      
            #print(str(positionList[i + j][2]) + ",")
        heightData += columnValue.strip(",") + "</row" + str(i).zfill(3) + ">" + "\r\n"
    
    heightData += "</heightdata>"
    
    
 
    colorData = "<colorData>\r\n"
    for i in range(0, height):    
        ''' 
        rows = height
        column = width
        '''
        colorData += "\t<row" + str(i + 1).zfill(3) + ">" 
        columnValue = ""
        for j in range(0, width):
            '''
            1. use only position[j][1] - because we just need y- value ( position [j] = [x,y,z] ) 
            2. divide position[j][1] / 100 to convert it from cm to m
            3. round the value to only 6 digits after decimal
            4. we are using positionList[width- j] to reverse the column bcz metaplace read reversed rows and column.
            '''
            columnValue += str((colorList[(i * (width - 1)) + ((width - 1) - j) + 1])) + " "     
            
            #print(str(positionList[i + j][2]) + ",")
        colorData += columnValue.strip(",") + "</row" + str(i).zfill(3) + ">" + "\r\n"
    
    colorData += "</colorData>"
    
    print(heightData)
    print(colorData)
  
    
    
generateCode("Z:/ThemePark/renders/environment/north/hub/nor_hub_mai/nor_hub_mai.xml", 1)

    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    ''' Building the data '''
    heightPols = [float(numPixels)]
    colorPixels = [float(4 * numPixels)]
        
    ''' For each height map pixel, find the nearest vertex '''
    
    for i in range(0, numPixels):
        x = float(minX + float(1.0) / division * (i % width))
        y = float(minZ + float(1.0) / division * (i / width))
        #print "X : " + str(x) + "   Y : " + str(y)
            
        closest = -1
        min_d2 = float(0.0)
        
        for j in range(0, numOfVertices):
            dx = x - mPointArray[j].x / float(100)
            dy = y - mPointArray[j].z / float(100) 
            ''' Z because in Maya up vector is Y
                 and in metaplace up vector is Z 
                 so this calculation will flip 
                 z-y axis data.
            '''
            d2 = dx * dx + dy * dy
            #print "dX : " + str(dx) + "   dY : " + str(dy)
            
            if (closest == -1) or (d2 < min_d2):
                closest = j
                min_d2 = d2
        
            ''' use the nearest vertex to set the height value (in m) and color (if available) '''
            heightPols = float(mPointArray[closest].y / float(100))
    
            if (hasColor):        
                colorPixels[4 * i + 0] = colorArray[closest].a        
                colorPixels[4 * i + 1] = colorArray[closest].r          
                colorPixels[4 * i + 2] = colorArray[closest].g            
                colorPixels[4 * i + 3] = colorArray[closest].b 
            
    print("<heightmapexport>\r\n")
    print("<width>    " + str(width) + "    </width>\r\n")
    print("<height>   " + str(height) + "    </height>\r\n")
    print("<minx>     " + str(iminx) + "    </minx>\r\n")
    print("<miny>     " + str(iminz) + "    </miny>\r\n")
    print("<divisions>  " + str(division) + " </divisions>\r\n") 
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    

    
    meshFullPath, meshDagPath = listMesh("MetaplaceHeightDataShape")
    print meshFullPath
    print meshDagPath

    mesh = OpenMaya.MFnMesh(meshDagPath)
    numOfVertices = mesh.numVertices()

    ''' Copying vertex list for this mesh into the given point array. '''
    mPointArray = OpenMaya.MPointArray()
    mesh.getPoints(mPointArray)
    print numOfVertices
    
    ''' Copying color array for this mesh into the given color array. '''
    mColorArray = OpenMaya.MColorArray()
    hasColor = 1
    
    try:
        mesh.getColor(mColorArray)
    except:
        hasColor = 0
    
    ''' Get Bounding Box of mesh '''     
    ''' 
    min = max = OpenMaya.MPoint() 
    - is INCORRECT
        because as soon as you change the value of min
        max will be changed as well because they are
        pointing to the same memory address.
    '''
    min = OpenMaya.MPoint()
    max = OpenMaya.MPoint()
    
    ''' 
    min.x = max.x = float(mPointArray[0].x)
    min.y = max.y = float(mPointArray[0].y)
    min.z = max.z = float(mPointArray[0].z)
    
    - is correct 
        because min and max are already declared. '''
    
    min.x = float(mPointArray[0].x)
    max.x = float(mPointArray[0].x)
    min.y = float(mPointArray[0].y)
    max.y = float(mPointArray[0].y)
    min.z = float(mPointArray[0].z)
    max.z = float(mPointArray[0].z)
    
    '''
    for i in mPointArray will crash maya because mPointArray is not a 
    regular python array its a specialized array.
    '''
    
    for i in range(1, mPointArray.length()):
         #print mPointArray[i].x
         if mPointArray[i].x < min.x:
             min.x = float(mPointArray[i].x)
         if mPointArray[i].x > max.x:
             max.x = float(mPointArray[i].x)
         if mPointArray[i].y < min.y:
             min.y = float(mPointArray[i].y)
         if mPointArray[i].y > max.y:
             max.y = float(mPointArray[i].y)
         if mPointArray[i].z < min.z:
             min.z = float(mPointArray[i].z)
         if mPointArray[i].z > max.z:
             max.z = float(mPointArray[i].z)
             
             
    ''' Rounding the values and converting them from centimeters to meters '''         
    iminx = round(float(min.x / float(100)))
    imaxx = round(float(max.x / float(100)))
    iminy = round(float(min.y / float(100)))
    imaxy = round(float(max.y / float(100)))
    iminz = round(float(min.z / float(100)))
    imaxz = round(float(max.z / float(100)))

    ''' getting the grid size based on bounding box '''
    width = division * (imaxx - iminx) + 1 
    height = division * (imaxz - iminz) + 1 
    numPixels = width * height
    
    
    ''' Building the data '''
    heightPols = [float(numPixels)]
    colorPixels = [float(4 * numPixels)]
    
    ''' For each height map pixel, find the nearest vertex '''
    
    for i in range(0, numPixels):
        x = float(iminx + float(1.0) / division * (i % width))
        y = float(iminz + float(1.0) / division * (i / width))
        print "X : " + str(x) + "   Y : " + str(y)
            
        closest = -1
        min_d2 = float(0.0)
        
        for j in range(0, numOfVertices):
            dx = x - mPointArray[j].x / float(100)
            dy = y - mPointArray[j].z / float(100) 
            ''' Z because in Maya up vector is Y
                 and in metaplace up vector is Z 
                 so this calculation will flip 
                 z-y axis data.
            '''
            d2 = dx * dx + dy * dy
            print "dX : " + str(dx) + "   dY : " + str(dy)
            
            if (closest == -1) or (d2 < min_d2):
                closest = j
                min_d2 = d2
        
            ''' use the nearest vertex to set the height value (in m) and color (if available) '''
            heightpols[i] = float(mPointArray[closest].y / float(100))
    
            if (hasColor):        
                colorPixels[4 * i + 0] = colorArray[closest].a;            
                colorPixels[4 * i + 1] = colorArray[closest].r;            
                colorPixels[4 * i + 2] = colorArray[closest].g;            
                colorPixels[4 * i + 3] = colorArray[closest].b;            
            
            
            
            
                   
        

generateCode("xml", 1)

















fileName = "C:/file.xml"
division = 1

print listMesh("MetaplaceHeightDataShape")

meshFullPath, meshDagPath = listMesh("MetaplaceHeightDataShape")
print meshFullPath
print meshDagPath

mesh = OpenMaya.MFnMesh(meshDagPath)
numOfVertices = mesh.numVertices()

''' Copying vertex list for this mesh into the given point array. '''
mPointArray = OpenMaya.MPointArray()
mesh.getPoints(mPointArray)
print numOfVertices

''' Copying color array for this mesh into the given color array. '''
mColorArray = OpenMaya.MColorArray()
hasColor = 1
    
try:
    mesh.getColor(mColorArray)
except:
    hasColor = 0

''' Get Bounding Box of mesh '''     
Bbox = OpenMaya.MBoundingBox(meshDagPath)           
print listMesh("MetaplaceHeightDataShape")

meshFullPath, meshDagPath = listMesh("MetaplaceHeightDataShape")
print meshFullPath
print meshDagPath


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



width = int(bbox.width() / 100) + 1 
''' X-axis'''
depth = int(bbox.depth() / 100) + 1
''' Z-axis'''
numPixels = width * height


''' Building the data '''
heightPols = [float(numPixels)]
colorPixels = [float(4 * numPixels)]
    
''' For each height map pixel, find the nearest vertex '''

for i in range(0, numPixels):
    x = float(iminx + float(1.0) / division * (i % width))
    y = float(iminz + float(1.0) / division * (i / width))
    print "X : " + str(x) + "   Y : " + str(y)
        
    closest = -1
    min_d2 = float(0.0)
    
    for j in range(0, numOfVertices):
        dx = x - mPointArray[j].x / float(100)
        dy = y - mPointArray[j].z / float(100) 
        ''' Z because in Maya up vector is Y
             and in metaplace up vector is Z 
             so this calculation will flip 
             z-y axis data.
        '''
        d2 = dx * dx + dy * dy
        #print "dX : " + str(dx) + "   dY : " + str(dy)
        
        if (closest == -1) or (d2 < min_d2):
            closest = j
            min_d2 = d2
    
        ''' use the nearest vertex to set the height value (in m) and color (if available) '''
        heightPols = float(mPointArray[closest].y / float(100))

        if (hasColor):        
            colorPixels[4 * i + 0] = colorArray[closest].a        
            colorPixels[4 * i + 1] = colorArray[closest].r          
            colorPixels[4 * i + 2] = colorArray[closest].g            
            colorPixels[4 * i + 3] = colorArray[closest].b 
        
print("<heightmapexport>\r\n")
print("<width>    " + str(width) + "    </width>\r\n")
print("<height>   " + str(height) + "    </height>\r\n")
print("<minx>     " + str(iminx) + "    </minx>\r\n")
print("<miny>     " + str(iminz) + "    </miny>\r\n")
print("<divisions>  " + str(division) + " </divisions>\r\n")   







import maya.OpenMaya as OpenMaya

selectList = OpenMaya.MSelectionList()
OpenMaya.MGlobal.getActiveSelectionList(selectList)
dagpath = OpenMaya.MDagPath()

selectList.getDagPath(0, dagpath)
dagpath.extendToShape()
fDagNode = OpenMaya.MFnDagNode(dagpath)

bbox = fDagNode.boundingBox()
print bbox.width()
print bbox.height()






