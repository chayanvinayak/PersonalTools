import sys, os, subprocess
path = sys.path
''' ----- import win32 library ----------'''
new_path = "Z:/Art_Tools/python/Libs/2.6/pywin32x217_64bit"
new_path1 = new_path + "/win32"
new_path2 = new_path + "/win32/lib"

if not (new_path in path):
    sys.path.append(new_path)
if not (new_path1 in path):
    sys.path.append(new_path1)
if not (new_path2 in path):
    sys.path.append(new_path2)      
try:
    import win32pdh
    import win32api
    import win32com
    import win32com.client
except:
    print(sys.exc_info())
    print("\n\nwin32com Library not loaded\n\n")
 

winManagementObjects = win32com.client.GetObject('winmgmts:')
mayaFlag = False
for p in winManagementObjects.InstancesOf('win32_process'):
    if "maya.exe" in p:
        mayaFlag = True

if mayaFlag == False:
    try:
        summary = subprocess.Popen("maya", shell=True, stdout=subprocess.PIPE)
        out, err = summary.communicate()
    except:
        reportError.reportError("could not delete : " + objectFile + "while Rendering Object" , inspect.stack())
        

    
    
''' 
Examples -------------------------------------------------


def procids():
    #each instance is a process, you can have multiple processes w/same name
    junk, instances = win32pdh.EnumObjectItems(None,None,'process', win32pdh.PERF_DETAIL_WIZARD)
    proc_ids=[]
    proc_dict={}
    for instance in instances:
        if instance in proc_dict:
            proc_dict[instance] = proc_dict[instance] + 1
        else:
            proc_dict[instance]=0
    for instance, max_instances in proc_dict.items():
        for inum in xrange(max_instances+1):
            hq = win32pdh.OpenQuery() # initializes the query handle 
            path = win32pdh.MakeCounterPath( (None,'process',instance, None, inum,'ID Process') )
            counter_handle=win32pdh.AddCounter(hq, path) 
            win32pdh.CollectQueryData(hq) #collects data for the counter 
            type, val = win32pdh.GetFormattedCounterValue(counter_handle, win32pdh.PDH_FMT_LONG)
            proc_ids.append((instance,str(val)))
            win32pdh.CloseQuery(hq) 
 
    proc_ids.sort()
    return proc_ids
 
print procids()




import win32com.client
wmi=win32com.client.GetObject('winmgmts:')
for p in wmi.InstancesOf('win32_process'):
    print p.Name, p.Properties_('ProcessId'), \
        int(p.Properties_('UserModeTime').Value)+int(p.Properties_('KernelModeTime').Value)
    children=wmi.ExecQuery('Select * from win32_process where ParentProcessId=%s' %p.Properties_('ProcessId'))
    for child in children:
        print '\t',child.Name,child.Properties_('ProcessId'), \
            int(child.Properties_('UserModeTime').Value)+int(child.Properties_('KernelModeTime').Value)
            
'''
