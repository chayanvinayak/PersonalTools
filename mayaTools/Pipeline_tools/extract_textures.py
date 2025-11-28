#!/usr/bin/python

import os
import sys
import zipfile
import json
import shutil
import getopt
import os.path

def main():
    projFilePath = None
    outFolderPath = None
    repack = False
    installId = None
    try:
        opts, args = getopt.getopt(sys.argv[1:], 'p:f:i:r', ['project=', 'folder=', 'installId', 'repack'])
    except getopt.GetoptError:
        usage()

    for opt, arg in opts:
        if opt in ("-p", "--project"):
            projFilePath = arg
        elif opt in ("-f", "--folder"):
          outFolderPath = arg
        elif opt in ("-i", "--installId"):
          installId = arg
        elif opt in ("-r", "--repack"):
          repack = True

    if projFilePath is None or outFolderPath is None:
        usage()

    # paths
    tempFolderPath = outFolderPath + '/temp'
    mainJsonPath = tempFolderPath + '/main.json'

    if not repack:
        # make folders
        if not os.path.isdir(outFolderPath):
            os.mkdir(outFolderPath)
        if not os.path.isdir(tempFolderPath):
            os.mkdir(tempFolderPath)

        # unzip file
        zip_ref = zipfile.ZipFile(projFilePath, 'r')
        zip_ref.extractall(tempFolderPath)
        zip_ref.close()

    # parse main.json
    mainJsonFile = open(mainJsonPath, 'r')
    mainJson = None
    with mainJsonFile as jsonFile:
        mainJson = json.load(jsonFile)
    if mainJson is None:
        print("Can't find main.json!")
        return

    # rename files
    renameFiles(mainJson, tempFolderPath, outFolderPath, '', repack, installId)

    if repack:
        zf = zipfile.ZipFile(projFilePath, mode='w')
        try:
            for root, dirs, files in os.walk(tempFolderPath):
                for file in files:
                    print(os.path.join(root, file))
                    zf.write(os.path.join(root, file), arcname = file)
        finally:
            zf.close()
    else:
        mainJsonFile2 = open(mainJsonPath, 'w')
        json.dump(mainJson, mainJsonFile2)


def usage():
    print('Usage: ' + sys.argv[0] + ' -p <project> -f <folder> [-i <installID> --repack]')
    sys.exit(2)

def renameFiles(jsonObj, sourceDir, destDir, prefix, repack, installId):
    if type(jsonObj) is not dict:
        return

    if jsonObj.get('modelName') == 'textureGroup':
        # Recurse on sequence textures
        name = jsonObj['name']
        if 'children' in jsonObj:
            for val in jsonObj['children']:
                renameFiles(val, sourceDir, destDir, prefix + name + '/', repack, installId)
    elif 'fileName' in jsonObj and 'name' in jsonObj:
        # Texture
        fileName = jsonObj['fileName']
        name = jsonObj['name'] + '.' + fileName.split('.')[-1]
        sourcePath = sourceDir + "/" + fileName
        destPath = destDir + "/" + prefix + name
        copyResource(sourcePath, destPath, repack)
        if installId != None:
          jsonObj['installID'] = installId
        jsonObj['sourcePath'] = os.path.abspath(destPath)
    elif 'children' in jsonObj:
        # Recurse on other stuff
        for val in jsonObj['children']:
            renameFiles(val, sourceDir, destDir, prefix, repack, installId)

def copyResource(source, dest, repack):
    if not repack:
        if not os.path.exists(os.path.dirname(dest)):
            os.mkdir(os.path.dirname(dest))
        shutil.copy(source, dest)
    else:
        if not os.path.isfile(dest):
            print("File not found! " + dest)
        shutil.copy(dest, source)

if __name__ == "__main__":
    main()
