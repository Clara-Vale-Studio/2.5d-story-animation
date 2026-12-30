import bpy as b, json, math,sys
from mathutils import Vector,Matrix
from pathlib import Path
root=Path(__file__).resolve().parents[1]
b.ops.wm.read_factory_settings(use_empty=True)
win=b.context.window
data={}
for i,n in enumerate(['16_17','16_18','16_15']):
    if i:win.scene=b.data.scenes.new(n)
    sc=win.scene
    sc.name=n
    sc.render.fps=25
    with open(root/'assets'/(n+'.bvh')) as f: count=int(next(line for line in f if line.startswith('Frames:')).split()[1])
    b.ops.import_anim.bvh(filepath=str(root/'assets'/(n+'.bvh')),global_scale=.0564444,use_fps_scale=True,rotate_mode='QUATERNION',axis_forward='-Z',axis_up='Y')
    ob=b.context.object
    sc.frame_end=round((count-1)*25/120)+1
    seq=[]
    for f in range(1,sc.frame_end+1):
        sc.frame_set(f)
        pose={p.name:list(ob.matrix_world@p.head) for p in ob.pose.bones}
        seq.append(pose)
    data[n]=seq
# Use the native Rigify FK controllers; source armatures are reference scenes.
b.ops.preferences.addon_enable(module='rigify')
sc=b.data.scenes.new("01 | Story - FK")
win.scene=sc
sc.render.fps=25
b.ops.object.armature_basic_human_metarig_add()
meta=b.context.object
b.ops.pose.rigify_generate()
rig=b.context.object
rig.name='Story | Rigify'
meta.hide_set(True)
pb=rig.pose.bones
for s in ('.L','.R'):
    for n in ('upper_arm_parent','thigh_parent'):pb[n+s]['IK_FK']=1.
def update():b.context.view_layer.update()
update()
rest={p.name:p.matrix.copy() for p in pb}
last={}
def rotate(name,q,i):
    bone=pb[name]
    bone.rotation_mode='QUATERNION'
    m=q.to_matrix().to_4x4()
    m.translation=bone.head.copy()
    bone.matrix=m
    if name in last and last[name].dot(bone.rotation_quaternion)<0:bone.rotation_quaternion.negate()
    last[name]=bone.rotation_quaternion.copy()
    bone.location=(0,0,0)
    bone.scale=(1,1,1)
    bone.keyframe_insert('rotation_quaternion',frame=i,group=name)
def yaw(v):return math.atan2(v.y,v.x)
def zrot(v):return Matrix.Rotation(v,3,'Z').to_quaternion()
# Body-space lengths are set by Rigify. Retain measured limb axes/foot pitch.
def aim(name,d,angle,i):
    q=zrot(angle)@rest[name].to_quaternion()
    rotate(name,(q@Vector((0,1,0))).rotation_difference(d.normalized())@q,i)
def sample():
    p={}
    for tag,j in [('L','.L'),('R','.R')]:
        for k,name in [('hip','thigh'),('knee','shin'),('ankle','foot'),('shoulder','upper_arm'),('elbow','forearm'),('wrist','hand')]:
            p[tag+k]=list(pb[name+'_fk'+j].head)
        p[tag+'toe']=list(pb['foot_fk'+j].tail)
    p['neck']=list(pb['head'].head)
    return p
clips={};frame=1
for n,seq in data.items():
    sc.timeline_markers.new(n,frame=frame)
    clips[n]=[]
    for raw in seq:
        p={k:Vector(v) for k,v in raw.items()}
        hip=(p['LeftUpLeg']+p['RightUpLeg'])/2
        angle=yaw(p['LeftUpLeg']-p['RightUpLeg'])
        chest=yaw(p['LeftArm']-p['RightArm'])
        torso=pb['torso']
        torso.rotation_mode='QUATERNION'
        m=Matrix.Rotation(angle,4,'Z')@rest['torso']
        offset=Vector((0,.0124,1.072))
        m.translation=hip*1.20+Vector((0,0,.012))+zrot(angle)@(rest['torso'].translation-offset)
        torso.matrix=m
        if 'torso' in last and last['torso'].dot(torso.rotation_quaternion)<0:torso.rotation_quaternion.negate()
        last['torso']=torso.rotation_quaternion.copy()
        for prop in ('location','rotation_quaternion'):torso.keyframe_insert(prop,frame=frame,group='torso')
        update()
        rotate('chest',zrot(chest)@rest['chest'].to_quaternion(),frame)
        update()
        for ctrl,start,end in [('upper_arm','Arm','ForeArm'),('forearm','ForeArm','Hand'),('hand','Hand','HandIndex1'),('thigh','UpLeg','Leg'),('shin','Leg','Foot'),('foot','Foot','ToeBase')]:
            for side in ['Left','Right']:
                aim(ctrl+'_fk.'+side[0],p[side+end]-p[side+start],chest if ctrl in ('upper_arm','forearm','hand') else angle,frame)
            update()
        clips[n].append(sample())
        frame+=1
sc.frame_end=frame-1
sc.frame_set(1)
# Check actual animation on replay at every frame rather than exporting the input.
frame=1
for n,seq in clips.items():
    for i in range(len(seq)):
        sc.frame_set(frame)
        seq[i]=sample()
        frame+=1
    print('CLIP',n,len(seq),seq[0]['Lankle'],seq[-1]['Lankle'])
(root/'assets'/'tracks.json').write_text(json.dumps(clips))
rig.animation_data.action.name='Story | CMU 16_17, 16_18, 16_15'
sc.frame_set(63)
rig.show_in_front=False
for area in win.screen.areas:
    if area.type=='VIEW_3D':
        rv=area.spaces.active.region_3d
        rv.view_distance=5.9
        rv.view_location=Vector((0,0,1))
b.ops.wm.save_as_mainfile(filepath=str(root/'examples'/'Story-Rig.blend'))
