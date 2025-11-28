import os
import sys
#import termios
#import fcntl


def dictToList (d, tuples=False):
    t = []
    for k in d.keys():
        if tuples:
            t.append((k, d[k]))
        else:
            t.append([k, d[k]])
    return t

def tweenPairs (items, enum=False):
    '''
    Essentially loops over the spaces between items.
    With an input of xrange(4), yields these pairs:
        [0,1], [1,2], [2,3], [3,4]
    '''
    c = 0
    for i in range(1, len(items)):
        if enum:
            yield [c] + items[i-1:i+1]
            c += 1
        else:
            yield items[i-1:i+1]

def fileLineGroups (f, count=2, truncate=True):
    lines = []
    for line in f:
        lines.append(line)
        if len(lines) == count:
            yield lines
            lines = lines[1:]
    if not truncate:
        if lines:
            yield lines

def divSeq (items, grouping=2, truncate=True, reflect=False):
    '''
    Yields input sequence in groups set by grouping.
    With an input of xrange(6), grouping=2, yields:
        [0,1], [2,3], [4,5]
    Set truncate to False to receive any partial,
    final group; True simplifies list unpacking.
    Use reflect to iterate groups first in original
    order, then mirrored, before moving to the next.
    '''
    out = []
    reflected = False
    for i in range(0, len(items)):
        out.append(items[i])
        if len(out) == grouping:
            yield out
            reflectedOut = out
            out = []
            if reflect:
                reflected=True
        if reflected:
            yield list(reversed(reflectedOut))
            reflected=False
    if not truncate:
        if out:
            yield out
        if reflect:
            yield list(reversed(out))

def getUserProps (instance):
    return [(key, instance.__dict__[key]) for key in instance.__dict__]

def printUserProps (instance):
    for key, val in getUserProps(instance):
        print '%s: %s' % (key, val)

def is_number (s):
    try:
        float (s)
        return True
    except ValueError:
        return False


def ensure_dir (f):
    '''
    Ensures that the specified directory path exists, creating it if not.
    Dir names should be of the form 'alpha/beta/gamma/'.
    NOTE: Trailing "/" matters; without it, final path element is trimmed.

    From this stackoverflow comment:
    http://stackoverflow.com/q/273192/955926
    '''
    # TODO: test; find edge cases; how does this handle failure? cross-OS?
    d = os.path.dirname(f)
    if not os.path.exists(d):
        os.makedirs(d)


def getch():
    '''
    Waits for the user to press a single character. Returns character on press.

    From this blog post:
    http://love-python.blogspot.com/2010/03/getch-in-python-get-single-character.html

    From this stackoverflow comment:
    http://stackoverflow.com/a/7259460
    '''

    fd = sys.stdin.fileno()

    oldterm = termios.tcgetattr(fd)
    newattr = termios.tcgetattr(fd)
    newattr[3] = newattr[3] & ~termios.ICANON & ~termios.ECHO
    termios.tcsetattr(fd, termios.TCSANOW, newattr)

    oldflags = fcntl.fcntl(fd, fcntl.F_GETFL)
    fcntl.fcntl(fd, fcntl.F_SETFL, oldflags | os.O_NONBLOCK)

    try:
        while 1:
            try:
                c = sys.stdin.read(1)
                break
            except IOError: pass
    finally:
        termios.tcsetattr(fd, termios.TCSAFLUSH, oldterm)
        fcntl.fcntl(fd, fcntl.F_SETFL, oldflags)
    return c

