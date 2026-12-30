"""Reproduce the letter shot or just check the soundtrack in a fresh folder."""
import argparse
from pathlib import Path
import json, shutil, subprocess, sys
ROOT = Path(__file__).resolve().parents[1]
p = argparse.ArgumentParser(description=__doc__)
p.add_argument('output', type=Path)
p.add_argument('--audio-only', action='store_true')
args = p.parse_args()
out = args.output.resolve()
for tool in ('ffmpeg', 'ffprobe'):
    if not shutil.which(tool):
        p.error('Missing ' + tool)
out.mkdir(parents=True, exist_ok=False)
def script(name, *args):
    subprocess.run([sys.executable,'-B',ROOT/'scripts'/name,*args],check=True)
script('mix.py',ROOT/'cues.json',out)
if args.audio_only:
    print(out/'mix.wav')
    sys.exit()
script('check.py')
script('letter.py',out/'silent.mp4')
video = out/'letter.mp4'
subprocess.run(['ffmpeg','-v','error','-n','-i',out/'silent.mp4','-i',out/'mix.wav',
                '-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',video],check=True)
streams = json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',video]))['streams']
v,a = streams
if (v['width'],v['height'],v['nb_frames'],a['channels']) != (1280,720,'225',2) or any(abs(float(s['duration'])-9)>.04 for s in streams):
    sys.exit('Unexpected dimensions, frame count or duration')
print(video)
