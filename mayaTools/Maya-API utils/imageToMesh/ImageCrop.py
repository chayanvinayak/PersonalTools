def autocrop_image(imagePath, registrationPoint=(0,0)):
	
	im = Image.open(imagePath)
	r,g,b,a = im.split()
	left,upper,right,lower = a.getbbox()
	tempImage = im.crop((left,upper,right,lower))
	tempImage.show()
		
	newPath = imagePath.split(".")[0]+"_Cropped" + "." + imagePath.split(".")[1]
	tempImage.save(newPath)
	
	x = registrationPoint[0]
	y = registrationPoint[1]
	newRegistrationPoint = (x - left,y-upper)
	return newPath,newRegistrationPoint
	
	
def cropImage(imagePath, registrationPoint=(0,0)):	
	im = Image.open(imagePath)
	r,g,b,a = im.split()
	left,upper,right,lower = a.getbbox()
	tempImage = im.crop((left,upper,right,lower))
		
	newPath = imagePath.split(".")[0]+"_Cropped" + "." + imagePath.split(".")[1]
	tempImage.save(newPath)
	
	x = registrationPoint[0]
	y = registrationPoint[1]
	newRegistrationPoint = (x - left,y-upper)
	return newPath,newRegistrationPoint
	
	
def edgeDetectImage(imagePath):	
	im = Image.open(imagePath)
	r,g,b,a = im.split()
	left,upper,right,lower = a.getbbox()
	tempImage = im.crop((left,upper,right,lower))
	
	newImage = tempImage.filter(ImageFilter.FIND_EDGES)
	newPath = imagePath.split(".")[0]+"_edge" + "." + imagePath.split(".")[1]
	newImage.save(newPath)
	return newPath

	
def readEdge(imagePath):
	counter=0
	points ="["
	im = Image.open(imagePath)
	leftPoint = []
	rightPoint = []
	temp =0
	side = "left"
	tempNext = 0 
	r,g,b,a = im.split()
	width,height = a.size
	for y in xrange(height):
		firstHit=False
		for x in xrange(width):			
			pixel = a.getpixel((x,y))						
			if pixel>0:
				if firstHit==False:
					firstHit=y
					leftPoint.append((x,y,0))
					counter= counter +1		
				if firstHit==y:			
					rightPoint.append((x,y,0))
					counter= counter +1		
				#print(x,y)
				
	for i in xrange(len(leftPoint)):
		points = points + ("("+ str(leftPoint[i]) +"),")
	for i in xrange(len(rightPoint)):	
		points = points + ("("+str(rightPoint[i]) +"),")
	points = points.rstrip(",")+"]"
	cmds.curve(d=1,p=eval(points))
	return counter
	
				
vertices,numVertices = readEdge("D:/image/test_edge2.png")
	
	