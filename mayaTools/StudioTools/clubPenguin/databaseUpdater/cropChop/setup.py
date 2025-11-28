from distutils.core import setup
from glob import glob 
import os,sys
import py2exe
#import xml.etree.ElementTree 

#sys.path.append("Z:\\Art_Tools\\maya\\python\\imagination\\renderTool\\site-packages")
#sys.path.append("Z:\\Art_Tools\\python\\Libs\\2.6\\PyQt64bit\\Lib\\site-packages")
#sys.path.append("Z:\\Art_Tools\\maya\\python\\clubPenguin\\DatabaseUpdater")


from distutils.core import setup as setup

setup(options = {"py2exe": {"dll_excludes": ["MSVCP90.dll"]}   })
import py2exe
#setup(windows=[{"script":"test.py"}], options={"py2exe":{"includes":["sip"]}})
setup(console=[{"script":'Z:\\Art_Tools\\maya\\python\\clubPenguin\\databaseUpdater\\cropChop\\cropChop.py'}],data_files = [], options={"py2exe":{"includes":["sip","PIL"]}})
#setup(console=[{"script":'Z:\Art_Tools\maya\python\clubPenguin\databaseUpdater\CP_inventory.py'}],options={"py2exe":{"includes":["sip","ElementTree"]}})


#setup(console=['Z:\Art_Tools\maya\python\clubPenguin\databaseUpdater\CP_inventory.py'])
#setup(console=['test.py'])