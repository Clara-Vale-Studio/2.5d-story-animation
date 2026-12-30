"""Optional local MLX speech. Example WAVs already ship with the project."""
import argparse, json, re, os, subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
import mlx.core as mx
from mlx_audio.tts.utils import load_model
import numpy as np
from scipy.io import wavfile

p = argparse.ArgumentParser(description=__doc__)
p.add_argument('lines', type=Path)
p.add_argument('out', type=Path)
p.add_argument('--reference', type=Path, help='A voice sample you have permission to use')
p.add_argument('--tempo', type=float, default=1.08)
args = p.parse_args()
if not 0.75 <= args.tempo <= 1.5:
    p.error('Choose a tempo from 0.75 to 1.5')
args.out.mkdir(exist_ok=True, parents=True)
model = load_model(os.environ.get('STORY_MODEL','mlx-community/Qwen3-TTS-12Hz-1.7B-Base-bf16'))
for name, lang, text in json.loads(args.lines.read_text(encoding='utf-8')):
    if not re.fullmatch(r'[A-Za-z0-9_-]+', name):
        p.error('Use simple line IDs')
    target = args.out / (name + '.wav')
    if target.exists():
        raise FileExistsError(target)
    mx.random.seed(73)
    pieces = [v.audio.reshape(-1) for v in model.generate(
        text=text, lang_code=lang, temperature=.65, max_tokens=380,
        ref_audio=str(args.reference) if args.reference else None)]
    audio = np.array(mx.concatenate(pieces))
    with TemporaryDirectory() as td:
        raw = Path(td) / 'take.wav'
        wavfile.write(raw, model.sample_rate, (np.clip(audio,-1,1)*32766).astype('<i2'))
        subprocess.run(['ffmpeg','-v','error','-n','-i',str(raw),'-af',f'atempo={args.tempo}',str(target)], check=True)
    rate, data = wavfile.read(target)
    print(name, round(len(data)/rate,3), flush=True)
