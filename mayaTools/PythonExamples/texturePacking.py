# This script is an example of
#  1. Calculating minimum Atlas size for textures
#  2. Binary Tree in Python
#  3. Texture Packing in Python


import math

## Sort Texture Sizes
def sortTexSize(textures):
    sorted = False

    while(not sorted):
        sorted = True
        for i in xrange(len(textures) - 1):
            area1 = textures[i][0] * textures[i][1]
            area2 = textures[i+1][0] * textures[i+1][1]
            if (area1 > area2):
                sorted = False
                textures[i], textures[i+1] = textures[i+1], textures[i]
    return textures

## For setting texture to the power of 2
def texToPower2(texture):
    texturePixels = 0
    atlasSize = 0
    atlasPow = 1
    texturePixels = texture[0] * texture[1]
    texturePixels = math.sqrt(texturePixels);
    while(pow(2,atlasPow) < texturePixels):
        atlasPow +=1
    size = pow(2,atlasPow)
    return [size, size]

## Calculate minimum atlas size for textures with power of 2
def calcAtlasSize(textures):
    area = 0
    atlasSize = 0
    atlasPow = 1
    for texSize in textures:
        area += texSize[0] * texSize[1]
    
    texturePixels = math.sqrt(area);
    while(pow(2,atlasPow) < texturePixels):
        atlasPow +=1
    return pow(2,atlasPow)


# BINARY TREE 

class Node(object):
    def __init__(self, val):
        self.value = val
        self.left = None
        self.right = None

class bTree(object):
    def __init__(self, node):
        self.root = node

    def insertNode(self, node):
        if self.root == None:
            self.root = node
        else:
            self._insertNode(node, self.root)

    def _insertNode(self, node, parent):
        if node.value < parent.value:
            if not parent.left == None:
                self._insertNode(node, parent.left)
            else:
                parent.left = node
        else:
            if not parent.right == None:
                self._insertNode(node, parent.right)
            else:
                parent.right = node

    def traverse(self):
        if not self.root == None:
            self._traverse(self.root)
        print "\n"

    def _traverse(self, node):
        if not node == None:
            self._traverse(node.left)
            print str(node.value) + ' -->' ,
            self._traverse(node.right)


# Texture Packing -------------------------------
class dimension(object):
    def __init__(self):
        self.w = 0
        self.h = 0

class rect(object):
    def __init__(self):
        self.topLeft = [0,0]
        self.bottomRight = [0,0]

class texture(object):
    def __init__(self, tex, width, height):
        self.texture = tex
        self.w = width
        self.h = height
        
class node(object):
    def __init__(self, size):
        self.texture = None
        self.w = size[0]
        self.h = size[1]
        self.left = None
        self.bottom = None
        self.leftSize = dimension()
        self.bottomSize = dimension()
        self.rect = rect()

class texBTree(object):
    def __init__(self, atlasSize):
        self.root = node(atlasSize)
        self.root.texture = "Atlas"
        self.root.leftSize.w = atlasSize[0]
        self.root.leftSize.h = atlasSize[1]
        # There is no bottom of root node as no texture
        # bigger than Atlas itself can fit in Atlas
        #self.root.bottomSize.w = atlasSize[0]
        #self.root.bottomSize.h = atlasSize[1]
        self.rect = rect()

    def insertTex(self, texture):
        self._insert(texture, self.root)

    def _insert(self, texture, parent):
        isFitInLeft = self.isTexFitInNode(parent.leftSize, texture)
        isFitInBottom = self.isTexFitInNode(parent.bottomSize, texture)
        if isFitInLeft > 0:
            if isFitInLeft == 2:
                #Rotate texture
                texture.w, texture.h = texture.h, texture.w
            if parent.left == None:
                parent.left = self._setTextureNode(texture, parent.leftSize, parent.rect, 'left')
            else:
                self._insert(texture, parent.left)

        elif isFitInBottom > 0:
            if isFitInBottom == 2:
                #Rotate texture
                texture.w, texture.h = texture.h, texture.w
            if parent.bottom == None:
                parent.bottom = self._setTextureNode(texture, parent.bottomSize, parent.rect, 'bottom')
            else:
                self._insert(texture, parent.bottom)
        else:
            print "Can not fit texture in atlas"

    def _setTextureNode(self, texture, containerSize, parentRect, place):
        textureNode = node([texture.w, texture.h])
        textureNode.texture = texture.texture
        textureNode.left = None
        textureNode.right = None

        areaOnLeft_w = containerSize.w - textureNode.w
        areaOnLeft_h = textureNode.h

        areaOnBottom_w = self.root.w
        areaOnBottom_h = containerSize.h - textureNode.h

        textureNode.leftSize.w = areaOnLeft_w
        textureNode.leftSize.h = areaOnLeft_h
        textureNode.bottomSize.w = areaOnBottom_w
        textureNode.bottomSize.h = areaOnBottom_h

        # For left
        if place == 'left':
            textureNode.rect.topLeft[0] = parentRect.bottomRight[0]
            textureNode.rect.topLeft[1] = parentRect.topLeft[1]

        elif place == 'bottom':
            textureNode.rect.topLeft[0] = 0
            textureNode.rect.topLeft[1] = parentRect.bottomRight[1]

        textureNode.rect.bottomRight[0] = textureNode.rect.topLeft[0] +  texture.w
        textureNode.rect.bottomRight[1] = textureNode.rect.topLeft[1] +  texture.h        

        return textureNode

    def isTexFitInNode(self, containerSize, texture):
        if containerSize.w >= texture.w and containerSize.h >= texture.h:
            return 1
        elif containerSize.h >= texture.w and containerSize.w >= texture.h:
            return 2
        return 0

    def traverse(self):
        if not self.root.texture == None:
            self._traverse(self.root)
        print "\n"

    def _traverse(self, node):
        if (not node == None) and (not node.texture == None):
            self._traverse(node.left)
            print node.texture + "[" + str(node.rect.topLeft) + "-" + str(node.rect.bottomRight) + "] -->",
            self._traverse(node.bottom)


def main():
    # Make every texture to the power of 2
    #for i in xrange(len(textures)):
    #    textures[i] = texToPower2(textures[i])
    #print textures

    # calculate minimum altas size needed to fit all textures
    textures = [[32, 64], [32, 64], [32, 64], [32, 64], [64, 64], [64, 64]]
    textures = sortTexSize(textures)
    print calcAtlasSize(textures)

    # Binary Tree
    bt = bTree(Node(5))
    bt.insertNode(Node(6))
    bt.insertNode(Node(4))
    bt.insertNode(Node(3))
    bt.insertNode(Node(13))
    bt.insertNode(Node(10))
    bt.insertNode(Node(9))
    bt.insertNode(Node(8))
    bt.traverse()

    atlas = texBTree([128, 128])

    texture1 = texture("64x64", 64, 64)
    atlas.insertTex(texture1)
    texture1 = texture("32x128", 32, 128)
    atlas.insertTex(texture1)
    texture1 = texture("32x32", 32, 32)
    atlas.insertTex(texture1)
    atlas.traverse()

main()
