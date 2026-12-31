"""Run after editing tracks or shot timing; contacts apply specifically to letter.py."""
from mocap import data,walk,shoe_path
from math import dist
from letter import a,Image,ImageDraw,scene,receive_pose
import letter
for name,seq in data.items():
    for side in 'LR':
        for j,k in [('hip','knee'),('knee','ankle'),('shoulder','elbow'),('elbow','wrist')]:
            length=[dist(p[side+j],p[side+k]) for p in seq]
            assert max(length)-min(length)<.001,(name,side,j,k)
    print(name,len(seq),'FK frames')
for i,j,k in [(0,14,25),(1,24,35),(0,35,45),(1,45,55),(0,55,65)]:
    assert len({walk(t/25)[1][i] for t in range(j,k+1)})==1
for side in [0,1]:
    positions=[shoe_path(t/25,side) for t in range(132,225)]
    assert all(dist(q,positions[0])<.001 for q in positions)
errors=[]
def check(t,sh,target):
    e,w,b=receive_pose(t,sh,target)
    assert abs(dist(sh,e)-87)<1e-5 and abs(dist(e,w)-87)<1e-5
    if t>=5.96:errors.append(dist(w,target))
    return e,w,b
letter.receive_pose=check
giver=letter.brother_arm
contacts=[]
def verify_giver(t,near,local,target):
    sh,e,w,b=giver(t,near,local,target)
    assert dist(sh,local(-19 if near else 14,44))<1e-5
    assert abs(dist(sh,e)-86)<1e-5 and abs(dist(e,w)-86)<1e-5
    if near and 3.32<=t<=6.28:contacts.append(dist(w,target))
    return sh,e,w,b
letter.brother_arm=verify_giver
for i in range(225):
    a.d=ImageDraw.Draw(Image.new('RGBA',(2560,1440)))
    scene(i/25)
assert len(errors)==76 and max(errors)<.001
print('Stances and receiving wrist verified',max(errors))

assert len(contacts)==75 and max(contacts)<.001
print("Both shoulder pivots, arm lengths and 75 giver contact frames verified.")

# Exercise controls that the narrated handoff doesn't use.
import expression as fx
from math import pi
for i in range(51):
    t=i/50
    layer=Image.new('RGBA',(1100,700))
    a.d=ImageDraw.Draw(layer)
    a.hand((110,200),turn=2*t-1,curl=t,point=1-t,close=i%2==0)
    def handle(u,v):
        return 180+u,180+v
    joints=a.lever_grip(handle,0,[t]*3)
    assert len(joints)==3
    if i==50:assert all(root[1]<180<tip[1] for root,mid,tip in joints)
    letter.head(350,170,t,False,letter.blink_at(t,.65),0,0,speech=(t,fx.CALL))
    assert layer.getbbox()
print('Hand controls, lever contact, blink and speech render passed.')
