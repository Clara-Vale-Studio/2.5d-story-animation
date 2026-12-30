"""Re-export the saved FK action without running embedded UI scripts."""
from pathlib import Path
import bpy as b,json,sys
sc=b.data.scenes['01 | Story - FK']
b.context.window.scene=sc
rig=b.data.objects['Story | Rigify']
pb=rig.pose.bones
def sample():
    p={}
    for tag,j in [('L','.L'),('R','.R')]:
        for k,name in [('hip','thigh'),('knee','shin'),('ankle','foot'),('shoulder','upper_arm'),('elbow','forearm'),('wrist','hand')]:
            p[tag+k]=list(rig.matrix_world@pb[name+'_fk'+j].head)
        p[tag+'toe']=list(rig.matrix_world@pb['foot_fk'+j].tail)
    p['neck']=list(rig.matrix_world@pb['head'].head)
    return p
markers=sorted((m.frame,m.name) for m in sc.timeline_markers if m.name.startswith('16_'))
result={}
for (start,name),(stop,_) in zip(markers,markers[1:]+[(sc.frame_end+1,'')]):
    seq=[]
    for i in range(start,stop):
        sc.frame_set(i)
        seq.append(sample())
    result[name]=seq
out=Path(sys.argv[sys.argv.index('--')+1])
out.write_text(json.dumps(result))
