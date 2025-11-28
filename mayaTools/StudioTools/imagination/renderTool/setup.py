from distutils.core import setup
from glob import glob 
import os,sys
print os.path.dirname(__file__) + "\\site-packages"
print os.path.dirname(sys.executable)
print "\n\n\n\n"
sys.path.append("Z:\\Art_Tools\\maya\\python\\imagination\\renderTool\\site-packages")
import py2exe

setup(console=['CP_inventory.py'])
