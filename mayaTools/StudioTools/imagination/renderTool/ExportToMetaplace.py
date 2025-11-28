import sys, os, stat, datetime, shutil   
path = sys.path
    
''' ----------------- Library Load ---------------------------------'''
'''-----------------------------------------------------------------'''
new_path = "Z:/Art_Tools/python/imagination"
if not (new_path in path):
    sys.path.append(new_path)
    try:
        from elementtree.ElementTree import *
    except:
        print("\n\nElementTree Library not loaded\n\n")
    try:
        import RenderTools
    except:
        print("RenderTool Library not loaded")
    try:
        import xmlMover
    except:
        print("Xml-Mover Library not loaded")        
        
    sys.path.remove(new_path)


def indent(elem, level=0):
    i = "\n" + level * "  "
    if len(elem):
        if not elem.text or not elem.text.strip():
            elem.text = i + "  "
        for e in elem:
            indent(e, level + 1)
            if not e.tail or not e.tail.strip():
                e.tail = i + "  "
        if not e.tail or not e.tail.strip():
            e.tail = i
    else:
        if level and (not elem.tail or not elem.tail.strip()):
            elem.tail = i
    
def RoomAssetCopy(xmlFile):            
    import os
    import stat
    import sys
    import datetime
    import shutil
    from xml.etree import ElementTree

    moveList = []
    unprocessedLayers = []
    timestampFolder = datetime.datetime.today()

    #Read the xml file's path (dirName) and save it in a variable.
    oldDirectory = (os.path.dirname(xmlFile) + "/")
    oldDirectory = oldDirectory.replace("\\", "/")
    baseDirectory = oldDirectory[21:]
    xmlBaseExt = os.path.basename(xmlFile)
    removeXmlExt = xmlBaseExt.split ('.')
    xmlBase = removeXmlExt[0]
    
    #from xml file, read unprocessed Layer paths and put them in a list
    unprocessedLayers.append(xmlFile)
    world = ElementTree.parse(xmlFile).getroot()
    parallaxElem = world.find(".//parallax")
    for each in parallaxElem:
      if each.tag == "layer_unprocessed":
        imagePath = each.text
        unprocessedLayers.append(imagePath)
    print "Got the list."    
     
    #Create a folder called C:\Temp\renders\ *(baseName of xml file)
    if not os.path.exists ('C:/Temp/renders/' + xmlBase):
        os.makedirs ('C:/Temp/renders/' + xmlBase)
    print "Made the new temp renders file."
        
    #Copy folders in the list to the new folder.
    for eachFile in unprocessedLayers:
      oldBase = os.path.basename(eachFile)
      newPath = ('C:/Temp/renders/' + xmlBase + '/' + oldBase)
      moveList.append(newPath)  
    copyingList = zip(unprocessedLayers, moveList)
    for each in copyingList:
      a, b = each
      a = a.replace("\\", "/")
      b = b.replace("\\", "/")
      if os.path.isfile(a):
          shutil.copy(a, b)
    for movedFile in moveList:
      if not os.access(movedFile, os.W_OK): 
          os.chmod(movedFile, stat.S_IWRITE) 


    for newXml in [newCheck for newCheck in moveList if newCheck.endswith(".xml")]:         
      #Edit the xml to point to the new temp images
      world = ElementTree.parse(newXml).getroot()
      parallaxElem = world.find(".//parallax")
      if parallaxElem != None:
        for each in parallaxElem:
          if each.tag == "layer_unprocessed":
              oldULPath = each.text
              fileName = os.path.basename(oldULPath)
              newULPath = ('C:/Temp/renders/' + xmlBase + '/' + fileName)
              each.text = newULPath
      indent(world)
      tree = ElementTree.ElementTree(world)
      tree.write(newXml)          
      #Send the new xml file to the Chopper.
      RenderTools.processXML(newXml)
      xmlChopped = newXml
      
    #Create a folder in Y:\\ms3_assets\*(dirName)\* (timestamp variable written year_month_date)
    timestampStringLong = str(timestampFolder)
    timestampString = timestampStringLong[:10]
    yPath = ('Y://ms4_assets/' + baseDirectory + timestampString + '/')
    if not os.path.exists (yPath):
      os.makedirs (yPath)
      
    #Copy xml file from the C: folder to the Y: folder.
    xmlBasename = os.path.basename(xmlChopped)
    finalXml = yPath + xmlBasename
    shutil.copy (xmlChopped, finalXml)

    #Run xmlMover on that xml file.
    
    xmlMover.xmlMover(finalXml)

    #Edit xml file to change all Y:\\ to http://dnhdevsb01.wdig.com/  and make sure that all slashes in the xml are /.
    f = open(finalXml, 'r')
    contents = f.read()
    f.close()
    contents = contents.replace("Y://", "http://dnhdevsb01.wdig.com/")
    f = open(finalXml, 'w')
    f.write(contents)
    f.close()   
    shutil.rmtree('C:/Temp/renders/' + xmlBase)
    
if __name__ == "__main__":
  import sys
  RoomAssetCopy(sys.argv[1])
  #RoomAssetCopy("Z:/ThemePark/renders/environment/north/hub/nor_hub_mai/nor_hub_flw.xml")
