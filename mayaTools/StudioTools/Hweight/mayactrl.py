"""
This file contains classes and functions
for creating and working with ctrls in Maya.
"""
try:
    import maya.cmds as cmds
except ImportError:
    print 'WARNING: maya.cmds module not found - some functionality may be broken.'

import res
import ob

reload(ob)


class ZeroPiv (object):
    """
    Create a piv group and a parent zero group.
    """

    def __init__ (self,
            basename,
            transform = None,
            matchTranslation = True,
            matchRotation = True,
            zero_prefix = res.prefix_zero,
            piv_prefix = res.prefix_piv,
            ):
        self.basename = basename
        self.zero_prefix = zero_prefix
        self.piv_prefix = piv_prefix
        self.zero, self.piv = ob.createMatchedWSZeroedPiv(
                transform,
                basename,
                matchTranslation,
                matchRotation,
                piv_prefix,
                zero_prefix)


class ZeroCtrl (object):
    """
    Create a rig-decoupled curve control with parent/child
    ZeroPivs, and extended functionality/curve swapability.
    createCtrl value is ignored if ctrl is specified.
    Constrain this to other things via instance.top.
    Constrain objects to this via instance.bottom.
    """
    def __init__ (self,
            basename,
            transform = None,
            matchTranslation = True,
            matchRotation = True,
            ctrl = None, # for wrapping purposes
            createCtrl = True, # only if ctrl not specified
            rename = True, # should the control be named to match the convention
            zero_prefix = res.prefix_zero, # TODO: move prefixes to name convention module/class?
            piv_prefix = res.prefix_piv,
            ):

        self.basename = basename
        self.sup = ZeroPiv('%s_sup' % basename, transform, matchTranslation, matchRotation, zero_prefix, piv_prefix)
        self.top = self.sup.zero
        self.sub = ZeroPiv('%s_sub' % basename, transform, matchTranslation, matchRotation, zero_prefix, piv_prefix)
        self.bottom = self.sub.piv

        if not ctrl:
            if createCtrl:
                ctrl = cmds.spaceLocator()[0]
        if ctrl:
            self.setCtrl(ctrl, rename=rename)
        else:
            self.delCtrl()

    def delCtrl (self):
        """
        Delete the control and reparent the sub to the sup.
        """
        self.sub.zero = cmds.parent(self.sub.zero, self.sup.piv)[0]
        try:
            cmds.delete(self.ctrl)
        except:
            pass
        try:
            cmds.delete(self.zero)
        except:
            pass
        self.ctrl = None
        self.zero = None

    def setCtrl (self, ctrl, rename=True):
        """
        Connect specified control in between sup and sub.
        """
        self.delCtrl()
        if rename:
            ctrl = cmds.rename(ctrl, '%s%s' % (res.prefix_ctrl, self.basename))
        self.zero, self.ctrl = ob.zero(ctrl)[0]
        self.zero = cmds.parent(self.zero, self.sup.piv)[0]
        ob.zeroOut(self.zero)
        self.sub.zero = cmds.parent(self.sub.zero, self.ctrl)[0]


class RingCtrl (ZeroCtrl):
    """
    Create a standard Maya nurbs circle curve.
    """

    def __init__ (self,
            basename,
            transform = None,
            normal = (1,0,0), # TODO: axisize normal argument
            scale = 1.0,
            **kwargs):
        curve = cmds.circle(
                constructionHistory = True,
                object = True,
                normal = normal,
                radius = scale,
                )[0]

        super(RingCtrl, self).__init__(basename, transform, ctrl=curve, **kwargs)

