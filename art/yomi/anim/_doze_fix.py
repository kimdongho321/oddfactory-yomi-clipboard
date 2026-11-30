"""졸기 장면 다리 고정(사용자 지시 2026-11-30): doze_k1을 기준으로, 다리·발·무릎·엉덩이·치마·무릎 감싼 손은 그대로 두고
고개·눈·입·상체 기울기만 각 장면(raw/doze_XX)처럼 바꿔 다시 그린다 → raw_dozefix/doze_XX.png (원본 raw/는 그대로)"""
import os, subprocess, sys
D = os.path.dirname(os.path.abspath(__file__)); RAW = os.path.join(D, 'raw')
EXE = os.path.expanduser(r'~\.claude\skills\sprite-gen\.venv\Scripts\sprite-gen.exe')
OUT = os.path.join(D, 'raw_dozefix'); os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, D)
from gen import COMMON
BASE = os.path.join(RAW, 'doze_k1.png.raw.png')
NAMES = ['doze_m12', 'doze_k2', 'doze_m23', 'doze_k3', 'doze_m31']
PROMPT = COMMON + ("Edit the FIRST image (she sits hugging her knees, dozing). Keep the LOWER BODY EXACTLY identical to the first image, pixel for pixel: the same legs, knees, socks, sandals and feet in the same place, "
                   "the same bottom on the ground, the same skirt and coat hem, the same hands around the knees, the same braids on the ground, the same staff, the same size and position on the canvas. "
                   "Change ONLY her head and upper body to match the SECOND image: the head tilt / nod, the eyes and mouth, and the slight lean of the chest and shoulders that goes with it (the moon ring moves with her head). "
                   "Same colors and pixel style. No ground, no shadow, no effects.")
jobs = [n for n in NAMES if not os.path.exists(os.path.join(OUT, n + '.png'))]
ps = []
for n in jobs:
    out = os.path.join(OUT, n + '.png')
    cmd = [EXE, 'gen', '--provider', 'codex', '--ref', BASE, '--ref', os.path.join(RAW, n + '.png.raw.png'), '--prompt', PROMPT,
           '--transparent', '--chroma-key', 'green', '--decontam', 'auto', '--out', out, '--report', out[:-4] + '.json']
    ps.append((n, subprocess.Popen(cmd, stdout=open(out[:-4] + '.log', 'w', encoding='utf-8'), stderr=subprocess.STDOUT)))
for n, p in ps:
    p.wait(); print(n, 'exit', p.returncode, flush=True)
print('left', [n for n in NAMES if not os.path.exists(os.path.join(OUT, n + '.png'))])
