import os, sys, re

FRAMETIME = 'frametime'
SCRIPTS = 'scripting-scripts>'
PLAYERDETAIL = 'player-detail>'
DRAWCALLS = 'draw calls>'#'draw-call #>'
DYNBATCHING = 'dynamic batching>'#'draw-call #>'
STCBATCHING = 'static batching>'#'draw-call #>'
CPUPLAYER = "cpu-player>"


frametime = []
physx = []
animation = []
culling = []
skinning = []
batching = []
render = []
cpuPlayer = []
cpuPlayerMax = []
update = []
fixedUpdate = []
coroutine = []
drawCalls = []
maxDrawCalls = []
batchedCalls = []
tris = []

def cleanVar():
    del frametime[:]
    del physx[:]
    del animation[:]
    del culling[:]
    del skinning[:]
    del batching[:]
    del render[:]
    del cpuPlayer[:]
    del cpuPlayerMax[:]
    del update[:]
    del fixedUpdate[:]
    del coroutine[:]
    del drawCalls[:]
    del maxDrawCalls[:]
    del batchedCalls[:]
    tris = []

def playerDetailInfo(lineContent):
    physx.append(search('physx:',lineContent))
    animation.append(search('animation:',lineContent))        
    culling.append(search('culling',lineContent))
    skinning.append(search('skinning:',lineContent))       
    batching.append(search('batching:',lineContent))
    render.append(search('render:',lineContent))  

def search(keyword, content):
    match =  re.search(r'('+keyword+')+(\s)+[0-9(.)*]+(\s)*',content)
    if(match):
        return match.group(0).replace(keyword,"").strip()
    else:
        return None

def scriptsInfo(lineContent):
    update.append(search('update:',lineContent))
    fixedUpdate.append(search('fixedUpdate:',lineContent))
    coroutine.append(search('coroutines:',lineContent))
  

def drawCallInfo(lineContent):
    drawCalls.append(search('avg:',lineContent))
    maxDrawCalls.append(search('max:',lineContent))
    # for unity 4
    #batchedCalls.append(search('batched:',lineContent))

def batchedDrawCallInfo(lineContent):
    # for unity 5
    batchedCalls.append(search('batched draw calls:',lineContent))

  
def cpuPlayerInfo(lineContent):
    cpuPlayer.append(search('avg:',lineContent))
    cpuPlayerMax.append(search('max:',lineContent))

  
                       
def frametimeInfo(lineContent):
    lineContent = lineContent.split('avg: ')
    frametime.append(float(lineContent[1]))
                      
def GenerateResult():
    print "---------------------------"
    print "FrameTime : " , frametime , " Average : " , str(Average(frametime))        
    print "DrawCalls : ", drawCalls
    #print "MaxDCalls : ", maxDrawCalls
    print "Batched   : ", batchedCalls
    
    temp =  Average(physx)
    total = temp
    print "Avg Physx     = " + str(temp)
    
    temp =  Average(animation)
    total +=temp
    print "Avg Animation = " + str(temp)

    temp =  Average(culling)
    total +=temp
    print "Avg Culling   = " + str(temp)
    
    temp =  Average(skinning)
    total +=temp
    print "Avg Skinning  = " + str(temp)
    
    temp =  Average(batching)
    total +=temp
    print "Avg Batching  = " + str(temp)
    
    temp =  Average(render)
    total +=temp
    print "Avg Render    = " + str(temp)

    temp =  Average(update)
    total +=temp
    print "Avg Update    = " + str(temp)
    
    temp =  Average(fixedUpdate)
    total +=temp
    print "Avg FixdUpdt  = " + str(temp)
    
    temp =  Average(coroutine)
    total +=temp
    print "Avg Coroutine = " + str(temp)
    print "---------------------------"
    print "Total         = " + str(total)
    print "\n"

    temp =  Average(cpuPlayer)
    print "Avg CPU P     = " + str(temp)
    
    temp =  Average(cpuPlayerMax)
    print "Avg CPU P Max  = " + str(temp)
    print "\n"   
  
    
def Average(listContent):        
    avg = 0
    for i in xrange(len(listContent)):
        avg += float(listContent[i])
    avg = avg / float(len(listContent))
    return round(avg,2)
        

def ReadAndGenReport(filePath):
    cleanVar()
    fileHandle = open(filePath,'r')
    content = fileHandle.read()
    fileHandle.close()
    content = content.split("\n")
  
    for i in xrange(len(content)):
        if (FRAMETIME in content[i]):
            frametimeInfo(content[i])
        elif (PLAYERDETAIL in content[i]):
            playerDetailInfo(content[i])
        elif (SCRIPTS in content[i]):
            scriptsInfo(content[i])        
        elif (DRAWCALLS in content[i]):
            drawCallInfo(content[i]) 
        elif (DYNBATCHING in content[i]):
            batchedDrawCallInfo(content[i])             
        elif (CPUPLAYER in content[i]):
            cpuPlayerInfo(content[i])           
    
    GenerateResult()
    
   
print "Hoth"
ReadAndGenReport("/Users/goswc001/Desktop/Profiling/Rathtar/it3/hoth01.txt")    
print "Hoth"
ReadAndGenReport("/Users/goswc001/Desktop/Profiling/Rathtar/it3/hoth02.txt") 
print "Hoth"
ReadAndGenReport("/Users/goswc001/Desktop/Profiling/Rathtar/it3/hoth03.txt") 

print "Hoth + Rathtar"
ReadAndGenReport("/Users/goswc001/Desktop/Profiling/Rathtar/it3/rathtar01.txt")    
print "Hoth + Rathtar"
ReadAndGenReport("/Users/goswc001/Desktop/Profiling/Rathtar/it3/rathtar02.txt")    
print "Hoth + Rathtar"
ReadAndGenReport("/Users/goswc001/Desktop/Profiling/Rathtar/it3/rathtar03.txt")    



#print "With Venom"
#ReadAndGenReport("/Users/goswc001/Desktop/Profiling/Venom/withVenom3.txt")

#print "Grunt Hydra 02"
#ReadAndGenReport("/Users/goswc001/Desktop/Profiling/herogruntHydra02.txt")  

#print "Grunt Hydra 03"
#ReadAndGenReport("/Users/goswc001/Desktop/Profiling/herogruntHydra03.txt")  
  

#print "SpiderMan Ascii"
#ReadAndGenReport("/Users/goswc001/Desktop/Profiling/heroSpiderMan.txt")    

#print "SpiderMan HP"
#ReadAndGenReport("/Users/goswc001/Desktop/Profiling/heroSpiderMan_hp.txt")    



#print "Hoth Heavy"
#ReadAndGenReport("/Users/goswc001/Desktop/AssetBundle/Profiling/2015_07_14/hoth_heavy.txt")




