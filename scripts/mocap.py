"""Retarget Rigify FK tracks to the proportions and contact points of the shot."""
import json
from math import atan2, degrees, hypot
from pathlib import Path
from functools import lru_cache
from joints import advance
data=json.loads((Path(__file__).resolve().parents[1]/'assets/tracks.json').read_text())
def sat(x):return min(1,max(0,x))
def ease(x,a,b):
    z=sat((x-a)/(b-a))
    return z*z*(3-2*z)
def lin(a,b,u):return a+(b-a)*u
@lru_cache(512)
def sample(name,f):
    frames=data[name]; f=max(2,min(f,len(frames)-1.001))
    i=int(f)
    return {k:tuple(lin(a,b,f-i) for a,b in zip(p,frames[i+1][k])) for k,p in frames[i].items()}
def base(p,i):return (p['Lhip'][i]+p['Rhip'][i])/2
def straight(t):
    return sample('16_15',max(3,min(87,13+(t-.56)*37)))
def turning(t):
    return sample('16_17',54+min(46,max(0,(t-3.36)*25)))
def walk(t):
    p=straight(t)
    x=145+402*sat((1.60-base(p,1))/4.38)
    bob=(base(p,2)-1.064)*191*(1-ease(t,2.39,2.6))
    feet=[]
    for j,s in enumerate('RL'):
        foot=p[s+'ankle']
        # Stance contacts are fixed. Use the measured ankle path between them.
        f=t*25
        # Fit to the distance covered in the shot, preserving the six contact events.
        marks=([(4,14,112,221),(25,35,221,363),(45,55,363,511)] if j==0 else
               [(14,24,161,296),(35,45,296,441),(55,64,441,581)])
        fx=marks[0][2];lift=0
        for left,right,x0,x1 in marks:
            if f>=right:fx=x1;continue
            if f<=left:break
            start=straight(left/25)[s+'ankle'][1]
            end=straight(right/25)[s+'ankle'][1]
            u=sat((start-foot[1])/(start-end))
            fx=lin(x0,x1,u)
            lift=max(0,foot[2]-.136)*183*ease(f,left,left+2)*(1-ease(f,right-2,right))
            break
        feet.append((fx,626-lift))
    return x,feet,bob,0
def arm(t,side,origin):
    p=straight(t)
    s='R' if side==1 else 'L'
    upper,beta=angles(p,s,1)
    # Compensate the source arm rest bias and amplify shoulder rotation for the short sleeve.
    upper=(upper+1.5)*1.57-5
    beta=(beta-22)*1.36+9
    e=advance(origin,86,upper)
    return e,advance(e,86,beta),beta,beta*.74
def angles(p,s,i):
    def joint(n,m):
        a,b=p[s+n],p[s+m]
        return degrees(atan2(a[i]-b[i],a[2]-b[2]))
    return joint('shoulder','elbow'),joint('elbow','wrist')
def approach(t):
    p=turning(t)
    # Rotate camera-facing artwork with measured shoulder yaw; avoid head flicker.
    u=sat(atan2(p['Lshoulder'][1]-p['Rshoulder'][1],p['Lshoulder'][0]-p['Rshoulder'][0])/1.56)
    q=sat((base(p,0)+.60)/1.44)
    depth=.54*q+.46*ease(t,3.72,4.97)
    return 1010-90*q,563+87*depth,.78+.22*depth,u
def shoe_path(t,near):
    p=turning(t)
    s='R' if near else 'L'
    a=p[s+'ankle']
    if near:
        start,end=(1040,563),(948,650)
        u=sat((a[0]+.78)/1.30) if t>4 else 0
    elif t<4.42:
        start,end=(980,563),(939,590)
        u=sat((a[0]+.605)/.445)
    else:
        start,end=(939,590),(892,646)
        u=sat((a[0]+.13)/1.27)
    return lin(start[0],end[0],u),lin(start[1],end[1],u),max(0,a[2]-.139)*201*ease(t,3.36,3.54)*(1-ease(t,5.08,5.23))
def step_arm(t,near):
    p=turning(t)
    u=approach(t)[3]
    a,b=angles(p,'R' if near else 'L',0)
    return (a if near else b)*u*(1-ease(t,5.04,5.32))
def girl_arm(t,near):
    p=turning(t)
    u=approach(t)[3]
    a,b=angles(p,'R' if near else 'L',0)
    relax=ease(t,5,5.27)
    # Short torso: exaggerate the measured counter-rotation relative to the thigh.
    # Keep arm and trailing hand on the same continuous angular branch.
    if near:
        stride=p["Rknee"][0]-p["Rhip"][0]
        a+=stride*46-6
        b+=stride*40+1
    else:
        a-=4
        b-=3
    return (lin(lin(9 if near else -9,a,u),7 if near else 3,relax),
            lin(lin(5 if near else -5,b,u),-10,relax))
def knee_x(t,near,sister=False):
    p=turning(t) if sister else straight(t)
    s='R' if near else 'L'
    axis=0 if sister else 1
    return (p[s+'hip'][axis]-p[s+'knee'][axis])*166
