"""볼 당김 2판(사용자 지시 2026-12-01, 참고 ref/cheek_pull_ref.png): 볼은 참고 그림만큼만 늘어나고 광대 꺾이는 부분은 옆머리가 가림, 팔 휘적일 때 손은 소매 안.
1단계: 기준 ck_L(왼쪽으로 당김, 팔 내림) → 2단계: ck_mL(살짝), ck_La·ck_Lb(팔 번갈아 위아래), 오른쪽은 같은 방식으로 ck_R → ck_mR, ck_Ra·ck_Rb"""
import os, subprocess, sys
D = os.path.dirname(os.path.abspath(__file__))
EXE = os.path.expanduser(r'~\.claude\skills\sprite-gen\.venv\Scripts\sprite-gen.exe')
OUT = os.path.join(D, 'raw_cheek'); os.makedirs(OUT, exist_ok=True)
MASTER = os.path.join(D, 'raw', 'idle_k0.png.raw.png'); REF = os.path.join(D, '..', 'ref', 'cheek_pull_ref.png')
sys.path.insert(0, D)
from gen import COMMON
NOFX = " Draw NO other person's hand or fingers, NO cursor, NO motion lines, NO effects, NO ground, NO shadow."


def gen(out, refs, prompt):
    return subprocess.Popen([EXE, 'gen', '--provider', 'codex'] + sum((['--ref', r] for r in refs), []) + ['--prompt', prompt, '--transparent', '--chroma-key', 'green', '--decontam', 'auto', '--out', out, '--report', out[:-4] + '.json'],
                            stdout=open(out[:-4] + '.log', 'w', encoding='utf-8'), stderr=subprocess.STDOUT)


def run(jobs):
    for attempt in range(3):
        todo = [j for j in jobs if not os.path.exists(j[0])]
        if not todo:
            return
        ps = [(j[0], gen(*j)) for j in todo]
        for o, p in ps:
            p.wait(); print(os.path.basename(o), 'exit', p.returncode, flush=True)


def base(side):
    s = 'LEFT' if side == 'L' else 'RIGHT'
    return (COMMON + "Edit the FIRST image (her standing pose). Keep the same size, position, feet on the same ground line, outfit, braids, moon ring (never mirrored), staff, colors and pixel style. "
            f"Her cheek on the viewer's {s} side is pinched and pulled toward the {s} EXACTLY as much as in the SECOND image: a soft rounded mochi bulge sticking out only a little beyond the side hair (about a quarter of a head), NOT a long stretch. "
            f"The corner where the cheekbone bends is HIDDEN behind a lock of side hair hanging down in front of it, exactly like the SECOND image: only the round part of the cheek pokes out from under the hair. "
            "The rest of the face keeps its round shape. Eyes like the SECOND image (two round white blank eyes, flustered), blush, small wobbly open mouth. "
            "Both arms hang down with the hands hidden inside the long wide sleeves." + NOFX)


run([(os.path.join(OUT, 'ck_L.png'), [MASTER, REF], base('L')), (os.path.join(OUT, 'ck_R.png'), [MASTER, REF], base('R'))])
KEEP = ("Edit the FIRST image. Keep her head, face, the pulled cheek, the hair lock over the cheekbone, eyes, legs, feet, size and position EXACTLY the same. "
        "Change ONLY the two short chibi arms; the hands stay HIDDEN inside the long wide white sleeves (no hands or fingers visible, only the sleeve openings): ")
JOBS = []
for side in ('L', 'R'):
    s = 'LEFT' if side == 'L' else 'RIGHT'
    b = os.path.join(OUT, f'ck_{side}.png')
    JOBS += [
        (os.path.join(OUT, f'ck_m{side}.png'), [b, MASTER], COMMON + "Edit the FIRST image. Keep everything EXACTLY the same except: the pulled cheek pokes out only HALF as much (just peeking from under the hair lock)." + NOFX),
        (os.path.join(OUT, f'ck_{side}a.png'), [b, MASTER], COMMON + KEEP + f"both sleeves are swung forward toward the viewer's {s} (the side her cheek is pulled to), flailing in panic: the sleeve nearer the {s} is raised UP high, the other sleeve is DOWN low." + NOFX),
        (os.path.join(OUT, f'ck_{side}b.png'), [b, MASTER], COMMON + KEEP + f"both sleeves are swung forward toward the viewer's {s} (the side her cheek is pulled to), flailing in panic: the sleeve nearer the {s} is DOWN low, the other sleeve is raised UP high (opposite of before)." + NOFX),
    ]
run(JOBS)
print('left', [os.path.basename(j[0]) for j in JOBS if not os.path.exists(j[0])], flush=True)
