from distutils.core import setup
from glob import glob 
import os,sys
import py2exe
import xml.etree.ElementTree 

#sys.path.append("Z:\\Art_Tools\\maya\\python\\imagination\\renderTool\\site-packages")
#sys.path.append("Z:\\Art_Tools\\python\\Libs\\2.6\\PyQt64bit\\Lib\\site-packages")
from distutils.core import setup as setup

setup(options = {"py2exe": {"dll_excludes": ["MSVCP90.dll"]}   })
#setup(console=[{"script":"CP_inventory.py"}],data_files = ['C:\\PyQt_26_32bit\\Lib\\site-packages\\PyQt4\\QtGui4.dll',], options={"py2exe":{"includes":["sip","ElementTree","PyQt4"]}})
setup(console=[{"script":"CP_inventory.py"}],options={"py2exe":{"includes":["sip","ElementTree"]}})
