"""(사용자 지적 2026-11-30) 네발(pk_33) → 무릎 꿇기(ks_35)가 바로 넘어가 부자연스러움 → 중간 장면 pn_a(네발에서 엉덩이를 뒤로 빼며 앉기 시작), pn_b(거의 앉음)"""
import os, subprocess, sys
D = os.path.dirname(os.path.abspath(__file__))
EXE = os.path.expanduser(r'~\.claude\skills\sprite-gen\.venv\Scripts\sprite-gen.exe')
OUT = os.path.join(D, 'raw_pfstyle')
sys.path.insert(0, D)
from gen import COMMON
BASE = (COMMON + "The FIRST image is her pose on all fours; the SECOND image is the next pose, sitting back on her heels and reaching for the staff on the ground. "
        "Keep the same head size and face, short stubby arms and legs, outfit, moon ring (never mirrored), the staff lying flat on the ground in the same place as in both images, colors and pixel style. "
        "Her white coat covers her hips smoothly (no dark purple skirt cloth sticking up behind). Eyes open, small smile. Draw NO flower, NO ground, NO shadow, NO effects. ")
jobs = {
    'pn_a': BASE + "Draw the frame ONE THIRD of the way from the first to the second image: her hands are still on the ground in front, her hips move back toward her heels, her upper body begins to rise; her head only slightly higher than in the first image.",
    'pn_b': BASE + "Draw the frame TWO THIRDS of the way from the first to the second image: her bottom is almost on her heels, her upper body nearly upright, one hand lifting off the ground; her head a little lower than in the second image.",
}
ps = []
for n, p in jobs.items():
    out = os.path.join(OUT, n + '.png')
    if os.path.exists(out):
        continue
    ps.append((n, subprocess.Popen([EXE, 'gen', '--provider', 'codex', '--ref', os.path.join(OUT, '_v3', 'pk_33_flap2.png'), '--ref', os.path.join(OUT, 'ks_35.png'),
                                    '--prompt', p, '--transparent', '--chroma-key', 'green', '--decontam', 'auto', '--out', out, '--report', out[:-4] + '.json'],
                                   stdout=open(out[:-4] + '.log', 'w', encoding='utf-8'), stderr=subprocess.STDOUT)))
for n, p in ps:
    p.wait(); print(n, 'exit', p.returncode, os.path.exists(os.path.join(OUT, n + '.png')), flush=True)
