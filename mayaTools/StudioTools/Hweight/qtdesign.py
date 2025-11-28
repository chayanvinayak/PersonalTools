'''
Author: Gary Fixler
Description: The utilities herein simplify working with the QT widget/window
framework provided with Maya (versions 2010 and higher).
'''

import re
import types

try:
    import maya.cmds as cmds
except ImportError:
    print 'WARNING: maya.cmds module not found - some functionality may be broken.'

import py

reload(py)


def findAllWidgetsInUIFile (uiFile):
    '''
    Scrapes specified UI file for <widget> tags; extracts class (widget type)
    and name (auto or user created).
    '''
    f = open(uiFile, 'r')
    lines = f.readlines()
    f.close()

    widgets = []
    for line in lines:
        match = re.search('.*<widget class="(.*)" name="(.*)">.*', line)
        if match:
            kind, name = match.groups()
            if name and kind:
                widgets.append({'name':name, 'kind':kind})
    return widgets


try:
    widgetAccessors = dict([x.split(':') for x in cmds.loadUI(listTypes=True)])
except:
    print 'cmds.loadUI not found - some functionality will not work.'

def wrapAllWidgetsFromUIFile (uiFile):
    '''
    Prints out Python code which will wrap by name all the widgets found in
    specified UI file.
    '''
    for uiEl in findAllWidgetsInUIFile(uiFile):
        name, kind = uiEl['name'], uiEl['kind']
        if cmds.control(name, query=True, exists=True):
            if kind in widgetAccessors:
                print "%s = qtdesign.%s('%s')" % (name, widgetAccessors[kind],
                        cmds.control(name, query=True, fullPathName=True,))


def objectTypeUI (uiElement):
    '''
    Acccessor function returns type of specified, existing element.
    Corrects cmds.objectTypeUI return problems:
        fixes 'field' to 'textField'
        fixes 'window' to 'floatingWindow'
    '''
    try:
        uiType = cmds.objectTypeUI(uiElement)
    except:
        return None
    if uiType == 'field':
        # correct textField output
        uiType = 'textField'
    elif uiType == 'floatingWindow':
        # correct window output
        uiType = 'window'
    return uiType


class UI (object):
    '''
    DO NOT USE. This is a base class, mostly useless on its own.
    '''
    # Keywords common to windows, as well as all layouts and controls.
    globalFlags = ('exists', 'ex', 'defineTemplate', 'dt', 'useTemplate', 'ut',)

    # Keywords common to all layouts and controls.
    commonFlags = ('parent', 'p', 'enable', 'en', 'width', 'w', 'height', 'h',
            'visible', 'vis', 'visibleChangeCommand', 'vcc', 'isObscured',
            'io', 'manage', 'm', 'numberOfPopupMenus', 'npm', 'popupMenuArray',
            'pma', 'preventOverride', 'po', 'annotation', 'ann',
            'backgroundColor', 'bgc', 'enableBackground', 'ebg', 'docTag',
            'dtg', 'dragCallback', 'dgc', 'dropCallback', 'dpc',
            'fullPathName', 'fpn',)

    # Keywords common to all layouts.
    layoutFlags = ('numberOfChildren', 'nch', 'childArray', 'ca',)

    # Keywords common to all controls.
    controlFlags = ()

    windowFlags = ('exists', 'ex', 'defineTemplate', 'dt', 'useTemplate', 'ut',
            'title', 't', 'iconName', 'iconName', 'sizeable', 's', 'titleBar',
            'tb', 'minimizeButton', 'mnb', 'maximizeButton', 'mxb', 'menuBar',
            'mb', 'toolbox', 'tlb', 'titleBarMenu', 'tbm', 'menuBarVisible',
            'mbv', 'topEdge', 'te', 'leftEdge', 'le', 'topLeftCorner', 'tlc',
            'width', 'w', 'height', 'h', 'widthHeight', 'wh', 'retain', 'ret',
            'visible', 'vis', 'iconify', 'i', 'mainWindow', 'mw',
            'backgroundColor', 'bgc', 'resizeToFitChildren', 'rtf',
            'interactivePlacement', 'ip', 'minimizeCommand', 'mnc',
            'restoreCommand', 'rc', 'numberOfMenus', 'nm', 'menuArray', 'ma',
            'menuIndex', 'mi', 'docTag', 'dtg', 'frontWindow', 'fw',)

    # Available layout types.
    layoutTypes = ('columnLayout', 'flowLayout', 'formLayout',
            'shelfTabLayout', 'frameLayout', 'gridLayout', 'menuBarLayout',
            'paneLayout', 'rowColumnLayout', 'rowLayout', 'scrollLayout',
            'shelfLayout', 'tabLayout',)

    # Available control types.
    controlTypes = ('button', 'checkBox', 'intSlider', 'menuItem',
            'optionMenu', 'popupMenu', 'progressBar', 'radioButton',
            'scrollField', 'separator', 'text', 'staticText', 'textField',
            'textScrollList',)

    # Available window types.
    windowTypes = ('window',)

    # Container for flags that pass junk arguments needing to be caught.
    junkFuncs = ()

    def __init__ (self, uiElement, **kwargs):
        '''
        Creates element of specified type, or wraps passed, existing element.
        '''

        # attempt to find the passed element UI type for creation
        if uiElement in self.layoutTypes + self.controlTypes + self.windowTypes:
            # CREATE - passed argument is an available UI element type
            self.uiType = uiElement
            self.uiCommand = getattr(cmds, uiElement)
            self.uiElement = self.uiCommand(**kwargs)
        else:
            # attempt to find the existing passed element for wrapping
            uiType = objectTypeUI(uiElement)
            if uiType:
                # WRAP - object exists, and is a UI element
                self.uiType = uiType
                self.uiCommand = getattr(cmds, uiType)
                if uiType in self.windowTypes:
                    # special case; windows don't have full path names
                    self.uiElement = uiElement
                else:
                    # FIXME: Maya bug - top-level layouts resolve to window name only here :(
                    self.uiElement = self.uiCommand(uiElement, query=True, fullPathName=True)
                # TODO: set kwargs values on wrapped UI element here?
            else:
                raise RuntimeError, 'Unknown UI element or type "%s".' % uiElement

        # build instance flags list based on type
        self.flags = self.globalFlags
        if self.uiType in self.windowTypes:
            # window
            self.flags += self.windowFlags
        else:
            # layout or control
            self.flags += self.commonFlags
            if self.uiType in self.layoutTypes:
                # layout
                self.flags += self.layoutFlags
            elif self.uiType in self.controlTypes:
                # control
                self.flags += self.controlFlags

        # NOTE: Child classes must set self.junkFuncs before initing this base.
        self.wrapJunkFuncs()

    def wrapJunkFuncs (self):
        '''
        Maya UI callbacks pass a mostly useless first value. This method looks
        for functions set on flags listed in self.junkFuncs. If found, and
        not already wrapped, this wraps them with a first-arg-eating function.
        '''
        # TODO: can't get original function back; should this divert calls instead?
        # NOTE: This base class starts out with an empty self.junkFuncs.
        for junkFunc in self.junkFuncs:
            # get the function from the flag
            function = self.uiCommand(self.uiElement, query=True, **{junkFunc:True})
            # don't wrap non-functions
            if type(function) == types.FunctionType:
                # don't wrap if already wrapped
                if getattr(function, '__name__', '') != 'junkFuncArgEater':
                    # wrap with junk-arg-eating wrapper
                    def junkFuncArgEater (junkArg):
                        function()
                    # set the wrapped function back on the flag
                    self.uiCommand(self.uiElement, edit=True, **{junkFunc:junkFuncArgEater})

    def __getattr__ (self, attr):
        '''
        Returns UI element flag values and instance properties.
        '''
        if 'flags' in self.__dict__:
            if attr in self.__dict__['flags']:
                # if attr is a known flag, return its value
                kwargs = {attr: True}
                return self.uiCommand(self.uiElement, query=True, **kwargs)
        if attr == 'name':
            # helper to get end of self.uiElement path
            # NOTE: it is possible to occlude this by setting name property
            return self.__dict__['uiElement'].split('|')[-1]
        if attr in self.__dict__:
            # return whatever else might be in the instance
            return self.__dict__[attr]
        # TODO: should this let getattr() (or whatever) do the failing?
        raise KeyError, 'Key "%s" not in object.' % attr

    def __setattr__ (self, attr, value):
        '''
        Sets UI element flag values and instance properties.
        '''
        if 'flags' in self.__dict__:
            if attr in self.__dict__['flags']:
                self.uiCommand(self.__dict__['uiElement'], edit=True, **{attr:value})
                self.wrapJunkFuncs()
                return
        self.__dict__[attr] = value

    def __repr__ (self):
        # TODO: is this the best __repr__?
        return str(self.uiElement)


class Layout (UI):
    '''
    DO NOT USE. This is a base class, mostly useless on its own.
    '''
    def __init__ (self, layout=None, **kwargs):
        UI.__init__(self, layout, **kwargs)

    def __getattr__ (self, name):
        value = UI.__getattr__(self, name)
        if name == 'childArray':
            # return UI-wrapped child list
            return [globals()[objectTypeUI(kid)](kid) for kid in value]
        return value

    def __enter__ (self):
        return self

    def __exit__ (self, *args):
        cmds.setParent('..')


class Control (UI):
    '''
    DO NOT USE. This is a base class, mostly useless on its own.
    '''
    def __init__ (self, control=None, **kwargs):
        UI.__init__(self, control, **kwargs)


# LAYOUT OVERRIDES
# ----------------

class columnLayout (Layout):
    flags = UI.layoutFlags + ('adjustableColumn', 'adj', 'columnAlign', 'cal',
            'columnAttach', 'cat', 'columnOffset', 'co', 'columnWidth', 'cw',
            'rowSpacing', 'rs',)
    def __init__ (self, layout=None, **kwargs):
        Layout.__init__(self, layout or 'columnLayout', **kwargs)
        self.flags += columnLayout.flags


class flowLayout (Layout):
    flags = UI.layoutFlags + ('columnSpacing', 'cs', 'vertical', 'v', 'wrap',
            'wr',)
    def __init__ (self, layout=None, **kwargs):
        Layout.__init__(self, layout or 'flowLayout', **kwargs)
        self.flags += flowLayout.flags


class formLayout (Layout):
    flags = UI.layoutFlags + ('numberOfDivisions', 'nd', 'attachForm', 'af',
            'attachOppositeForm', 'aof', 'attachControl', 'ac',
            'attachOppositeControl', 'aoc', 'attachPosition', 'ap',
            'attachNone', 'an',)
    def __init__ (self, layout=None, **kwargs):
        Layout.__init__(self, layout or 'formLayout', **kwargs)
        self.flags += formLayout.flags

    def redistribute (self, *args, **kwargs):
        # TODO: Make sure this all works!
        """
        A playful reimagining of pymel's formLayout redistribute method.
        Evenly and vertically distributes children of formLayout.
        Pass horizontal=True to distribute children horizontally.
        Pass ints as positional arguments to change distribution ratios.
        Example:
            # distributes horizontally
            myForm.redistribute(1, 0, 2, horizontal=True)
        """
        # FIXME: fix positional arguments; they don't work
        try:
            children = self.childArray
            if not len(children):
                return
        except:
            return
        try:
            horizontal = kwargs['horizontal']
        except:
            horizontal = False
        sides = 'top bottom left right'.split()
        x, y, u, v = sides if horizontal else sides[2:] + sides[:2]
        # create ratios list, pad/fill with 1s to children-count length
        ratios = (args + (1,) * len(children))[:len(children)]
        field = self.width if horizontal else self.height
        self.attachForm = ((children[0].uiElement,u,0),
                (children[-1].uiElement,v,0))
        s = self.numberOfDivisions / len(children)
        for n, a, b in py.tweenPairs(children, enum=True):
            self.attachForm = ((a.uiElement,x,0), (a.uiElement,y,0),
                    (b.uiElement,x,0), (b.uiElement,y,0))
            self.attachPosition = ((a.uiElement,v,0,int((n+1)*s)),
                    (b.uiElement,u,0,int((n+1)*s)))

class shelfTabLayout (Layout):
    flags = UI.layoutFlags + ('tabsVisible', 'tv', 'selectTab', 'st',
            'selectTabIndex', 'sti', 'tabLabel', 'tl', 'tabLabelIndex', 'tli',
            'scrollable', 'scr', 'horizontalScrollBarThickness', 'hst',
            'verticalScrollBarThickness', 'vst', 'innerMarginWidth', 'imw',
            'innerMarginHeight', 'imh', 'image', 'i', 'imageVisible', 'iv',
            'changeCommand', 'cc', 'selectCommand', 'sc', 'preSelectCommand',
            'psc', 'doubleClickCommand', 'dcc', 'childResizable', 'cr',
            'minChildWidth', 'mcw', 'moveTab', 'mt',)
    def __init__ (self, layout=None, **kwargs):
        Layout.__init__(self, layout or 'shelfTabLayout', **kwargs)
        self.flags += shelfTabLayout.flags


class frameLayout (Layout):
    flags = UI.layoutFlags + ('borderVisible', 'bv', 'borderStyle', 'bs',
            'collapse', 'cl', 'collapsable', 'cll', 'label', 'l',
            'labelVisible', 'lv', 'labelIndent', 'li', 'font', 'fn',
            'marginHeight', 'mh', 'marginWidth', 'mw', 'collapseCommand', 'cc',
            'expandCommand', 'ec', 'preCollapseCommand', 'pcc',
            'preExpandCommand', 'pec',)
    def __init__ (self, layout=None, **kwargs):
        Layout.__init__(self, layout or 'frameLayout', **kwargs)
        self.flags += frameLayout.flags


class gridLayout (Layout):
    flags = UI.layoutFlags + ('columnsResizable', 'cr', 'allowEmptyCells',
            'aec', 'autoGrow', 'ag', 'numberOfRowsColumns', 'nrc',
            'numberOfRows', 'nr', 'numberOfColumns', 'nc', 'cellWidthHeight',
            'cwh', 'cellWidth', 'cw', 'cellHeight', 'ch', 'gridOrder', 'go',
            'position', 'pos',)
    def __init__ (self, layout=None, **kwargs):
        Layout.__init__(self, layout or 'gridLayout', **kwargs)
        self.flags += gridLayout.flags


class menuBarLayout (Layout):
    flags = UI.layoutFlags + ('menuBarVisible', 'mbv', 'numberOfMenus', 'nm',
            'menuArray', 'ma', 'menuIndex', 'mi',)
    def __init__ (self, layout=None, **kwargs):
        Layout.__init__(self, layout or 'menuBarLayout', **kwargs)
        self.flags += menuBarLayout.flags


class paneLayout (Layout):
    flags = UI.layoutFlags + ('configuration', 'cn', 'setPane', 'sp',
            'activePane', 'ap', 'activePaneIndex', 'api',
            'activeFrameThickness', 'aft', 'separatorThickness', 'st',
            'paneSize', 'ps', 'pane1', 'p1', 'pane2', 'p2', 'pane3', 'p3',
            'pane4', 'p4', 'paneUnderPointer', 'pup', 'staticWidthPane', 'swp',
            'staticHeightPane', 'shp', 'numberOfVisiblePanes', 'nvp',
            'separatorMovedCommand', 'smc',)
    def __init__ (self, layout=None, **kwargs):
        Layout.__init__(self, layout or 'paneLayout', **kwargs)
        self.flags += paneLayout.flags


class rowColumnLayout (Layout):
    flags = UI.layoutFlags + ('numberOfColumns', 'nc', 'numberOfRows', 'nr',
            'columnWidth', 'cw', 'rowHeight', 'rh', 'columnAlign', 'cal',
            'rowAlign', 'ral', 'columnAttach', 'cat', 'rowAttach', 'rat',
            'columnOffset', 'co', 'rowOffset', 'ro', 'columnSpacing', 'cs',
            'rowSpacing', 'rs',)
    def __init__ (self, layout=None, **kwargs):
        Layout.__init__(self, layout or 'rowColumnLayout', **kwargs)
        self.flags += rowColumnLayout.flags


class rowLayout (Layout):
    flags = UI.layoutFlags + ('numberOfColumns', 'nc', 'columnWidth', 'cw',
            'columnWidth1', 'cw1', 'columnWidth2', 'cw2', 'columnWidth3',
            'cw3', 'columnWidth4', 'cw4', 'columnWidth5', 'cw5',
            'columnWidth6', 'cw6', 'columnAttach', 'cat', 'columnAttach1',
            'ct1', 'columnAttach2', 'ct2', 'columnAttach3', 'ct3',
            'columnAttach4', 'ct4', 'columnAttach5', 'ct5', 'columnAttach6',
            'ct6', 'columnOffset1', 'co1', 'columnOffset2', 'co2',
            'columnOffset3', 'co3', 'columnOffset4', 'co4', 'columnOffset5',
            'co5', 'columnOffset6', 'co6', 'rowAttach', 'rat', 'columnAlign',
            'cal', 'columnAlign1', 'cl1', 'columnAlign2', 'cl2',
            'columnAlign3', 'cl3', 'columnAlign4', 'cl4', 'columnAlign5',
            'cl5', 'columnAlign6', 'cl6', 'adjustableColumn', 'adj',
            'adjustableColumn1', 'ad1', 'adjustableColumn2', 'ad2',
            'adjustableColumn3', 'ad3', 'adjustableColumn4', 'ad4',
            'adjustableColumn5', 'ad5', 'adjustableColumn6', 'ad6',)
    def __init__ (self, layout=None, **kwargs):
        Layout.__init__(self, layout or 'rowLayout', **kwargs)
        self.flags += rowLayout.flags


class scrollLayout (Layout):
    flags = UI.layoutFlags + ('horizontalScrollBarThickness', 'hst',
            'verticalScrollBarThickness', 'vst', 'childResizable', 'cr',
            'scrollAreaWidth', 'saw', 'scrollAreaHeight', 'sah',
            'scrollAreaValue', 'sav', 'minChildWidth', 'mcw', 'resizeCommand',
            'rc', 'scrollPage', 'sp', 'scrollByPixel', 'sbp',)
    def __init__ (self, layout=None, **kwargs):
        Layout.__init__(self, layout or 'scrollLayout', **kwargs)
        self.flags += scrollLayout.flags


class shelfLayout (Layout):
    flags = UI.layoutFlags + ('style', 'st', 'cellWidth', 'cw', 'cellHeight',
            'ch', 'cellWidthHeight', 'cwh', 'position', 'pos',)
    def __init__ (self, layout=None, **kwargs):
        Layout.__init__(self, layout or 'shelfLayout', **kwargs)
        self.flags += shelfLayout.flags


class tabLayout (Layout):
    flags = UI.layoutFlags + ('tabsVisible', 'tv', 'selectTab', 'st',
            'selectTabIndex', 'sti', 'tabLabel', 'tl', 'tabLabelIndex', 'tli',
            'scrollable', 'scr', 'horizontalScrollBarThickness', 'hst',
            'verticalScrollBarThickness', 'vst', 'innerMarginWidth', 'imw',
            'innerMarginHeight', 'imh', 'image', 'i', 'imageVisible', 'iv',
            'changeCommand', 'cc', 'selectCommand', 'sc', 'preSelectCommand',
            'psc', 'doubleClickCommand', 'dcc', 'childResizable', 'cr',
            'minChildWidth', 'mcw', 'moveTab', 'mt',)
    def __init__ (self, layout=None, **kwargs):
        Layout.__init__(self, layout or 'tabLayout', **kwargs)
        self.flags += tabLayout.flags


# CONTROL OVERRIDES
# -----------------

class button (Control):
    flags = ('label', 'l', 'align', 'al', 'recomputeSize', 'rs', 'command',
            'c', 'actOnPress', 'aop', 'actionIsSubstitute', 'ais',)
    junkFuncs = ('command',)

    def __init__ (self, control=None, **kwargs):
        Control.__init__(self, control or 'button', **kwargs)
        self.flags += button.flags


class checkBox (Control):
    flags = ('changeCommand', 'cc', 'label', 'l', 'value', 'v', 'align',
            'al', 'editable', 'ed', 'recomputeSize', 'rs', 'onCommand', 'onc',
            'offCommand', 'ofc', 'changeCommand', 'cc',)
    junkFuncs = ('onCommand', 'offCommand',)

    def __init__ (self, control=None, **kwargs):
        Control.__init__(self, control or 'checkBox', **kwargs)
        self.flags += checkBox.flags


class intSlider (Control):
    flags = ('minValue', 'min', 'maxValue', 'max', 'value', 'v', 'step',
            's', 'horizontal', 'hr', 'changeCommand', 'cc', 'dragCommand',
            'dc',)
    junkFuncs = ('changeCommand',)

    def __init__ (self, control=None, **kwargs):
        Control.__init__(self, control or 'intSlider', **kwargs)
        self.flags += intSlider.flags


class menuItem (Control):
    # no analog in Qt Designer
    flags = ('label', 'l', 'divider', 'd', 'checkBox', 'cb', 'isCheckBox',
            'icb', 'radioButton', 'rb', 'isRadioButton', 'irb', 'optionBox',
            'ob', 'isOptionBox', 'iob', 'enable', 'en', 'parent', 'p',
            'insertAfter', 'ia', 'collection', 'cl', 'image', 'i',
            'imageOverlayLabel', 'iol', 'familyImage', 'fi',
            'allowOptionBoxes', 'aob', 'subMenu', 'sm', 'tearOff', 'to',
            'annotation', 'ann', 'docTag', 'dtg', 'data', 'da',
            'radialPosition', 'rp', 'command', 'c', 'dragMenuCommand', 'dmc',
            'dragDoubleClickCommand', 'ddc', 'postMenuCommand', 'pmc',
            'postMenuCommandOnce', 'pmo', 'sourceType', 'stp', 'keyEquivalent',
            'ke', 'altModifier', 'alt', 'optionModifier', 'opt',
            'ctrlModifier', 'ctl', 'commandModifier', 'cmd', 'shiftModifier',
            'sh', 'enableCommandRepeat', 'ecr', 'echoCommand', 'ec',
            'italicized', 'itl', 'boldFont', 'bld',)
    junkFuncs = ('command', 'dragMenuCommand', 'postMenuCommand',
            'postMenuCommandOnce',)

    def __init__ (self, control=None, **kwargs):
        Control.__init__(self, control or 'menuItem', **kwargs)
        self.flags += menuItem.flags
        self.flags = self.flags


class optionMenu (Control):
    flags = ('changeCommand', 'cc', 'itemListShort', 'ils', 'itemListLong',
            'ill', 'label', 'l', 'numberOfItems', 'ni', 'select', 'sl',
            'value', 'v',)
    junkFuncs = ('changeCommand',)

    def __init__ (self, control=None, **kwargs):
        Control.__init__(self, control or 'optionMenu', **kwargs)
        self.flags += optionMenu.flags


class popupMenu (Control):
    # no analog in Qt Designer
    flags = ('altModifier', 'alt', 'ctrlModifier', 'ctl', 'shiftModifier',
            'sh', 'button', 'b', 'allowOptionBoxes', 'aob', 'markingMenu',
            'mm', 'postMenuCommand', 'pmc', 'postMenuCommandOnce', 'pmo',
            'numberOfItems', 'ni', 'itemArray', 'ia', 'deleteAllItems', 'dai',)
    junkFuncs = ('postMenuCommand', 'postMenuCommandOnce',)

    def __init__ (self, control=None, **kwargs):
        Control.__init__(self, control or 'popupMenu', **kwargs)
        self.flags += popupMenu.flags


class progressBar (Control):
    flags = ('isCancelled', 'ic', 'progress', 'pr', 'step', 's', 'minValue',
            'min', 'maxValue', 'max', 'isMainProgressBar', 'imp', 'status',
            'st', 'isInterruptable', 'ii', 'beginProgress', 'bp',
            'endProgress', 'ep',)
    def __init__ (self, control=None, **kwargs):
        Control.__init__(self, control or 'progressBar', **kwargs)
        self.flags += progressBar.flags


class radioButton (Control):
    flags = ('label', 'l', 'collection', 'cl', 'select', 'sl', 'align',
            'al', 'editable', 'ed', 'recomputeSize', 'rs', 'data', 'da',
            'onCommand', 'onc', 'offCommand', 'ofc', 'changeCommand', 'cc',)
    junkFuncs = ('onCommand', 'offCommand', 'changeCommand',)

    def __init__ (self, control=None, **kwargs):
        Control.__init__(self, control or 'radioButton', **kwargs)
        self.flags += radioButton.flags


class scrollField (Control):
    flags = ('wordWrap', 'ww', 'enterCommand', 'ec', 'keyPressCommand',
            'kpc', 'changeCommand', 'cc', 'font', 'fn', 'text', 'tx',
            'insertText', 'it', 'insertionPosition', 'ip', 'selection', 'sl',
            'clear', 'cl', 'editable', 'ed', 'numberOfLines', 'nl',)
    junkFuncs = ('enterCommand', 'keyPressCommand', 'changeCommand',)

    def __init__ (self, control=None, **kwargs):
        Control.__init__(self, control or 'scrollField', **kwargs)
        self.flags += scrollField.flags


class separator (Control):
    flags = ('style', 'st', 'horizontal', 'hr',)
    def __init__ (self, control=None, **kwargs):
        Control.__init__(self, control or 'separator', **kwargs)
        self.flags += separator.flags


class text (Control):
    flags = ('label', 'l', 'align', 'al', 'font', 'fn', 'recomputeSize',
            'rs', 'wordWrap', 'ww', 'dropRectCallback', 'drc', 'hyperlink',
            'hl',)
    def __init__ (self, control=None, **kwargs):
        Control.__init__(self, control or 'text', **kwargs)
        self.flags += text.flags


class textField (Control):
    flags = ('text', 'tx', 'fileName', 'fi', 'font', 'fn', 'insertText',
            'it', 'insertionPosition', 'ip', 'editable', 'ed', 'changeCommand',
            'cc', 'enterCommand', 'ec', 'receiveFocusCommand', 'rfc',
            'alwaysInvokeEnterCommandOnReturn', 'aie',)
    junkFuncs = ('changeCommand', 'enterCommand', 'receiveFocusCommand',)

    def __init__ (self, control=None, **kwargs):
        Control.__init__(self, control or 'textField', **kwargs)
        self.flags += textField.flags

    def __delattr__ (self, name):
        if name == 'text':
            # allows for clearing textField via `del textField.text`
            self.text = ''
        else:
            if name in self.__dict__:
                del self.__dict__[name]


class textScrollList (Control):
    flags = ('append', 'a', 'appendPosition', 'ap', 'allItems', 'ai',
            'allowAutomaticSelection', '', 'aas', 'allowMultiSelection', 'ams',
            'doubleClickCommand', 'dcc', 'deleteKeyCommand', 'dkc',
            'numberOfItems', 'ni', 'numberOfRows', 'nr',
            'numberOfSelectedItems', 'nsi', 'removeAll', 'ra', 'removeItem',
            'ri', 'removeIndexedItem', 'rii', 'selectCommand', 'sc',
            'selectItem', 'si', 'selectIndexedItem', 'sii', 'deselectAll',
            'da', 'deselectItem', 'di', 'deselectIndexedItem', 'dii',
            'showIndexedItem', 'shi', 'font', 'fn',)
    junkFuncs = ('doubleClickCommand', 'deleteKeyCommand',)

    def __init__ (self, control=None, **kwargs):
        Control.__init__(self, control or 'textScrollList', **kwargs)
        self.flags += textScrollList.flags

    def invertSelection (self):
        # TODO: Make sure this all works!
        sel = self.selectIndexedItem
        self.selectIndexedItem = list(set(sel or []) ^ set(range(1,
            self.numberOfItems + 1) or []))
        if sel:
            self.deselectIndexedItem = sel


class window (UI):
    # no analog in Qt Designer
    junkFuncs = ('minimizeCommand', 'restoreCommand',)

    def __init__ (self, win=None, autoShow=True, unique=True, **kwargs):
        '''
        Creates window (or wraps passed window) with new abilities.
        Pass autoShow=False to prevent created window from appearing.
        Pass unique=False to allow multiples of the same window (default:True)
        '''
        UI.__init__(self, win or 'window', **kwargs)
        if not win:
            self.autoShow = autoShow == True

    def show (self):
        cmds.showWindow(self.uiElement)

    def __enter__ (self):
        return self

    def __exit__ (self, *args):
        # TODO: Needs thorough testing.
        if self.autoShow:
            self.show()
            if not self.visible:
                print 'Unable to show window %s, deleting.' % self.uiElement
                cmds.deleteUI(self.uiElement)

