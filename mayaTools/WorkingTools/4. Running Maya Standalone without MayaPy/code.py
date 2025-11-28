import os
import sys

#====================================================================#
#THESE ARE THE MISSING STUFF WHEN RUNNING python.exe compared with mayapy.exe
#====================================================================#

os.environ['MAYA_LOCATION'] = r'C:\Program Files (x86)\Autodesk\Maya2012'
os.environ['PYTHONHOME']    = r'C:\Program Files (x86)\Autodesk\Maya2012\Python'
os.environ['PATH'] = r'C:\Program Files (x86)\Autodesk\Maya2012\bin;' + os.environ['PATH']

sys.path.append(r'C:\Program Files (x86)\Autodesk\Maya2012\Python\lib\site-packages\setuptools-0.6c9-py2.6.egg')
sys.path.append(r'C:\Program Files (x86)\Autodesk\Maya2012\Python\lib\site-packages\pymel-1.0.0-py2.6.egg')
sys.path.append(r'C:\Program Files (x86)\Autodesk\Maya2012\Python\lib\site-packages\ipython-0.10.1-py2.6.egg')
sys.path.append(r'C:\Program Files (x86)\Autodesk\Maya2012\Python\lib\site-packages\ply-3.3-py2.6.egg')
sys.path.append(r'C:\Program Files (x86)\Autodesk\Maya2012\bin\python26.zip')
sys.path.append(r'C:\Program Files (x86)\Autodesk\Maya2012\Python\DLLs')
sys.path.append(r'C:\Program Files (x86)\Autodesk\Maya2012\Python\lib')
sys.path.append(r'C:\Program Files (x86)\Autodesk\Maya2012\Python\lib\plat-win')
sys.path.append(r'C:\Program Files (x86)\Autodesk\Maya2012\Python\lib\lib-tk')
sys.path.append(r'C:\Program Files (x86)\Autodesk\Maya2012\bin')
sys.path.append(r'C:\Program Files (x86)\Autodesk\Maya2012\Python')
sys.path.append(r'C:\Program Files (x86)\Autodesk\Maya2012\Python\lib\site-packages')


import maya.standalone
maya.standalone.initialize(name='python')
