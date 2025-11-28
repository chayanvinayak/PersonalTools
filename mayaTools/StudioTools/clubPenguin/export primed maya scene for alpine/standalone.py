import maya.standalone
import exportFiles,sys,os
sys.path.append(os.path.dirname(__file__))
fileName =  sys.argv[0]
maya.standalone.initialize()
exportFiles.exportOnebyOne(fileName)
os._exit(0)