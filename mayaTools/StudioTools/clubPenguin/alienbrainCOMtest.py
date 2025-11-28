import sys
new_path = "Z:/Art_Tools/python/Libs/2.6/pywin32x217_64bit"
new_path1 = new_path + "/win32"
new_path2 = new_path + "/win32/lib"

if not (new_path in sys.path):
    sys.path.append(new_path)
if not (new_path1 in sys.path):
    sys.path.append(new_path1)
if not (new_path2 in sys.path):
    sys.path.append(new_path2)      
try:
    import win32com
    import win32com.client
except:
    print(sys.exc_info())
    print("\n\nwin32com Library not loaded\n\n")
sys.path.remove(new_path)
sys.path.remove(new_path1)
sys.path.remove(new_path2)

#import win32com.client
'''
namespace = win32com.client.Dispatch("NxNNamespace.NxNNamespaceHelper")
op = win32com.client.Dispatch("NxNXMLHelper.NxNXMLParameter")


print op
print namespace
op.Reset()
op.Command = "ProjectLoadEx"
op.SetParamIn("Name", "pim")
op.SetParamIn("LogonType", "2")
op.SetParamIn("Hostname", "vidia")
op.SetParamIn("ShowDialog", "0")
namespace.RunCommand("/Workspace/", op.Command, op.XML)

if not op.WasSuccessful:
  print "Project load failed!"
'''
filePath= "Maya/jsonData/penguin_items_artists.json"
'''
op.Reset()
op.Command ="CheckOut"
#op.SetParamIn("CheckOutPath","Maya\\jsonData\\penguin_items_temp.json" )
#op.SetParamIn("NamespacePath","Maya/jsonData/penguin_items_temp.json" )
#op.SetParamIn("File","Maya/jsonData/penguin_items_temp.json" )

oFile = op.GetNamespaceObj("Maya/jsonData/penguin_items_artists.json")
op.SetParamIn("CheckOutPath",oFile )
namespace.RunCommand("/Workspace/" , op.Command, op.XML)
'''



namespace = win32com.client.Dispatch("NxNNamespace.NxNNamespaceHelper")
op = win32com.client.Dispatch("NxNXMLHelper.NxNXMLParameter")
op.Reset()
op.Command = "ProjectLoadEx"
op.SetParamIn("Name", "pim")
op.SetParamIn("LogonType", "2")
op.SetParamIn("Hostname", "vidia")
op.SetParamIn("ShowDialog", "0")
print namespace.RunCommand("/Workspace/", op.Command, op.XML)    
print op.WasSuccessful
            
color = namespace.GetProperty("\\pim\\maya\\jsonData\\penguin_items.txt" , "Color")
print namespace.SetProperty("maya\\jsonData\\penguin_items.txt","Color","darkBlue" )

print "Color : " + color

# Do actual stuff
'''
op.Reset()
op.Command = "ProjectUnloadEx"
op.SetParamIn("Name", "pim")
'''
namespace.RunCommand("/Workspace/", op.Command, op.XML)
if not op.WasSuccessful:
  print "Project unload failed!"


