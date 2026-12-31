"""Keyframe times are local to the recorded line. Geometry in head units."""
import act as a
# half width, opening, corner lift, tooth band, tongue, tilt
poses=dict(rest=(18,0,5,0,0,-1), M=(15,0,1,0,0,0), E=(30,14,6,6,3,-1),
 A=(24,31,3,6,11,0), O=(14,26,0,2,6,0), U=(10,15,0,0,2,0),
 S=(23,8,3,8,0,0), F=(19,10,2,7,0,0), R=(18,17,2,3,5,1),
 D=(23,12,3,5,5,0), ask=(15,0,-2,0,0,2), wow=(12,19,0,0,4,0),
 joy=(29,25,8,7,9,2), grin=(26,0,10,0,0,2))
INTRO=[(0,'rest'),(.24,'rest'),(.34,'M'),(.4,'M'),(.46,'E'),(.56,'A'),(.62,'D'),(.69,'A'),(.74,'D'),(.8,'U'),(.9,'E'),(1,'S'),(1.08,'D'),(1.16,'M'),(1.25,'O'),(1.34,'A'),(1.43,'S'),(1.5,'S'),(1.59,'A'),(1.67,'M'),(1.74,'R'),(1.81,'F'),(1.89,'O'),(1.97,'D'),(2.03,'M'),(2.12,'E'),(2.19,'D'),(2.29,'O'),(2.39,'U'),(2.48,'A'),(2.57,'O'),(2.64,'R'),(2.74,'rest')]
CALL=[(0,'rest'),(.28,'rest'),(.36,'M'),(.45,'E'),(.55,'A'),(.63,'R'),(.7,'ask'),(.8,'ask'),(.89,'A'),(1,'U'),(1.1,'D'),(1.18,'R'),(1.28,'E'),(1.39,'R'),(1.47,'ask'),(1.76,'ask'),(2.27,'rest')]
READ=[(13.56,'M'),(13.93,'ask'),(14.29,'wow'),(14.53,'wow'),(15,'ask')]
STARS=[(29.2,'U'),(29.53,'O'),(29.76,'wow'),(30.16,'joy'),(30.64,'joy'),(31.18,'grin')]
def draw(t,track,x,y,r=0,scale=1):
 w,h,c,teeth,tongue,tilt=[a.mix(t,*[(k,poses[p][i]) for k,p in track]) for i in range(6)]
 w*=scale*(1-.21*abs(r))
 top=[];low=[];band=[];tip=[]
 for i in range(41):
  u=i/20-1
  f=(1-u*u)**.58
  X=x+w*u
  Y=y+c*(1-u*u)+tilt*u-h*.23*f
  top.append((X,Y));low.append((X,Y+h*f))
  band.append((X,Y+min(teeth,h)*f))
  tip.append((X,Y+h*f-min(tongue,h)*max(0,1-1.65*(u+.12)**2)*f))
 if h<2:
  a.stroke(top,a.ink,4.6*scale);return
 def fill(P,Q,color):a.d.polygon([a.pt(v) for v in P+Q[::-1]],color)
 fill(top,low,'#411634')
 if teeth:fill(top,band,'#fffdf4')
 if tongue:fill(tip,low,'#ff7886')
 a.stroke(top+low[::-1],a.ink,3.3)
def mouth(t,x,y,r,track=CALL):
 draw(t,track,x+63*r,y+50,r)

def eye(x,y,width,blink=0,gaze=0,raise_by=0,tilt=0,wide=0,lash=0):
    """Round cap continuous with the iris, transitioning into a closed arc."""
    from math import sin,cos,pi
    if width<.85:return
    blink=max(0,min(1,blink))
    k=min(1,width/12)
    opening=1-blink
    h=(17.8+wide*3)*opening*k**.5
    cx=x+gaze*width*.22
    cy=y+2.5*blink
    arc=((10+wide*1.8)*opening-5*blink)*k
    def lid(u):
        return cx+width*1.045*sin(u*pi/2),cy-.46*h-arc*cos(u*pi/2)
    top=[lid(i/24) for i in range(-24,25)]
    if h>.65:
        # The iris starts below the curved cap, never protruding above it.
        lower=[(cx+.89*width*cos(pi*i/48),cy-.46*h+1.46*h*sin(pi*i/48)) for i in range(49)]
        a.d.polygon([a.pt(v) for v in top+lower],a.ink)
        light=min(1,max(0,(h-3)/9))
        if light>0:
            a.oval((cx-.31*width,cy-.31*h),4*k*light,4*k*light,'#fffaff',0)
            a.oval((cx+.33*width,cy+.36*h),1.8*k*light,1.8*k*light,'#e3d2ff',0)
    a.stroke(top,a.ink,4.5*k)
    if lash:
        for u in (.46,.72):
            X,Y=lid(lash*u)
            a.stroke([(X,Y),(X+lash*4*k,Y-1*k),(X+lash*6*k,Y-3*k)],a.ink,3.1*k)
    a.stroke([(x+1.15*width*u,y-30-raise_by+k*(tilt*u*.5-3.4*(1-u*u)))
              for u in (i/24 for i in range(-24,25))],a.ink,6*k)
