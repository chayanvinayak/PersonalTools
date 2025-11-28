#,ImageChops,ImageFilter
import sys,os
path = "Z:/Art_Tools/python/Libs/2.6"
if path not in sys.path:
	sys.path.append(path)
from PIL import Image

script,imageFile,xmlFile =  sys.argv
print "Image File : " + imageFile
print "Xml File : " + xmlFile

def cropImage(imagePath,xml=""):	
	fileName = imagePath.split("/")[-1]
	im = Image.open(imagePath)	
	r,g,b,a = im.split()
	left,upper,right,lower = a.getbbox()
	tempImage = im.crop((left,upper,right,lower))		
	newPath = imagePath.split(".")[0]+"_Cropped" + "." + imagePath.split(".")[1]
	tempImage.save(newPath)	
	#x = registrationPoint[0]
	#y = registrationPoint[1]
	#newRegistrationPoint = (x - left,y-upper)
	newRegistrationPoint = [0,0]	
	if xml!="":
		if os.path.exists(xml):
			found=False
			fileHandle = open(xml,"r")			
			fileContent = fileHandle.read()
			content = fileContent.split("\r\n")
			if len(content)==1:
				content = fileContent.split("\n")
			newContent = ""
			found=False
			for i in xrange(len(content)):
				#print i
				#print content[i]
				#print "--------------"
				if fileName in content[i]:
					found=True
				if found:
					if "<tX>" in content[i]:
						#print "\\n"
						print content[i]						
						registrationPointX = float(content[i].replace("<tX>","").replace("</tX>","").replace(" ",""))
						content[i] = "  <tX>"+str(registrationPointX - int(left)) +"</tX>"
						newRegistrationPoint[0] = registrationPointX - left
					if "<tY>" in content[i]:
						print content[i]	
						registrationPointY = float(content[i].replace("<tY>","").replace("</tY>","").replace(" ",""))
						content[i] = "  <tY>"+ str(registrationPointY-int(upper)) + "</tY>"
						newRegistrationPoint[1] = registrationPointY-upper
						found=False
				#print content[i]
				newContent = newContent + content[i] + "\n"			
			#print newContent
			fileHandle.close()
	#print newRegistrationPoint						
	return newPath,newRegistrationPoint,newContent

croppedImage,newRegistrationPoint,newXmlContent = cropImage(imageFile,xmlFile)

#croppedImage,newRegistrationPoint,newXmlContent = cropImage("D:/image/progressbar_mask.png",(0,250),"D:/image/test.xml")
#fileHandle = open(xmlFile,"w")
fileHandle = open("D:/testNew.xml","w")
fileHandle.write(newXmlContent)
fileHandle.close()




