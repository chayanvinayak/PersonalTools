import maya.mel as mel
from pymel.core import *

def sortByComponent(mode):
    modeDict = {"edges": (5000, "e", "f"),"tris":(5000, "t", "v"),"faces":(2500, "f", "v"),"verts":(2500, "v", "f")}
    searchRange, searchFlag, secondarySort = modeDict[mode]
    componentDict = {}
    Yincr = 0
    meshesInScene = ls(type="mesh")
    for eachMesh in meshesInScene:
        numberOfComps = mel.eval("polyEvaluate -" + searchFlag + " " + eachMesh + ";")
        if numberOfComps[0] in componentDict:
            componentDict[numberOfComps[0]].append(eachMesh)
        else:
            componentDict[numberOfComps[0]] = []
            componentDict[numberOfComps[0]].append(eachMesh)
        select(eachMesh, r=True)
        move(0, 0, 0, eachMesh, absolute=True)        
    if radioButtonGrp("gridOrRows", query=True, sl=True) == 2:
        for numCount in range(searchRange):
            if numCount in componentDict:
                Xincr = 0
                for countedMesh in componentDict[numCount]:
                    select(countedMesh, r=True)
                    Xincr += .81
                    move (Xincr, Yincr, 0, countedMesh, absolute=True)
                else:
                    Yincr += 1    
    else:            
        rowMemberCount = 0
        Xincr = 0
        gridValue = intField("gridField", query=True, value=True)
        for numCount in range(searchRange):
            if numCount in componentDict:
                secondaryDict = {}
                for countedMesh in componentDict[numCount]:
                    secondaryValue = mel.eval("polyEvaluate -" + secondarySort + " " + countedMesh + ";") 
                    if secondaryValue[0] in secondaryDict:
                        secondaryDict[secondaryValue[0]].append(countedMesh)
                    else:
                        secondaryDict[secondaryValue[0]] = []
                        secondaryDict[secondaryValue[0]].append(countedMesh)            
                for secondCount in range(2500):
                    if secondCount in secondaryDict:
                        secondaryDict[secondCount].sort()
                        for eachTwiceSorted in secondaryDict[secondCount]:
                            select(eachTwiceSorted, r=True)
                            Xincr += .81
                            move (Xincr, Yincr, 0, eachTwiceSorted, absolute=True)
                            rowMemberCount +=1
                            if rowMemberCount > gridValue:
                                Xincr = 0
                                Yincr += 1
                                rowMemberCount = 0
                
def componentSortUI():                
    if window("sortButtonWindow", query=True, exists=True):
            deleteUI("sortButtonWindow", window=True)
    Window = window("sortButtonWindow", title="Sort By Component", mnb=0, mxb=0)    
    columnLayout("topColumnSortButton")
    text(label="Sort by:")
    rowColumnLayout(nc=2)
    button(label="Tris", w=60, c='componentSort.sortByComponent("tris")')    
    button(label="Vertices", w=60, c='componentSort.sortByComponent("verts")')    
    button(label="Faces", w=60, c='componentSort.sortByComponent("faces")')    
    button(label="Edges", w=60, c='componentSort.sortByComponent("edges")')
    intField("gridField", value=30)
    text(label="Row length")
    setParent("topColumnSortButton")
    radioButtonGrp( "gridOrRows", labelArray2 = ['Grid', 'Rows'], numberOfRadioButtons=2, sl=1)
    
    showWindow(Window)
    window(Window, edit=True, tlc=[100, 0])