from distutils.core import setup
from glob import glob 
import os,sys
import py2exe
#sys.path.append(r'C:\Program Files\Autodesk\Maya2012\bin')
#sys.path.append(r'C:\Program Files\Autodesk\Maya2012\bin')
#import xml.etree.ElementTree 

#import maya.standalone
#import maya.cmds as cmds
#sys.path.append("Z:\\Art_Tools\\maya\\python\\imagination\\renderTool\\site-packages")
#sys.path.append("Z:\\Art_Tools\\python\\Libs\\2.6\\PyQt64bit\\Lib\\site-packages")
#sys.path.append("Z:\\Art_Tools\\maya\\python\\clubPenguin\\DatabaseUpdater")


from distutils.core import setup as setup

setup(options = {"py2exe": {"dll_excludes": ["MSVCP90.dll"]}   })
import py2exe
#setup(windows=[{"script":"test.py"}], options={"py2exe":{"includes":["sip"]}})
setup(console=[{"script":'Z:\Art_Tools\maya\python\clubPenguin\IglooAutomationTool\mmfMakerStandalone.py'}],data_files = ['C:\\PyQt_26_32bit\\Lib\\site-packages\\PyQt4\\QtGui4.dll',r'C:\Program Files\Autodesk\Maya2012\bin\OpenMaya.dll',r'Z:\Art_Tools\maya\python\clubPenguin\IglooAutomationTool\cpMayafy.py','Z:\Art_Tools\maya\python\clubPenguin\cpErrorHandler.py'], options={"py2exe":{"includes":["sip","OpenMaya","PyQt4"]}})
#setup(console=[{"script":'Z:\Art_Tools\maya\python\clubPenguin\databaseUpdater\CP_inventory.py'}],options={"py2exe":{"includes":["sip","ElementTree"]}})


#setup(console=['Z:\Art_Tools\maya\python\clubPenguin\databaseUpdater\CP_inventory.py'])
#setup(console=['test.py'])