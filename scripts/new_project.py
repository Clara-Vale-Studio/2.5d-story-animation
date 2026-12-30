"""Copy editable files into a new working directory, never over an existing one."""
from pathlib import Path
import argparse, shutil
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('directory',type=Path)
out=p.parse_args().directory.resolve()
root=Path(__file__).resolve().parents[1]
if any(d in out.parents for d in (root/'scripts',root/'assets',root/'examples')):
    p.error('Choose a project directory outside the copied folders.')
out.mkdir(parents=True,exist_ok=False)
for d in ('scripts','assets','examples'):
    shutil.copytree(root/d,out/d,ignore=shutil.ignore_patterns('__pycache__','*.blend1'))
for name in ('lines.json','cues.json','requirements.txt','requirements-voice.txt','LICENSE','NOTICE'):
    shutil.copy2(root/name,out)
print(out)
