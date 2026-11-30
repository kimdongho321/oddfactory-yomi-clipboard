"""(사용자 지시 2026-11-30)
1) 엎드려 있을 때 표정: 동그란 흰 눈(눈동자 없음)+작은 입(참고: 사용자 캡처) → pe_17(pl4), pe_20, pe_24
2) 엎드림(pr_29, 옷이 몸을 덮음) → 네발(pk_33, 몸이 보임) 사이 중간 장면 2장: 옷이 서서히 걷히며 몸이 나옴 → pm_a, pm_b"""
import os, subprocess, sys
D = os.path.dirname(os.path.abspath(__file__))
EXE = os.path.expanduser(r'~\.claude\skills\sprite-gen\.venv\Scripts\sprite-gen.exe')
OUT = os.path.join(D, 'raw_pfstyle'); MASTER = os.path.join(D, 'raw', 'idle_k0.png.raw.png')
FACE = os.path.join(OUT, '_face_ref.png')
sys.path.insert(0, D)
from gen import COMMON


def gen(out, refs, prompt):
    cmd = [EXE, 'gen', '--provider', 'codex'] + sum((['--ref', r] for r in refs), []) + ['--prompt', prompt, '--transparent', '--chroma-key', 'green', '--decontam', 'auto', '--out', out, '--report', out[:-4] + '.json']
    return subprocess.Popen(cmd, stdout=open(out[:-4] + '.log', 'w', encoding='utf-8'), stderr=subprocess.STDOUT)


def run(jobs):
    for attempt in range(3):
        todo = [j for j in jobs if not os.path.exists(j[0])]
        if not todo:
            return
        ps = [(j[0], gen(*j)) for j in todo]
        for o, p in ps:
            p.wait(); print(os.path.basename(o), 'exit', p.returncode, flush=True)


FACEP = (COMMON + "Edit the FIRST image. Change ONLY her facial expression to exactly the one in the SECOND image: dazed blank eyes drawn as two big plain white circles with a dark outline and NO pupils, "
         "the same pink blush, and a tiny small mouth like in the second image. Keep everything else EXACTLY the same: head size and position, hair, headband, moon ring, coat, braids, staff, size and position on the canvas. "
         "Draw NO flower, NO ground, NO shadow, NO effects.")
jobs = [(os.path.join(OUT, 'pe_17.png'), [os.path.join(OUT, 'pl4.png'), FACE], FACEP),
        (os.path.join(OUT, 'pe_20.png'), [os.path.join(OUT, 'pr_20.png'), FACE], FACEP),
        (os.path.join(OUT, 'pe_24.png'), [os.path.join(OUT, 'pr_24.png'), FACE], FACEP)]
MIDP = (COMMON + "Edit the FIRST image (she lies flat, her coat covering her whole body, smiling with eyes open). The SECOND image shows the pose she reaches next (on all fours, body visible). "
        "Keep her head the same size and about the same place as in the first image, the same staff lying on the ground in the same place, the same moon ring, outfit, colors and pixel style. Short stubby chibi arms and legs only. "
        "Draw NO flower, NO ground, NO shadow, NO effects. Eyes open, small happy smile. ")
jobs += [(os.path.join(OUT, 'pm_a.png'), [os.path.join(OUT, 'pr_29.png'), os.path.join(OUT, 'pk_33.png'), MASTER], MIDP +
          "Show the FIRST moment of getting up: her two small hands press on the ground under her chin, her shoulders lift a little, and the coat starts to rise into a small hump at her hips as she pulls her knees in under it; "
          "the coat still covers most of her body, only the hands and the coat sleeves' cuffs are visible."),
         (os.path.join(OUT, 'pm_b.png'), [os.path.join(OUT, 'pr_29.png'), os.path.join(OUT, 'pk_33.png'), MASTER], MIDP +
          "Show HALFWAY between the first and second image: she pushes her upper body up on her short arms, her hips rise with the knees tucked under, and the coat slides back off her body so her sleeves, the dark blue bow and the top of her pleated skirt "
          "become visible; her head is a little higher than in the first image but lower than in the second image.")]
run(jobs)
print('left', [os.path.basename(j[0]) for j in jobs if not os.path.exists(j[0])])
