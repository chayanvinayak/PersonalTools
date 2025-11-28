
# Nested search of filename that supports wild card

searchFileName = "factory*.anim"
dirPath = '/Users/goswc001/src/starts-asset-pipeline/commander_asset_library/Assets'
searchFilesInDir(dirPath, searchFileName)

def searchFilesInDir(dirPath, searchFileName, nestedSearch = True):	
	contentList = os.listdir(dirPath)
	fileList = []
	dir = []
	# search inside nested folders of given directory path
	for i in contentList:
		if os.path.isdir(os.path.join(dirPath,i)):
			if nestedSearch:
				nestedDirPath = os.path.join(dirPath,i)
				for files in searchFilesInDir(nestedDirPath, searchFileName):
					print files
					fileList.append(files)
			
			for files in glob.glob(os.path.join(dirPath,i, searchFileName)):
				print files
				fileList.append(files)
    
    # search directly under given directory path
    for files in glob.glob(os.path.join(dirPath, searchFileName)):
	    fileList.append(files)
	return fileList		

def copyDirectory(source, dest, nestedCopy = True):
    sourceContentList = os.listdir(source)
    # search inside nested folders of given directory path
    for sourceItem in sourceContentList:
        sourceItemPath = os.path.join(source, sourceItem)
        if os.path.isfile(sourceItemPath):
            # if file
            shutil.copy(sourceItemPath, dest)
        else:
            # if directory
            destDir = os.path.join(dest, sourceItem)
            if not os.path.exists(destDir):
                os.mkdir(destDir)
            copyDirectory(sourceItemPath, destDir, nestedCopy)
