"""python3 mix.py cues.json out_dir. Prefer local assets next to the cue file."""
from foley import R,A,write,np
from pathlib import Path
import sys,json,subprocess
cue=Path(sys.argv[1]);folder=Path(sys.argv[2])
folder.mkdir(exist_ok=True,parents=True)
spec=json.loads(cue.read_text())
N=round(spec['seconds']*R)
tracks={k:np.zeros((N,2)) for k in ('voice','fx','atmos')}
for bus,name,t,db,pan in spec['cues']:
    if bus not in tracks or not -1 <= pan <= 1 or Path(name).name != name:
        raise ValueError(f'Invalid cue {bus} {name} {pan}')
    src=cue.parent/'assets'/(name+'.wav')
    if not src.exists():src=A/src.name
    if not src.is_file():raise FileNotFoundError(src)
    raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(src),'-ar',str(R),'-ac','2','-f','f32le','-'])
    x=np.frombuffer(raw,dtype='<f4').reshape(-1,2)
    start=round(t*R)
    if not 0<=start<N:raise ValueError(name)
    if bus=='atmos' and len(x)<N-start and name in ('room','window-rain'):
        x=np.tile(x,(1+N//len(x),1))
    if bus=='voice' and len(x)>N-start:raise ValueError('Truncated line '+name)
    x=x[:N-start]
    y=x*10**(db/20)/max(1e-6,np.mean(x**2)**.5)*np.sqrt([1-pan,1+pan])
    tracks[bus][start:start+len(y)]+=y
    if bus!='atmos':
        for delay,gain in [(.032,.071),(.063,.042),(.092,.028)]:
            s=start+round(delay*R)
            if s<N:tracks[bus][s:s+len(y)]+=gain*y[:N-s,::-1]
v=tracks['voice']
env=np.max(abs(v),axis=1)
# 20 ms RMS control blocks, short attack and slower release
step=R//50
level=0
for i in range(0,N,step):
    peak=min(1,np.sqrt(np.mean(env[i:i+step]**2))*17)
    nxt=max(peak,level*.92)
    tracks['atmos'][i:i+step]*=1-.44*np.linspace(level,nxt,len(env[i:i+step]))[:,None]
    level=nxt
for k,x in tracks.items():
    x[-9600:]*=np.linspace(1,0,len(x[-9600:]))[:,None]
    x[:1440]*=np.linspace(0,1,len(x[:1440]))[:,None]
    write(folder/(k+'.wav'),x)
master=sum(tracks.values())
write(folder/'mix.wav',.9*np.tanh(master*1.45))
