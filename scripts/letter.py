"""python3 letter.py silent.mp4. A 25 fps handoff study."""
from pathlib import Path
from math import sin,cos,pi,sqrt,hypot,atan2
import random,sys,subprocess
from PIL import Image,ImageDraw,ImageFilter,ImageChops
import act as a
import expression as fx
from mocap import walk,arm as walking_arm,approach,step_arm,shoe_path,girl_arm,knee_x,straight,turning,base
from joints import swing_arm,advance
from act import tube,stroke,oval,poly,mix,ink
ROOT=Path(__file__).resolve().parents[1]
skin='#fff5ea'
def blend(p,q,u):return tuple(x+(y-x)*u for x,y in zip(p,q))
def ease(t,x,y):return mix(t,(x,0),(y,1))
def path(t,*keys):
    return tuple(mix(t,*[(s,p[i]) for s,p in keys]) for i in range(2))
def knee(p,q,L,sign=1):
    x,y=blend(p,q,.5)
    dx,dy=q[0]-p[0],q[1]-p[1]
    r=max(1,hypot(dx,dy))
    h=sign*sqrt(max(0,L*L-r*r/4))
    return x+h*dy/r,y-h*dx/r
def leg(p,q,sign,col,shoe,t,near):
    k=(p[0]+knee_x(t,near),p[1]+max(66,92-abs(knee_x(t,near))*.28))
    tube([p,k,q],col,43)
    stroke([(k[0]-9,k[1]+2),(q[0]-9,q[1])],'#394371',5)
    x,y=q
    s="R" if near else "L"
    p=straight(t)
    pitch=max(-.45,min(.45,(p[s+"ankle"][2]-p[s+"toe"][2]-.05)*4))*min(1,(626-y)/12)
    tube([(x-sign*13,y+9-12*pitch),(x+sign*29,y+9+26*pitch)],shoe,31)
    stroke([(x-sign*23,y+19-20*pitch),(x+sign*39,y+19+35*pitch)],'#e2d8e1',6)
def fingers(w,ang,scale=.6):
    a.hand(w,ang,k=scale,curl=.53)
def head(x,y,face,girl,blink,smile,down,acting=None,brow=0,*,speech=None):
    # face = -2 back, -1 profile, 0 frontal, +1 opposite profile
    hair='#542936' if girl else '#583328'
    if face<=-1.73:
        oval((x,y),113,106,hair,5)
        for dx in [-60,-32,39,65]:stroke([(x+dx,y-63),(x+dx*.82,y+26)],'#713e43',3)
        return
    side=1 if face>=0 else -1
    r=min(1,abs(face))
    oval((x,y),112,102,skin,5)
    def pt(u,v):return x+side*u,y+v
    poly([pt(u,v) for u,v in [(-104,33+22*r),(-115,-24),(-124,-31),(-102,-45),(-87,-76),(-42,-97),(-53,-105),(15,-103),(36,-111),(31,-103),(71,-90),(96,-62),(106,-36),(72+17*r,-53),(55+22*r,-37),(24+26*r,-31),(-36+41*r,-30),(-70+28*r,-9),(-91+15*r,20+21*r)]],hair)
    for i in range(3):stroke([pt(-43+10*i+23*r,-84),pt(-62+10*i+28*r,-49)],'#844d45',3)
    if face < -1:
        # Back hair progressively reveals the far cheek on a turn.
        u=ease(-face,1,1.73)
        edge=112-198*u
        import math
        limit=math.acos(edge/112)
        arc=[(x+112*cos(limit*i/24),y+102*sin(limit*i/24)) for i in range(-24,25)]
        h=102*sin(limit)
        arc += [(x+edge+20*sin(pi*j/16)*sin(limit), y+h*(1-j/8)) for j in range(1,16)]
        poly(arc,'#542936',3)
        if u>.86:return
    gaze=r
    if acting is not None:
        gaze=mix(acting,(0,0),(.62,0),(.83,-.62),(1.32,-.62),(1.53,1),(2.46,.65))
        brow+=mix(acting,(0,0),(.45,5),(.86,1),(1.24,6),(1.9,0))
    for j in (-1,1):
        w=16 if j<0 else 16*(1-.3*r)*(1-ease(r,.59,.814))
        u=72*r+j*37*(1-.61*r*r)+max(0,-face-1)*46
        if j>0:u=min(u,96-1.25*w)
        fx.eye(*pt(u,18+down*8),w,blink,gaze*side,brow+4*smile,
               side*j*(3+.58*brow),brow/12)
    if face < -1.49:return
    if speech is not None:
        clock,track=speech
        fx.mouth(clock,x,y+down*7,side*r,track)
    elif acting is None:
        fx.draw(smile,[(0,'rest'),(1,'grin')],*pt(63*r,51+down*7),r)
def table():
    for x in [610,768]:
        poly([(x-11,512),(x+11,512),(x+8,649),(x-8,649)],'#693925')
    poly([(591,487),(785,487),(812,519),(565,519)],'#d39155')
    poly([(565,519),(812,519),(812,541),(565,541)],'#87452d')
    stroke([(577,524),(802,524)],'#be7441',3)
def envelope(p):
    x,y=p
    poly([(x-65,y-41),(x+65,y-41),(x+65,y+41),(x-65,y+41)],'#fedb90')
    stroke([(x-63,y+37),(x,y-10),(x+63,y+37)],'#b4704b',2)
    poly([(x-64,y-39),(x+64,y-39),(x,y+8)],'#fff1bd',3)
    oval((x,y+5),13,13,'#b22e37',2)
    stroke([(x-6,y+2),(x,y+8),(x+6,y+2)],'#ffb5a2',3)
def grip(p,side,u):
    a.paper_grip(p,side,u)
def blink_at(t,*events):
    return max(mix(t,(v-.09,0),(v,1),(v+.04,1),(v+.16,0)) for v in events)
def bezier(points):
    result=[points[0]]
    for i in range(1,len(points),3):
        p=result[-1];q,r,s=points[i:i+3]
        for j in range(1,15):
            u=j/14
            result.append(blend(blend(blend(p,q,u),blend(q,r,u),u),blend(blend(q,r,u),blend(r,s,u),u),u))
    return result

def sister_head(x,y,t,turn,nod,*,custom_eye=False):
    # The ponytail trails the rotation. The band follows the scalp.
    hair='#522537'
    def xy(u,v):return (x+u,y+v)
    oval((x,y),112,104,hair,5)
    view=turn
    if view>.003:
        edge=-110+169*view
        # Reveal the cheek from behind the hair as the head turns.
        from math import acos
        angle=acos(-edge/110)
        pts=[xy(-109*cos(angle*i/38),max(-19-33*view,101*sin(angle*i/38))) for i in range(-38,39)]
        h=101*sin(angle)
        pts+=[xy(edge+12*view*sin(pi*j/20),max(-19-33*view,h*(1-j/10))) for j in range(1,20)]
        poly(pts,skin,3)
    # swept fringe
    if view>.003:
        # Slide the fringe in with the cheek instead of switching on a full cap.
        def curve(*pts):
            return bezier([xy(-109+(u+109)*view,v*(.32+.68*view)-12*(1-view)) for u,v in pts])
        cap=curve((-109,-17),(-101,-111),(-2,-125),(58,-87),(97,-65),(112,-24),(91,10),(47,14),(0,-9),(-58,-56),(-72,-31),(-92,-20),(-109,-17))
        poly(cap,hair,max(1,4*view))
        stroke(curve((-42,-82),(-6,-76),(32,-29),(79,-26)),'#814251',max(1,4*view))
        stroke(curve((-15,-87),(11,-78),(42,-44),(62,-44)),'#814251',max(1,3*view))
    if view>.29 and not custom_eye:
        v=ease(view,.29,.96)
        b=x-92+34*v
        down=ease(t,5,5.74)-.67*ease(t,7.9,8.4)
        smile=ease(t,7.23,7.88)
        lift=ease(t,4.76,5.06)-ease(t,5.24,5.64)
        fx.eye(b,y+17+down*10,15*v,max(1-ease(v,.14,.68),blink_at(t,3.49,5.03,7.74)),-.6,5*lift+4*smile,
               -6+5*smile,lift,-1)
        if v>.09:
            fx.draw(t,[(3,'ask'),(5.1,'wow'),(5.62,'ask'),(7.18,'M'),(7.92,'grin')],
                    x-59-16*(1-v),y+53+nod,-.9,scale=v)
    bx=-9+112*turn
    sway=29*(turn-ease(t,3.49,4.02))+step_arm(t-.06,True)*.42+3*sin(4*t)+nod*.6
    def P(u,v):return xy(bx+u+sway*(v+30)/150,v)
    tail=bezier([P(3,-45),P(61,-82),P(91,-23),P(82,31),P(77,73),P(93,91),P(107,98),P(45,117),P(19,78),P(22,27),P(24,-1),P(14,-18),P(3,-22),P(-6,-28),P(-4,-41),P(3,-45)])
    poly(tail,hair,4)
    stroke(bezier([P(21,-36),P(76,-38),P(41,57),P(70,78)]),'#814251',5)
    stroke(bezier([P(32,-44),P(85,-44),P(59,28),P(70,45)]),'#713446',3)
    tube([P(-2,-48),P(8,-20)],'#ed9953',13,3)

def receive_pose(t,sh,target):
    from math import acos,degrees
    length=87
    theta,beta=girl_arm(t,True)
    # Rotate into the low-elbow solution without collapsing the wrist onto the shoulder.
    dx,dy=target[0]-sh[0],target[1]-sh[1]
    axis=degrees(atan2(dx,dy))
    bend=degrees(acos(min(1,hypot(dx,dy)/(2*length))))
    theta+=(axis+bend-theta)*ease(t,5.43,5.96)
    beta+=(axis-bend-beta)*ease(t,5.19,5.88)
    e=advance(sh,length,theta)
    return e,advance(e,length,beta),beta

def coat_arm(sh,e,w,col):
    # One continuous sleeve outline with a single cuff normal to the forearm.
    b=blend(e,w,.56)
    tube([e,w],skin,28,3)
    tube([sh,e,b],col,43,4)
    stroke([(sh[0]+8,sh[1]),(e[0]+8,e[1])],"#bc4867" if col=="#ac3556" else "#96304c",6)
    dx,dy=(w[0]-e[0])/87,(w[1]-e[1])/87
    def corner(u,v):return b[0]+dy*u+dx*v,b[1]-dx*u+dy*v
    poly([corner(-26,-4),corner(26,-4),corner(26,12),corner(-26,12)],col,3)
    stroke([corner(-23,5),corner(23,5)],'#7e2445',2)

def sister(t,target):
    x,floor,z,turn=approach(t)
    # Draw the pose in body space. Project foot contacts back from world space.
    canvas=a.d._image
    layer=Image.new('RGBA',(1160,1180))
    a.d=ImageDraw.Draw(layer)
    ox,oy=330,550
    def local(p):return ox+(p[0]-x)/z,oy+(p[1]-floor)/z
    steps=[shoe_path(t,j) for j in (False,True)]
    rise=(base(turning(t),2)-1.077)*178*ease(t,3.36,3.65)*(1-ease(t,5,5.27))
    reach=ease(t,5.26,5.94)-ease(t,6.38,7.21)
    nod=ease(t,7.36,7.78)-ease(t,7.78,8.18)
    by=oy-345-rise+3*reach+1.3*sin(3*t)
    bx=ox-9*reach
    # Far arm first, including fingers. Both legs and the whole coat occlude it.
    far=(bx-57+51*turn,by+49)
    angle,distal=girl_arm(t,False)
    elbow=advance(far,87,angle)
    wrist=advance(elbow,87,distal)
    coat_arm(far,elbow,wrist,'#842947')
    fingers(wrist,pi+.14,.50)
    for j,(fx,fy,lift) in enumerate(steps):
        sign=2*j-1
        hip=(ox+sign*(28-12*turn),by+150)
        ax,ay=local((fx,fy))
        ay-=lift+23
        ankle=(ax,ay)
        k=knee(hip,ankle,86,-1)
        k=blend(blend(hip,ankle,.5),k,turn*.45)
        k=blend(k,(hip[0]+knee_x(t,j,True),k[1]),turn*.80*(1-ease(t,5.02,5.21)))
        tube([hip,k,ankle],'#363353' if j else '#292743',42,3)
        toe=ax-31*turn
        tube([(ax+10,ay+7),(toe,ay+7-4*lift/27)],'#72283e' if j else '#50223d',26,3)
        stroke([(ax+19,ay+17),(toe-8,ay+17-4*lift/27)],'#e6c6bf',5)
    w=68-19*turn
    red='#ac3556'
    poly([(bx-w+10,by),(bx+w-10,by),(ox+w,by+156),
          (ox-w-5*turn,by+156),(bx-w-4*turn,by+75)],red)
    stroke([(ox-w,by+145),(ox+w-4,by+145)],'#792341',5)
    if turn>.45:
        stroke([(bx-w+14,by+19),(bx-w+4,by+135)],'#db6d78',4)
    sh=(bx+56-50*turn+5*turn*(1-ease(t,5.02,5.22)),by+49)
    e,wr,beta=receive_pose(t,sh,local(target))
    coat_arm(sh,e,wr,red)
    if t<5.88:
        # Keep the hand close to the forearm direction; fingers curl around the edge.
        rot=min(1.58,-beta*pi/180)*.72+.28*1.58*ease(t,5.46,5.88)
        a.hand(wr,pi+rot,k=.51,side=-1,curl=.6-.32*ease(t,5.31,5.69)+.62*ease(t,5.69,5.92))
    else:a.paper_grip(wr,1,ease(t,5.76,5.96),front=False)
    yaw=ease(t,3.27,3.90)
    sister_head(bx-10*yaw-4*turn,by-73+9*nod+4*sin(pi*yaw),t,yaw,nod*6)
    a.d=ImageDraw.Draw(canvas)
    sprite=layer.resize((round(1160*z),round(1180*z)),Image.Resampling.LANCZOS)
    canvas.alpha_composite(sprite,(round(2*(x-z*ox)),round(2*(floor-z*oy))))
    return x+z*(wr[0]-ox),floor+z*(wr[1]-oy)

def chest_pose(t):
    x,feet,bob,_=walk(t)
    lean=ease(t,2.64,3.30)-ease(t,3.48,4.14)
    pitch=.16*lean+(-straight(t)["neck"][1]+base(straight(t),1)-.045)*.6*(1-ease(t,2.41,2.64))
    # The hips remain over the planted feet. Local coordinates start at the collar.
    waist=(x,454-bob+10*lean+1.6*sin(4*t))
    def local(u,v):
        return (waist[0]+u*cos(pitch)-(v-153)*sin(pitch),
                waist[1]+u*sin(pitch)+(v-153)*cos(pitch))
    return local,lean

def hoodie(local,col):
    poly([local(u,v) for u,v in [(-57,0),(57,0),(70,153),(-70,153)]],col)
    stroke([local(-64,142),local(64,142)],ink,3)
    for j in [-1,1]:tube([local(20+j*13,7),local(20+j*13,64)],'#ffdfaa',3,1.5)
    stroke([local(-26,128),local(-10,106),local(32,106),local(49,128)],ink,3)

def brother_arm(t,near,local,target):
    from math import acos,degrees
    sh=local(-19,44) if near else local(14,44)
    e,w,beta,_=walking_arm(t,1 if near else -1,sh)
    alpha=degrees(atan2(e[0]-sh[0],e[1]-sh[1]))
    settle=ease(t,2.36,2.73)
    alpha+=( (-7 if near else -4)-alpha)*settle
    beta+=( (10 if near else 4)-beta)*settle
    if not near:
        alpha+=10*settle
        beta+=2*settle
    if near:
        dx,dy=target[0]-sh[0],target[1]-sh[1]
        axis=degrees(atan2(dx,dy))
        flex=degrees(acos(min(1,hypot(dx,dy)/172)))
        # Lead the reach with elbow flexion. Withdraw wrist before lowering it.
        keep=ease(t,2.71,3.32)-ease(t,6.28,6.95)
        fold=ease(t,2.61,3.31)-ease(t,6.43,7.12)
        alpha+=(axis-flex-alpha)*keep
        beta+=(axis+flex-beta)*fold
        # Lift the palm clear of the table before extending the elbow.
        lift=ease(t,2.65,3.02)-ease(t,3.02,3.32)
        alpha-=25*lift
        beta+=38*lift
    e=advance(sh,86,alpha)
    return sh,e,advance(e,86,beta),beta

def blue_sleeve(sh,e,w,col):
    # Sleeve seam follows the forearm; the shoulder cap never travels along the jacket.
    b=blend(e,w,.53)
    tube([e,w],skin,29,3)
    tube([sh,e,b],col,48,4)
    dx,dy=(w[0]-e[0])/86,(w[1]-e[1])/86
    def corner(u,v):return b[0]+dy*u+dx*v,b[1]-dx*u+dy*v
    poly([corner(-27,-5),corner(27,-5),corner(27,13),corner(-27,13)],col,3)
    stroke([corner(-24,6),corner(24,6)],'#1448ae',2)

def scene(t):
    x,feet,_,_=walk(t)
    local,lean=chest_pose(t)
    blue='#175cd6'
    p=path(t,(0,(688,459)),(3.36,(688,459)),(4.12,(697,380)),(4.47,(697,384)),(5.35,(728,367)),(6.32,(728,367)),(7.24,(750,397)),(7.78,(750,402)),(8.3,(750,398)))
    l,r=(p[0]-63,p[1]+10),(p[0]+63,p[1]+10)
    sh,e,w,beta=brother_arm(t,False,local,l)
    blue_sleeve(sh,e,w,'#174bb0')
    fingers(w,pi-beta*pi/180*.72)
    for j in [1,0]:
        leg(local((j-.5)*26,159),feet[j],1,'#222e57','#262245',t,j==0)
    hoodie(local,blue)
    hx,hy=local(8,-76)
    head(hx,hy+6*lean,.88-.065*ease(t,2.5,3)+.055*ease(t,4.1,4.8),False,blink_at(t,2.54,6.77),ease(t,7.5,8.13),lean)
    wr=sister(t,r)
    table()
    sh,e,wl,beta=brother_arm(t,True,local,l)
    blue_sleeve(sh,e,wl,blue)
    gl=ease(t,3.16,3.32)-ease(t,6.28,6.46)
    if gl<.5:
        angle=pi-min(1.55,beta*pi/180*.88+.42*(ease(t,2.76,3.12)-ease(t,3.35,3.65)))
        a.hand(wl,angle,k=.56,curl=.54-.32*ease(t,2.72,3.15)+.45*gl)
    else:a.paper_grip(wl,-1,gl,front=False)
    envelope(p)
    if gl>=.5:grip(wl,-1,gl)
    if t>=5.88:grip(wr,1,ease(t,5.76,5.96))

def render(target):
    rng=random.Random(9)
    rain=[(rng.uniform(700,1022),rng.uniform(0,310),rng.uniform(110,330)) for _ in range(106)]
    bg=Image.open(ROOT/'examples/night.png').convert('RGB').filter(ImageFilter.GaussianBlur(1.6))
    proc=subprocess.Popen(['ffmpeg','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r','25','-i','-','-c:v','libx264','-crf','16','-pix_fmt','yuv420p','-n',target],stdin=subprocess.PIPE)
    for i in range(225):
        t=i/25
        frame=bg.copy()
        d=ImageDraw.Draw(frame,'RGBA')
        for x,y,v in rain:
            yy=98+(y+t*v)%307
            xx=x-(yy-98)*.028
            if 167<yy<186 or 848<xx<870:continue
            d.line((xx,yy,xx-1,yy+v/25),(201,227,255,82),2)
        x,feet,_,_=walk(t)
        gx,gy,z,_=approach(t)
        d.ellipse((gx-98*z,gy-14,gx+98*z,gy+8),(14,6,29,83))
        for j in [0,1]:
            px,py,h=shoe_path(t,j)
            d.ellipse((px-38,py-9,px+25,py+3),(12,8,28,int(85-2*h)))
        for pos in [x,689]:
            d.ellipse((pos-122,630,pos+122,666),(14,6,29,91))
        for px,py in feet:
            d.ellipse((px-44,642,px+53,657),(12,8,28,int(95-(626-py)*2)))
        layer=Image.new('RGBA',(2560,1440))
        a.d=ImageDraw.Draw(layer)
        scene(t)
        layer=layer.resize(frame.size,Image.Resampling.LANCZOS)
        alpha=layer.getchannel('A')
        rim=ImageChops.subtract(alpha,alpha.filter(ImageFilter.GaussianBlur(14)))
        layer.paste((48,18,100,255),(0,0,1280,720),rim.point(lambda v:.74*v))
        frame.paste((26,12,38),(12,5,1292,725),alpha.filter(ImageFilter.GaussianBlur(13)).point(lambda v:v*.39))
        frame.paste(layer,(0,0),layer)

        if i>=174:frame=frame.crop((436,68,1236,518)).resize(frame.size,Image.Resampling.LANCZOS)
        proc.stdin.write(frame.tobytes())
    proc.stdin.close()
    if proc.wait():raise RuntimeError('ffmpeg failed')
if __name__=='__main__':render(sys.argv[1])
