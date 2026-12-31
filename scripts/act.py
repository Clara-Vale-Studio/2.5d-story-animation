"""Drawing primitives, hands and segmented limbs."""
import sys, subprocess
from math import sin,cos,pi,hypot,sqrt
from PIL import Image, ImageDraw, ImageFilter
S=2
ink='#291455'
white='#fffaff'
blue='#0967f4'
shade='#1247bc'
hair='#512e25'
def pt(p):return tuple(round(x*S) for x in p)
def oval(p,x,y,c,w=4):
    a,b=p
    d.ellipse((*pt((a-x,b-y)),*pt((a+x,b+y))),fill=c,outline=ink,width=round(S*w))
def stroke(points,c,w):
    d.line([pt(p) for p in points],c,round(w*S),joint='curve')
    for p in points:oval(p,w/2,w/2,c,0)
def tube(points,c,w,r=4):
    stroke(points,ink,w+2*r)
    stroke(points,c,w)
def poly(points,c,w=4):
    d.polygon([pt(p) for p in points],c)
    stroke(points+[points[0]],ink,w)
def mix(t,*keys):
    for (a,x),(b,y) in zip(keys,keys[1:]):
        if t<=b:
            u=max(0,(t-a)/(b-a))
            return x+(y-x)*u*u*(3-2*u)
    return keys[-1][1]
def hand(p,angle=0,k=1,side=1,turn=1,curl=0,point=0,close=False,*,color='#fff5ea'):
    """Wrist pivot, three fingers plus opposed thumb. close adds a fourth finger."""
    c=max(0,min(1,curl))
    turn=max(-1,min(1,turn))
    ca,sa=cos(angle),sin(angle)
    def xy(u,v):
        u*=side
        return p[0]+k*(u*ca-v*sa),p[1]+k*(u*sa+v*ca)
    def line(path,col,width):
        stroke([xy(*q) for q in path],col,k*width)
    n=4 if close else 3
    edge=abs(turn)
    thick=3.5 if close else 4.6
    palm=30+23*edge
    bones=[([(0,0),(0,-18)],.76*palm), ([(0,-18),(0,-34)],palm)]
    digits=[]
    for i in range(n):
        f=(i/(n-1)-.5)*2
        x=f*17*turn
        length=((38,44,39,29) if close else (39,45,34))[i]
        bend=max(c,point if i else 0)
        bend=min(1,bend*(1+.085*f))
        dx=(f*5*turn+7*(1-edge))*(1-bend)
        mid=(x+dx,-36-length*.53*(1-.45*bend))
        end=(x+1.8*dx+turn*bend*4,-36-length*(1-bend)+bend**3*14)
        digits.append(([(x,-31),mid,end],14.5 if close else 19))
    opposition=max(c,point*.8)
    thumb=([(-11*turn,-16),(-32*turn,-32),((-44+47*opposition)*turn,-49+14*opposition)],19)
    # Merge roots into one silhouette, then mark only the distal separations.
    paths=bones+digits+[thumb]
    for extra,col in [(thick*2,ink),(0,color)]:
        for path,width in paths:line(path,col,width+extra)
    for i,(path,width) in reversed(list(enumerate(digits))):
        fold=max(c,point if i else 0)
        if i and edge>.05 and (fold<=.56 or turn<0):
            _,m,e=path
            _,m2,e2=digits[i-1][0]
            line([((e[0]+e2[0])/2,max(e[1],e2[1])-3),
                  ((m[0]+m2[0])/2,(m[1]+m2[1])/2),
                  ((path[0][0]+digits[i-1][0][0][0])/2,-40)],ink,3.4*edge)
        if fold>.56 and turn>0:
            line(path[1:],ink,width+5*(fold-.56)/.44)
            line(path[1:],color,width)
    if turn>0:
        line(thumb[0][1:],ink,19+6*turn)
        line(thumb[0],color,19)
        line([(-12,-13),(-6,-20),(-5,-26)],'#dfbbbe',2.2*turn)

def paper_grip(p,side,u,color='#fff5ea',front=True):
    """Render rear fingers before paper and opposing thumb after paper."""
    x,y=p
    def q(s,t):return x+s*side,y+t
    if not front:
        for i in range(3):
            tube([q(6,-10+i*10),q(-13-6*u+abs(i-1)*4,-12+i*10)],color,11,2)
        tube([q(10,3),q(4,-4)],color,28,2.5)
    else:
        tube([q(8,6),q(2,1),q(-4-10*u,-6-3*u)],color,13,2.3)
        stroke([q(6,7),q(3,5)],'#dfbbbe',1.6)

def cuff(p,q,width,depth):
    x,y=p
    a,b=q[0]-x,q[1]-y
    r=max(1,hypot(a,b))
    a,b=a/r,b/r
    def corner(i,j):return x+i*b*width+j*a*depth,y-i*a*width+j*b*depth
    poly([corner(-1,0),corner(1,0),corner(1,1),corner(-1,1)],blue)
    stroke([corner(-.97,.75),corner(.97,.75)],shade,4)
def arm(s,w,sign,angle,elbow=None,**pose):
    dx,dy=w[0]-s[0],w[1]-s[1]
    dist=max(1,hypot(dx,dy))
    h=sqrt(max(0,145**2-(dist/2)**2))*sign
    e=(s[0]+dx/2-dy*h/dist,s[1]+dy/2+dx*h/dist)
    if elbow is not None:e=elbow
    def along(f):return tuple(x+(y-x)*f for x,y in zip(e,w))
    tube([s,e],blue,86)
    tube([e,w],white,48)
    tube([e,along(.36)],blue,72)
    cuff(along(.50),w,46,23)
    hand(w,angle,**pose)

def lever_grip(q,fist,folds,color='#fff5ea'):
    """q maps handle-local coordinates to world space. +y points down the grip."""
    # Thumb passes below the lever. Knuckles meet the upper tangent first.
    tube([q(-17,0),q(-10,12),q(4,9)],color,11,2)
    tube([q(-17,-4),q(-11,-8),q(4,-9)],color,24,2.4)
    stroke([q(-23,0),q(-16,-2),q(-12,5)],color,17)
    joints=[]
    for i,fold in enumerate(folds):
        u=(i-(len(folds)-1)/2)*10
        v=-10-3*sin(i*1.18)
        reach=(1-fold)*(1-fist)
        root=q(u,v)
        mid=q(u+u*.09*reach,v+9-16*reach)
        end=q(u+u*.16*reach,8+3*sin(i*1.36)-reach*(31+4*sin(i)))
        joints.append([root,mid,end])
    for path in joints:
        stroke(path,ink,13)
    for path in joints:
        stroke(path,color,10)
    for left,right in zip(joints,joints[1:]):
        seam=[((l[0]+r[0])/2,(l[1]+r[1])/2) for l,r in zip(left,right)]
        stroke(seam,ink,1.9)
    # Close the joins where the rounded fingertips meet.
    for left,right in zip(joints,joints[1:]):
        for i in (0,-1):
            x,y=left[i];u,v=right[i]
            X,Y=(x+u)/2,(y+v)/2
            length=max(1,hypot(u-x,v-y))
            sign=1 if (right[-1][1]-right[0][1])*(1 if i else -1)>0 else -1
            stroke([(X,Y),(X-sign*(v-y)*3/length,Y+sign*(u-x)*3/length)],ink,1.9)
    if fist>.02:
        tube([q(-10,6),q(-10+15*fist,6-4*fist)],color,10*fist,1.8*fist)
    return joints
