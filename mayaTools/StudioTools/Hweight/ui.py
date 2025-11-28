import os.path
import time
import re

try:
    import maya.cmds as cmds
except ImportError:
    print 'WARNING: maya.cmds module not found - some functionality may be broken.'

try:
    import maya.mel as mel
except ImportError:
    print 'WARNING: maya.mel module not found - some functionality may be broken.'


def getCurrentShelf ():
    topShelf = mel.eval("string $topShelf = $gShelfTopLevel;")
    for shelf in cmds.tabLayout(topShelf, query=True, childArray=True):
        if not cmds.shelfLayout(shelf, query=True, isObscured=True):
            return shelf

def firstSelected ():
    sel = cmds.ls(selection=True)
    if sel:
        return sel[0]
    else:
        return '' # necessary as asking for the zeroth element of a non-selection is an error

def simpleColumnLayout (parent=None):
    if parent:
        return cmds.columnLayout(parent=parent, adjustableColumn=True, columnAttach=('both', 0))
    else:
        return cmds.columnLayout(adjustableColumn=True, columnAttach=('both', 0))

def simpleFrameLayout (parent=None, border=False):
    if parent:
        return cmds.frameLayout(parent=parent, borderVisible=border, collapse=False, collapsable=False, labelVisible=False)
    else:
        return cmds.frameLayout(borderVisible=border, collapse=False, collapsable=False, labelVisible=False)

def noUI ():
    cmds.text('')

class Maya_tfbg (object):

    # sensible class-level defaults
    defaultLabelWidths = 80
    defaultButtonWidths = 30
    defaultBtnLabels = 'grab'

    def __init__ (self, label, btnLabel=None, labelWidth=None, buttonWidth=None, command=None, parent=None, defaultBtnLabel=None, defaultLabelWidth=None, defaultButtonWidth=None):

        # handle user-specified overrides
        if defaultBtnLabel is not None:
            Maya_tfbg.defaultBtnLabels = defaultBtnLabel
        if defaultLabelWidth is not None:
            Maya_tfbg.defaultLabelWidths = defaultLabelWidth
        if defaultButtonWidth is not None:
            Maya_tfbg.defaultButtonWidths = defaultButtonWidth

        if btnLabel is None:
            btnLabel = Maya_tfbg.defaultBtnLabels
        if labelWidth is None:
            labelWidth = Maya_tfbg.defaultLabelWidths
        if buttonWidth is None:
            buttonWidth = Maya_tfbg.defaultButtonWidths

        if parent is not None:
            self.tfbg = cmds.textFieldButtonGrp(parent=parent, label=label, buttonLabel=btnLabel, columnWidth3=(labelWidth, 10, buttonWidth), adjustableColumn=2)
        else:
            self.tfbg = cmds.textFieldButtonGrp(label=label, buttonLabel=btnLabel, columnWidth3=(labelWidth, 10, buttonWidth), adjustableColumn=2)
        if command is not None:
            self.setCommand(command)

    def getText (self):
        return cmds.textFieldButtonGrp(self.tfbg, query=True, text=True)

    def setText (self, text):
        cmds.textFieldButtonGrp(self.tfbg, edit=True, text=text)

    def setLabel (self, label):
        cmds.textFieldButtonGrp(self.tfbg, edit=True, label=label)

    def setCommand (self, command):
        cmds.textFieldButtonGrp(self.tfbg, edit=True, buttonCommand=command)

    def setChangeCommand (self, command):
        cmds.textFieldButtonGrp(self.tfbg, edit=True, changeCommand=command)

    def enable (self, state=True):
        cmds.textFieldButtonGrp(self.tfbg, edit=True, enable=False)


class Maya_tfbg_selGrab (Maya_tfbg):
    def __init__ (self, label, labelWidth=None, btnLabel='grab', buttonWidth=30, parent=None, defaultBtnLabel=None, defaultLabelWidth=None, defaultButtonWidth=None):
        super(Maya_tfbg_selGrab, self).__init__(label, btnLabel, labelWidth, buttonWidth, lambda: self.setText(firstSelected()), parent, defaultBtnLabel, defaultLabelWidth, defaultButtonWidth)



# the following tfbg stuff is deprecated and should be replaced with the Maya_tfbg and Maya_tfbg_selGrab classes
def tfbg (label, btnLabel, labelWidth=90, buttonWidth=40, cmd=None, parent=None):
    if parent is not None:
        ctrl = cmds.textFieldButtonGrp(parent=parent, label=label, buttonLabel=btnLabel, cw3=(labelWidth, 10, buttonWidth), adj=2)
    else:
        ctrl = cmds.textFieldButtonGrp(label=label, buttonLabel=btnLabel, cw3=(labelWidth, 10, buttonWidth), adj=2)
    if cmd is not None:
        self.tfbg_setCommand(ctrl, cmd)
    return ctrl

def tfbg_getText (ctrl):
    return cmds.textFieldButtonGrp(ctrl, query=True, text=True)

def tfbg_setText (ctrl, tx):
    cmds.textFieldButtonGrp(ctrl, edit=True, text=tx)

def tfbg_setLabel (ctrl, label):
    cmds.textFieldButtonGrp(ctrl, edit=True, label=label)

def tfbg_setCommand (ctrl, cmd):
    cmds.textFieldButtonGrp(ctrl, edit=True, buttonCommand=cmd)

def tfbg_setChangeCommand (ctrl, cmd):
    cmds.textFieldButtonGrp(ctrl, edit=True, changeCommand=cmd)

def tfbg_selGrab (label, labelWidth=90, btnLabel='grab', buttonWidth=32):
    ctrl = tfbg(label, btnLabel, labelWidth, buttonWidth)
    tfbg_setCommand(ctrl, lambda: tfbg_setText(ctrl, firstSelected()))
    return ctrl



class Window (object):
    """Simplifies creating a unique window with a given name and title

    Typical usage:

        class SomeUIClassWithTopLevelLayout:

            def __init__ (self, parent=None, window=True):
                if window:
                    self.window = ui.Window('My Window Title')
                    self.createUI(self.window.window)
                    self.window.show()
                else:
                    self.createUI(parent)

            def createUI (self, parent=None):
                if parent is None:
                    self.scroll = cmds.scrollLayout(childResizable=True) # your top-level layout here
                else:
                    self.parent = parent
                    self.scroll = cmds.scrollLayout(parent=parent, childResizable=True) # your top-level layout here
                self.form = cmds.formLayout()

    """

    def __init__ (self, title, winname=None, widthHeight=None, show=True, unique=False):

        # must pass in winname at every instance creation if unique is set, or results will be unpredictable
        winname = winname if winname else title
        if unique:
            if cmds.window(winname, query=True, exists=True):
                # note that unique=True will delete the old window with the proposed winname without asking!
                cmds.deleteUI(winname)
        self.title = title

        # the following bit finds a unique window name for this UI instance to avoid clashes when unique is left unset
        self.name = winname
        suffix = 0
        while cmds.window(self.name, query=True, exists=True):
            suffix += 1
            self.name = '%s%d' % (winname, suffix)

        self.widthHeight=widthHeight
        self.window = cmds.window(self.name, title=title)
        if show:
            self.show()

    def show (self):
        if self.widthHeight is not None:
            cmds.window(self.window, edit=True, widthHeight=self.widthHeight)
        cmds.showWindow(self.window)

    def redraw (self):
        """hack to slightly toggle window width to force refresh - Maya sometimes doesn't redraw windows well on its own"""
        width = cmds.window(self.window, query=True, width=True)
        cmds.window(self.window, edit=True, width=width+1)
        cmds.window(self.window, edit=True, width=width)


class AttributeDebugger:
    def __init__ (self, parent=None, window=True, winWidthHeight=None):
        self.parent = parent
        self.attrs = {}
        if window:
            if winWidthHeight is not None:
                self.createWin(winWidthHeight)
            else:
                self.createWin()
        else:
            self.createUI()

    def delAttr (self, field):
        # TODO - this isn't deleting the self.attrs data properly yet - claims that deleted things already exist when trying to re-add
        cmds.deleteUI(field)
        obattr = re.split('\.', cmds.textFieldButtonGrp(field, query=True, label=True))
        self.attrs[ob][attr]

    def addAttr (self, ob, attr):
        obattr = '%s.%s' % (ob, attr)
        if not mel.eval('attributeExists %s %s' % (attr, ob)): # no Python version for some reason
            print '"%s.%s" does not exist, skipping.' % (ob, attr)
            return # return if ob.attr doesn't exist in the current scene
        if self.attrs.has_key(ob):
            if self.attrs[ob].has_key(attr):
                print '%s already added, skipping.' % obattr
                return # return if ob.attr has already been added to the debugger
            else:
                self.attrs[ob][attr] = True
        else:
            self.attrs[ob] = {attr:True}
        field = tfbg(obattr, 'delete', 200, 40, parent=self.col)
        fieldcmd = 'textFieldButtonGrp -e -tx `getAttr %s` %s;' % (obattr, field)
        sj = mel.eval('scriptJob -ac %s "%s" -p %s' % (obattr, fieldcmd, field))
        tfbg_setText(field, cmds.getAttr(obattr))
        tfbg_setCommand(field, lambda: self.delAttr(field))

    def addAttr_ui (self, *args):
        ob = tfbg_getText(self.tfbg)
        attr = cmds.textFieldGrp(self.tfg, query=True, text=True)
        if attr == '':
            print 'no attribute(s) specified, exiting' # re.split will error (perhaps confusingly) if given nothing at all
            return
        attrs = re.split('[^\w]*', attr) # regex split around (thus removing) any groupings of non-word chars (underscores count as word chars)
        for attr in attrs:
            self.addAttr(ob, attr)

    def addAttr_ui_fromChanBox (self, *args):
        obs = []
        obs.extend(cmds.ls(selection=True))
        attrs = cmds.channelBox('mainChannelBox', query=True, selectedMainAttributes=True)
        for ob in obs:
            for attr in attrs:
                self.addAttr(ob, attr)

    def createUI (self):
        if self.parent is None:
            form = cmds.formLayout()
        else:
            form = cmds.formLayout(parent=self.parent)
        cmds.setParent('..')
        scroll = cmds.scrollLayout(childResizable=True)
        self.col = cmds.columnLayout(adjustableColumn=True, columnAttach=('both', 0))
        cmds.setParent('..')
        cmds.setParent('..')
        cbBtn = cmds.button(label='add from Channel Box selection(s)', command=self.addAttr_ui_fromChanBox)
        self.tfbg = tfbg_selGrab('object', 50)
        self.tfg = cmds.textFieldGrp(label='attribute', columnWidth=(1, 60))
        addBtn = cmds.button(label='add', command=self.addAttr_ui)
        cmds.setParent('..')
        cmds.formLayout(form, edit=True,
                attachForm = [
                    (scroll, 'top', 0),
                    (scroll, 'left', 0),
                    (scroll, 'right', 0),
                    (self.tfbg, 'left', 0),
                    (self.tfbg, 'bottom', 0),
                    (self.tfg, 'bottom', 0),
                    (addBtn, 'right', 0),
                    (addBtn, 'bottom', 0),
                    (cbBtn, 'left', 0),
                    (cbBtn, 'right', 0)],
                attachPosition = [
                    (self.tfbg, 'right', 0, 50)],
                attachControl = [
                    (cbBtn, 'bottom', 0, self.tfg),
                    (scroll, 'bottom', 0, cbBtn),
                    (self.tfg, 'right', 0, addBtn),
                    (self.tfg, 'left', 0, self.tfbg)])

    def createWin (self, widthHeight=(500, 400)):
        self.win = cmds.window(title='AttrDebug', widthHeight=widthHeight)
        self.createUI()
        cmds.showWindow(self.win)



class HighlightButton (object):
    '''Connects to a button in Maya and allows toggling it (highlighting by changing the background color) and querying its state'''
    def __init__ (self, button, offCol=None, onCol=None, initialState=False, callback=None):
        # set the on/off colors
        self.col_off = offCol if offCol else (236.0 / 255.0, 233.0 / 255.0, 216.0 / 255.0) # default XP button background color
        self.col_on = onCol if onCol else (0.0, 1.0, 0.0)

        self.button = button if cmds.button(button, query=True, exists=True) else None
        self.state = initialState
        self.callback = callback
        if self.callback:
            self.setCallback()

    def buttonCommandHack(self, command):
        '''don't even get me started...'''
        exec command

    def setCallback (self):
        '''add callback if there is one to the command - handy for alerting HighlightButtons collections to button presses'''
        command = cmds.button(self.button, query=True, command=True)
        def oldCommand():
            pass
        if command:
            oldCommand = lambda: self.buttonCommandHack(command) # good grief does Python ever require some nimble hacks
        def newCommand (crap):
            oldCommand()
            if self.callback:
                # callback always passes this HighlightButton instance back as its only argument
                self.callback(self)
        cmds.button(self.button, edit=True, command=newCommand)

    def wiggle (self):
        '''highlighting by changing background color doesn't update the buttons with some jostling, provided here'''
        cmds.button(self.button, edit=True, manage=False)
        cmds.button(self.button, edit=True, manage=True)

    def highlight (self):
        '''changes the background color of the button to the "on" color'''
        cmds.button(self.button, edit=True, backgroundColor=self.col_on)
        self.wiggle()
        self.state = True

    def unhighlight (self):
        '''changes the background color of the button to the "off" color'''
        cmds.button(self.button, edit=True, backgroundColor=self.col_off)
        self.wiggle()
        self.state = False

    def toggleHighlight (self):
        '''change button state without knowing which state it's in'''
        if self.state:
            self.unhighlight()
        else:
            self.highlight()

    def getState (self):
        return self.state

    def setState (self, state):
        if state:
            self.highlight()
        else:
            self.unhighlight()


class HighlightButtons (object):
    '''Allows adding of buttons to a collection, toggling highlighting them, and checking of highlight status'''
    def __init__ (self, offCol=None, onCol=None, exclusive=True, exclusiveToggle=True):
        # set the on/off colors
        self.offCol = offCol if offCol else (236.0 / 255.0, 233.0 / 255.0, 216.0 / 255.0) # default XP button background color
        self.onCol = onCol if onCol else (0.0, 1.0, 0.0)

        self.buttons = {} # buttons (of type HighlightButton) with highlight capability
        self.exclusive = exclusive # does highlighting one button turn off the rest
        self.exclusiveToggle = exclusiveToggle # when exclusive, can you toggle off the active one?

    def addButton (self, button):
        if button not in self.buttons:
            self.buttons[button] = HighlightButton(button, offCol=self.offCol, onCol=self.onCol, callback=lambda btn: self.toggleButton(btn))

    def unhighlight (self, button):
        if button in self.buttons:
            self.buttons[button].unhighlight()

    def unhighlightAll (self):
        for button in self.buttons:
            self.buttons[button].unhighlight()

    def highlight (self, button):
        if button in self.buttons:
            if self.exclusive:
                self.unhighlightAll()
            self.buttons[button].highlight()

    def toggleButton(self, button):
        '''Internal use only'''
        if self.exclusive:
            self.unhighlightAll()
        if button.button in self.buttons:
            button.toggleHighlight()



class FileDisplay (object):
    """simply creates a window with a scrollField for viewing the contents of a text file"""
    def __init__ (self, filepath=None, widthHeight=(800, 600)):
        self.win = cmds.window(title='file view')
        self.widthHeight = widthHeight
        cmds.paneLayout()
        self.scroll = cmds.scrollField()
        cmds.setParent('..')
        if filepath is not None:
            if os.path.isfile(filepath):
                self.loadFile(filepath)
        cmds.window(self.win, edit=True, widthHeight=self.widthHeight)
        cmds.showWindow(self.win)

    def loadFile (self, filepath):
        f = open(filepath)
        cmds.scrollField(self.scroll, edit=True, text=''.join(f.readlines()))
        f.close()
        cmds.window(self.win, edit=True, title=filepath)


class FloatFieldGrp (object):
    """Maya's floatFieldGrp doesn't scale nicely with UIs, nor allow handy, non-UI calls for its info. This class does."""

    # sensible defaults
    defaultLabelWidth = 50

    def __init__ (self, name=None, labelWidth=None, parent=None, window=False, defaultLabelWidth=None):
        self.x = 0
        self.y = 0
        self.z = 0
        self.name = name
        if defaultLabelWidth is not None:
            FloatFieldGrp.defaultLabelWidth = defaultLabelWidth

        if labelWidth is None:
            labelWidth = FloatFieldGrp.defaultLabelWidth

        if window:
            self.window = ui.Window('FloatFieldGrp')
            self.createUI(self.window.window)
            self.window.show()
        else:
            self.createUI(labelWidth, parent)

    def createUI (self, labelWidth=50, parent=None):
        if parent is None:
            self.form = cmds.formLayout()
        else:
            self.parent = parent
            self.form = cmds.formLayout(parent=self.parent)
        text = cmds.text(label=self.name, align='right', width=labelWidth)
        self.floatForm = cmds.formLayout()
        self.ffx = cmds.floatField(changeCommand=lambda x: self.setX(x))
        self.ffy = cmds.floatField(changeCommand=lambda y: self.setY(y))
        self.ffz = cmds.floatField(changeCommand=lambda z: self.setZ(z))
        cmds.setParent('..')
        cmds.formLayout(self.floatForm, edit=True,
                attachForm = [
                    (self.ffx, 'left', 0),
                    (self.ffz, 'right', 0)],
                attachPosition = [
                    (self.ffx, 'right', 0, 33),
                    (self.ffy, 'left', 0, 33),
                    (self.ffy, 'right', 0, 66),
                    (self.ffz, 'left', 0, 66)])
        cmds.setParent('..')
        cmds.formLayout(self.form, edit=True,
                attachForm = [
                    (text, 'left', 0),
                    (self.floatForm, 'right', 0)],
                attachControl = [
                    (self.floatForm, 'left', 2, text)])

    def layout (self):
        return self.form

    def setX (self, x):
        if not x:
            x = 0
        self.x = float(x)
        self.updateUI()

    def setY (self, y):
        if not y:
            y = 0
        self.y = float(y)
        self.updateUI()

    def setZ (self, z):
        if not z:
            z = 0
        self.z = float(z)
        self.updateUI()

    def setXYZ (self, x, y, z):
        self.setX(x)
        self.setY(y)
        self.setZ(z)

    def getXYZ (self):
        return self.x, self.y, self.z

    def updateUI (self):
        cmds.floatField(self.ffx, edit=True, value=self.x)
        cmds.floatField(self.ffy, edit=True, value=self.y)
        cmds.floatField(self.ffz, edit=True, value=self.z)

    def getXYZFromUI (self):
        x = cmds.floatField(self.ffx, query=True)
        y = cmds.floatField(self.ffy, query=True)
        z = cmds.floatField(self.ffz, query=True)
        return x, y, z

    def setXYZFromUI (self):
        self.x, self.y, self.z = self.getXYZFromUI()


class FloatFieldButtonGrp (FloatFieldGrp):

    def __init__ (self, name=None, labelWidth=50, parent=None, window=False, defaultLabelWidth=None):
        super(FloatFieldButtonGrp, self).__init__(name, labelWidth, parent, window, defaultLabelWidth)

    def createUI (self, labelWidth=50, parent=None):
        super(FloatFieldButtonGrp, self).createUI(labelWidth, parent)
        self.button = cmds.button(parent=self.form, label='grab')
        cmds.formLayout(self.form, edit=True,
                attachForm = [
                    (self.button, 'right', 0)],
                attachControl = [
                    (self.floatForm, 'right', 0, self.button)])

    def setButtonCommand (self, command):
        cmds.button(self.button, edit=True, command=command)


class TransformGrabber (FloatFieldButtonGrp):

    def __init__ (self, parentUI=None, channel='translate', name=None, labelWidth=50, btnLabel='grab', ui=True):
        super(TransformGrabber, self).__init__(parentUI, name, btnLabel, labelWidth, ui=False)
        self.allowedChannels = ['translate', 'rotate', 'scale']
        self.channel = channel if channel in self.allowedChannels else 'translate'
        self.name = self.channel if name is None else name
        self.xyz = [0, 0, 0]
        if ui:
            self.createUI(labelWidth, btnLabel)

    def grab (self, *args):
        sel = cmds.ls(selection=True)[0]
        if len(sel):
            x, y, z = cmds.getAttr('%s.%s' % (sel, self.channel))[0]
            self.setXYZ(x, y, z)

    def createUI (self, labelWidth=50, btnLabel='grab'):
        super(TransformGrabber, self).createUI(labelWidth, btnLabel)
        self.setButtonCommand(self.grab)



class TextFieldGrp (object):
    """Maya's textFieldGrp doesn't allow for enabling and disabling just the textField, without disabling the label. This class does."""

    # sensible defaults
    defaultLabelWidth = 50

    def __init__ (self, name=None, labelWidth=None, editable=True, parent=None, window=False, defaultLabelWidth=None):
        self.name = name
        if defaultLabelWidth is not None:
            TextFieldGrp.defaultLabelWidth = defaultLabelWidth

        if labelWidth is None:
            labelWidth = FloatFieldGrp.defaultLabelWidth

        if window:
            self.window = ui.Window('FloatFieldGrp')
            self.createUI(self.window.window)
            self.window.show()
        else:
            self.createUI(labelWidth, parent)

        if not editable:
            self.editable(False)

    def createUI (self, labelWidth=None, parent=None):
        if labelWidth == None:
            labelWidth = self.labelWidth
        if parent == None:
            self.form = cmds.formLayout()
        else:
            self.parent = parent
            self.form = cmds.formLayout(parent=self.parent)
        text = cmds.text(label=self.name, align='right', width=labelWidth)
        self.textField = cmds.textField()
        cmds.setParent('..')
        cmds.formLayout(self.form, edit=True,
                attachForm = [
                    (text, 'left', 0),
                    (self.textField, 'right', 0)],
                attachControl = [
                    (self.textField, 'left', 2, text)])

    def layout (self):
        return self.form

    def editable (self, state):
        cmds.textField(self.textField, edit=True, enable=not not state)




def createPerspCameraSetterButton ():
    annotation = 'set persp camera position as it was in %s on %s' % (cmds.file(query=True, sceneName=True), time.asctime())
    command = 'import maya.cmds as cmds\n\n'
    for attr in ['translate%s' % n for n in 'XYZ'] + ['rotate%s' % n for n in 'XYZ'] + cmds.listAttr('perspShape', read=True, write=True, keyable=True):
        command += "cmds.setAttr('persp.%s', %f)\n" % (attr, cmds.getAttr('persp.%s' % attr))

    cmds.shelfButton(parent='Custom', command=command, sourceType='python', annotation=annotation, label=annotation, imageOverlayLabel='persp', image='pythonFamily.xpm')



class Bin (object): pass # just a container for properties in the BinList classes; an bin in abstract


class SortableBinList (object):
    """creates a scrollField and allows adding and rearranging of 'bins' (unadorned frameLayouts) to it - great for hierarchy-based UIs"""
    def __init__ (self, parent=None, window=False):
        self.bins = []
        if window:
            self.window = Window('SortableBinList', 'SortableBinList')
            self.createUI(self.window.window)
            self.window.show()
        else:
            self.createUI(parent)

    def add (self):
        """adds a bin to the end of the list and connects it properly to the last bin"""
        newBin = Bin() # 'bin' is a reserved word in Python 2.6+ for binary conversion
        newBin.aboveBin = None # the bin above and to which this bin attaches
        newBin.belowBin = None # the bin below and which attaches to this bin
        newBin.internalLayout = cmds.frameLayout(parent=self.form, borderVisible=False, collapse=False, collapsable=False, labelVisible=False)
        newBin.layout = cmds.frameLayout(parent=newBin.internalLayout, borderVisible=False, collapse=False, collapsable=False, labelVisible=False)
        cmds.formLayout(self.form, edit=True, attachForm=[(newBin.internalLayout, 'left', 0), (newBin.internalLayout, 'right', 0)])
        lastBin = self.getBottomBin()
        if lastBin is not None:
            self.connectBins(lastBin, newBin)
        self.bins.append(newBin)
        if hasattr(self, 'window'):
            self.window.redraw()
        return newBin

    def connectBins (self, aboveBin, belowBin):
        """INTERNAL USE ONLY - connects bins and does no fitness or error checking of any kind"""
        if aboveBin is belowBin:
            return
        cmds.formLayout(self.form, edit=True, attachControl=[(belowBin.internalLayout, 'top', 0, aboveBin.internalLayout)])
        aboveBin.belowBin = belowBin
        belowBin.aboveBin = aboveBin

    def disconnectBin (self, movingBin):
        """INTERNAL USE ONLY - remove bin from connections and heal connections around where it was"""
        # cap any bin that would, upon moving the specified bin, be left dangling at the top or bottom of the bin list
        if movingBin.aboveBin is None:
            if movingBin.belowBin is not None:
                movingBin.belowBin.aboveBin = None
                # the following line ensures on Linux that moving the top bin's layout doesn't leave a gap above all layouts
                cmds.formLayout(self.form, edit=True, attachForm=[(movingBin.belowBin.internalLayout, 'top', 0)])
        if movingBin.belowBin is None:
            if movingBin.aboveBin is not None:
                movingBin.aboveBin.belowBin = None
                # no need to modify formLayout's hold on aboveBin here - as with belowBin above - as nothing connects to bottoms
        # connect together the bins above and below the bin we'll be moving
        if movingBin.aboveBin is not None:
            if movingBin.belowBin is not None:
                self.connectBins(movingBin.aboveBin, movingBin.belowBin)
        # tell the moving bin that it's no longer connected to the bins above and below it
        cmds.formLayout(self.form, edit=True, attachNone=[(movingBin.internalLayout, 'top')])
        movingBin.aboveBin = None
        movingBin.belowBin = None

    def delete (self, targetBin):
        self.disconnectBin(targetBin)

    def moveAbove (self, movingBin, targetBin):
        """will move the specified bin above the specified target bin and properly reconfigure connections"""
        if movingBin is targetBin:
            return
        # pull bin-to-move out of bin list; heal connections behind it
        self.disconnectBin(movingBin)
        # is there anything above the bin we want to move this above?
        aboveBin = targetBin.aboveBin
        if aboveBin is None:
            # if not, connect moving bin's layout to the top of the form
            # - no problem on Windows, but on Linux, the bins shift down by the number of bins the new top bin moved up to get there
            cmds.formLayout(self.form, edit=True, attachForm=[(movingBin.internalLayout, 'top', 0)])
        else:
            # if so, reconnect moving bin above the bin we're moving in below it
            self.connectBins(aboveBin, movingBin)
        # connect the target bin to below the bin we've moved
        self.connectBins(movingBin, targetBin)
        if hasattr(self, 'window'):
            self.window.redraw()

    def moveBelow (self, movingBin, targetBin):
        """will move the specified bin below the specified target bin and properly reconfigure connections"""
        if movingBin is targetBin:
            return
        # inverse of moveAbove - refer to its comments, then invert them :)
        self.disconnectBin(movingBin)
        belowBin = targetBin.belowBin
        if belowBin is not None:
            self.connectBins(movingBin, belowBin)
        self.connectBins(targetBin, movingBin)
        if hasattr(self, 'window'):
            self.window.redraw()

    def getTopBin (self):
        """grabs whichever bin is first in the bins list, then walks to the top bin and returns it"""
        if not self.bins:
            return None
        currentBin = self.bins[0]
        while currentBin.aboveBin is not None:
            currentBin = currentBin.aboveBin
        return currentBin

    def getBottomBin (self):
        """grabs whichever bin is first in the bins list, then walks to the bottom bin and returns it"""
        if not self.bins:
            return None
        currentBin = self.bins[0]
        while currentBin.belowBin is not None:
            currentBin = currentBin.belowBin
        return currentBin

    def printBin (self, theBin):
        """simple output of the bin's layout surrounded by the layouts above and below"""
        if theBin.aboveBin is not None:
            print 'above: %s' % theBin.aboveBin.internalLayout
        else:
            print 'above: None'
        print 'internalLayout: %s' % theBin.internalLayout
        if theBin.belowBin is not None:
            print 'below: %s' % theBin.belowBin.internalLayout
        else:
            print 'below: None'
        print ''

    def printBins (self):
        """prints simple blocks of above-bin, bin, and below-bin for all bins in order"""
        currentBin = self.getTopBin()
        while currentBin is not None:
            self.printBin(currentBin)
            currentBin = currentBin.belowBin

    def createUI (self, parent=None):
        """creates the bin list UI either in current/last, or specified layout"""
        if parent is None:
            self.layout = cmds.scrollLayout(childResizable=True)
        else:
            self.parent = parent
            self.layout = cmds.scrollLayout(parent=parent, childResizable=True) # for use by other UIs - e.g. formLayout
        self.form = cmds.formLayout()

"""
import ui
reload(ui)
sbl = ui.SortableBinList(window=True)
a = sbl.add()
b = sbl.add()
c = sbl.add()
d = sbl.add()

sbl.moveAbove(b, d)

sbl.printBins()
"""


class ArrangeableBinList (SortableBinList):

    binID = {} # dictionary that links ABL bin IDs to references to them

    def __init__ (self, parent=None, window=False, rearrangeCallback=None):
        super(ArrangeableBinList, self).__init__(parent, window)
        try:
            cmds.window(self.window.window, edit=True, title="ArrangeableBinList")
        except AttributeError:
            pass # no associated window to retitle
        self.rearrangeCallback = rearrangeCallback # helpful for window refresh, etc

    def add (self):
        newBin = super(ArrangeableBinList, self).add()
        cmds.rowLayout(numberOfColumns=2, columnWidth=(1, 14), columnAttach2=('both', 'both'), adjustableColumn=2, parent=newBin.layout)
        text = cmds.text(label='----', dragCallback=self.drag, dropCallback=self.drop)
        cmds.text(text, edit=True, annotation=id(newBin))
        ArrangeableBinList.binID[str(id(newBin))] = newBin
        newBin.layout = cmds.frameLayout(borderVisible=False, collapse=False, collapsable=False, labelVisible=False)
        return newBin

    def drag (self, dragControl, x, y, modifiers):
        return ['']

    def drop (self, dragControl, dropControl, messages, x, y, dragType):
        halfheight = int(cmds.control(dropControl, query=True, height=True) / 2.0)
        dgid = cmds.text(dragControl, query=True, annotation=True)
        dpid = cmds.text(dropControl, query=True, annotation=True)
        dragBin = ArrangeableBinList.binID[dgid]
        dropBin = ArrangeableBinList.binID[dpid]
        if y < halfheight:
            self.moveAbove(dragBin, dropBin)
        else:
            self.moveBelow(dragBin, dropBin)
        if self.rearrangeCallback:
            self.rearrangeCallback(dragBin, dropBin)

