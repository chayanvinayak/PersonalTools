#####################################################
# class to get a avatar character (penguin or puffle)
# matt.antoski@disney.com 
#####################################################

import maya.cmds as cmds
import AlienbrainMaya

penguinCONST = 'Z:/pim/Maya/rig/penguin/Penguin_Rig_a.ma'
puffleCONST = 'Z:/pim/Maya/rig/puffle/Puffle_Rig_a.ma'

class cpGetCharacter():
    "imports or references character into scene"
    
    def _charImport(self,char):
        AlienbrainMaya.getLatest(char, showDialog=1)
        cmds.file(char, i=True, namespace='anim')
        
    def _charReference(self,char):
        AlienbrainMaya.getLatest(char, showDialog=1)
        cmds.file(char, r=True, namespace='anim')
        
def importChar(penguin=False, puffle=False):
    "Call to import the character"
    f = cpGetCharacter()
    if penguin:
        f._charImport(penguinCONST)
        return True
    if puffle:
        f._charImport(puffleCONST)
        return True
    return False    
    
def refChar(penguin=False, puffle=False):
    "Call to reference the character"
    f = cpGetCharacter()
    if penguin:
        f._charReference(penguinCONST)
        return True
    if puffle:
        f._charReference(puffleCONST)
        return True
    return False   