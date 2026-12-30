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
def hand(p,angle=0,k=1,side=1,turn=1,curl=0,point=0,close=False):
    # turn +1 palm, -1 back. Keep stroke width through edge-on view.
    a,b=p
    def at(x,y):
        x*=side
        return a+k*(x*cos(angle)-y*sin(angle)),b+k*(x*sin(angle)+y*cos(angle))
    def digit(path,width):
        tube([at(*q) for q in path],white,k*width,3 if close else 4)
    n=4 if close else 3
    spread=.26+.74*abs(turn)
    for i in reversed(range(n)):
        f=i-(n-1)/2
        x=f*(14 if close else 19)*turn
        h=(47,53,48,35)[i] if close else (48,53,42)[i]
        bend=curl if i==0 else max(curl,point)
        y=-37-h*(1-.86*bend)
        digit([(x,-27),(x+f*4*turn,-40-h*.46*(1-bend)),(x+f*9*turn+11*(1-abs(turn)),y)],12 if close else 19)
    thumb=-turn*(42-33*curl)
    if turn<-.32:digit([(-13*turn,-11),(thumb-7*(1-abs(turn)),-31+curl*6)],14 if close else 19)
    oval(at(0,-19),k*(15+16*spread),k*29,white,3 if close else 4)
    if turn>0 and close:
        stroke([at(-18*turn,-24),at(14*turn,-29)],'#d9cbdb',2)
    if turn<-.5 and close:
        for i in range(8):
            x=(i%4)*9-15
            y=-12-(i//4)*11
            stroke([at(x,y),at(x+1,y-3)],'#a092ad',1.3)
    if turn>=-.32:digit([(-13*turn,-11),(thumb-7*(1-abs(turn)),-31+curl*6)],14 if close else 19)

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
