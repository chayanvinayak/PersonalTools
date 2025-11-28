#####################################
# Club Pengiun Igloo XML Handler
# matt.antoski@disney.com
#####################################

import xml.etree.ElementTree as ET

class cpIglooXMLHandler():
    "XML Object"    
    
    def returnValueByName(self,xmlFile=None,fileName=None,tagName=None):
        
        #fileName hack to handle orientation images
        suffixChars = ''
        #remove last for digits
        i=0
        for char in fileName:
            #print char
            if fileName[len(fileName)-5] == "_" and fileName[len(fileName)-4] == '0':
                if i > len(fileName)-6:
                    suffixChars += char
            i += 1
        
        fileName = fileName.replace(suffixChars,"")

        tagValue = []
        tree = ET.parse(xmlFile)
        root = tree.getroot()
    
        sprite = root.findall("sprites/sprite/")

        i=0
        for tag in sprite:    
            if root.findall("sprites/sprite/name")[i].text == fileName:
                tagValue = root.findall("sprites/sprite/"+tagName)
                break
            i += 1

        if tagValue:        
            return tagValue[i].text

def getOriginX(xmlFile,fileName):
    "get the tX value from the xml"
    g = cpIglooXMLHandler()
    tXValue = g.returnValueByName(xmlFile,fileName,"x")
    return tXValue

def getOriginY(xmlFile,fileName):
    "get the tY value from the xml"
    g = cpIglooXMLHandler()
    tYValue = g.returnValueByName(xmlFile,fileName,"y")
    return tYValue
    
def getTX(xmlFile,fileName):
    "get the tX value from the xml"
    g = cpIglooXMLHandler()
    tXValue = g.returnValueByName(xmlFile,fileName,"tX")
    return tXValue

def getTY(xmlFile,fileName):
    "get the tY value from the xml"
    g = cpIglooXMLHandler()
    tYValue = g.returnValueByName(xmlFile,fileName,"tY")
    return tYValue

def getScaleX(xmlFile,fileName):
    "get the sX value from the xml"
    g = cpIglooXMLHandler()
    scaleXValue = g.returnValueByName(xmlFile,fileName,"scaleX")
    return scaleXValue

def getScaleY(xmlFile,fileName):
    "get the scaleY value from the xml"
    g = cpIglooXMLHandler()
    scaleYValue = g.returnValueByName(xmlFile,fileName,"scaleY")
    return scaleYValue
    
def getSelectionRectLeft(xmlFile,fileName):
    g = cpIglooXMLHandler()
    selectionRectLeftValue = g.returnValueByName(xmlFile,fileName,"selectionRectLeft")
    return selectionRectLeftValue

def getSelectionRectTop(xmlFile,fileName):
    g = cpIglooXMLHandler()
    selectionRectTopValue = g.returnValueByName(xmlFile,fileName,"selectionRectTop")
    return selectionRectTopValue

def getSelectionRectRight(xmlFile,fileName):
    g = cpIglooXMLHandler()
    selectionRectRightValue = g.returnValueByName(xmlFile,fileName,"selectionRectRight")
    return selectionRectRightValue

def getSelectionRectBottom(xmlFile,fileName):
    g = cpIglooXMLHandler()
    selectionRectBottomValue = g.returnValueByName(xmlFile,fileName,"selectionRectBottom")
    return selectionRectBottomValue

def animationFrames(xmlFile,fileName):
    pass