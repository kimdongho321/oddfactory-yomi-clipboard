"""(사용자 지적 2026-11-30)
1) 엎드린 표정판(pe_)에서 볼이 눌려 튀어나온 얼굴형이 사라짐 → 원래 그림(pl4·pr_20·pr_24)의 얼굴형 그대로, 눈·입만 바꿈 → pe_17/20/24 다시
2) 일어나는 중간(pm_b)에서 치마·소매가 뒤섞여 다리가 3개처럼 보임 → 네발 그림(pk_33)을 바탕으로, 옷이 아직 등에 걸쳐 있는 모습으로 다시 → pm_b"""
import os, subprocess, sys
D = os.path.dirname(os.path.abspath(__file__))
EXE = os.path.expanduser(r'~\.claude\skills\sprite-gen\.venv\Scripts\sprite-gen.exe')
OUT = os.path.join(D, 'raw_pfstyle'); FACE = os.path.join(OUT, '_face_ref.png')
sys.path.insert(0, D)
from gen import COMMON


def gen(out, refs, prompt):
    cmd = [EXE, 'gen', '--provider', 'codex'] + sum((['--ref', r] for r in refs), []) + ['--prompt', prompt, '--transparent', '--chroma-key', 'green', '--decontam', 'auto', '--out', out, '--report', out[:-4] + '.json']
    return subprocess.Popen(cmd, stdout=open(out[:-4] + '.log', 'w', encoding='utf-8'), stderr=subprocess.STDOUT)


FACEP = (COMMON + "Edit the FIRST image. Replace ONLY the eyes and the mouth: the eyes become two big plain white circles with a dark outline and NO pupils, and the mouth becomes a tiny small mouth, like in the SECOND image. "
         "Do NOT change the face SHAPE: keep her cheek squished against the ground and bulging out exactly as in the first image, the same chin, the same face outline, the same blush, same head size and position. "
         "Everything else stays pixel-identical (hair, headband, moon ring, coat, braids, staff). Draw NO flower, NO ground, NO shadow, NO effects.")
jobs = [(os.path.join(OUT, 'pe_17.png'), [os.path.join(OUT, 'pl4.png'), FACE], FACEP),
        (os.path.join(OUT, 'pe_20.png'), [os.path.join(OUT, 'pr_20.png'), FACE], FACEP),
        (os.path.join(OUT, 'pe_24.png'), [os.path.join(OUT, 'pr_24.png'), FACE], FACEP),
        (os.path.join(OUT, 'pm_b.png'), [os.path.join(OUT, 'pk_33.png'), os.path.join(OUT, 'pm_a.png')], COMMON +
         "Edit the FIRST image (she is on all fours). Keep her size, head, face, arms, knees and feet EXACTLY as clean and readable as in the first image: two short arms in front with small hands on the ground, "
         "the knees and sandals clearly under her at the back, nothing else that could look like an extra leg. Only change: her white coat is still partly draped over her back and hips, sliding off behind her "
         "(a smooth cloth shape lying over her back, like it was just lifted from the SECOND image), and her head is a little lower than in the first image. The coat's sleeves stay on her arms; no loose white sleeve shapes hanging between her arms and legs. "
         "Same staff lying in the same place, same moon ring, colors and pixel style. Eyes open, small smile. Draw NO flower, NO ground, NO shadow, NO effects.")]
bak = os.path.join(OUT, '_v3')
for o, _, _ in jobs:
    if os.path.exists(o):
        os.replace(o, os.path.join(bak, os.path.basename(o)[:-4] + '_old.png'))
ps = [(o, gen(o, r, p)) for o, r, p in jobs]
for o, p in ps:
    p.wait(); print(os.path.basename(o), 'exit', p.returncode, os.path.exists(o), flush=True)
