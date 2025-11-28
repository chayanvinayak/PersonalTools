ctrls_center = '''
armBase
armBaseAdjust
backbone
head
hips
neck
neckAdjust
neckBase
neckBaseAdjust
position
root
rootAdjust
spine
spineBack
spineFront
tailBase
tailMid
tailTip
'''

ctrls_side = '''
armSettings
autoAnkle
autoWrist
clavicle
hip
ikArm
ikLeg
legSettings
pvArm
pvLeg
shoulder
'''

ctrls_center = ['ctrl_%s' % c for c in ctrls_center.split() if c]
ctrls_side = ['ctrl_%s_%s' % (s, c) for c in ctrls_side.split() if c for s in 'lr']

print ctrls_center
print ctrls_side

