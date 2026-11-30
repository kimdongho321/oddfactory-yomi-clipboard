"""저장 모션 지팡이 휘두르기 중간 장면(사용자 지적 2026-11-30: 휙휙 바뀜) → raw_moon/sm_XX
m01: lm_2(왼쪽 위로 듦)→sv_1(가슴 앞 대각선) / m12: sv_1→sv_2(가로) / m23a·m23b: sv_2(머리 왼쪽 가로)→sv_3(머리 오른쪽 위) 시계 방향 1/3·2/3 / m24: sv_2→sv_4(세움)"""
import os, subprocess, sys
D = os.path.dirname(os.path.abspath(__file__))
EXE = os.path.expanduser(r'~\.claude\skills\sprite-gen\.venv\Scripts\sprite-gen.exe')
OUT = os.path.join(D, 'raw_moon'); MASTER = os.path.join(D, 'raw', 'idle_k0.png.raw.png')
sys.path.insert(0, D)
from gen import COMMON
P = lambda n: os.path.join(OUT, n + '.png')
KEEP = ("Keep EXACTLY the same character size and position on the canvas, the same feet on the same ground line, the same head size and face, short stubby arms, outfit, braids, "
        "the same moon ring behind her head (never mirrored) and the same staff shape and LENGTH as in both images. Same colors and pixel style. Draw NO light, NO glow, NO sparkles, NO flower, NO effects, NO ground, NO shadow. ")
JOBS = {
    'sm_m01': ('lm_2', 'sv_1', "Draw the frame exactly HALFWAY between the FIRST and SECOND image: the staff is halfway between the two angles and positions, her arms halfway between."),
    'sm_m12': ('sv_1', 'sv_2', "Draw the frame exactly HALFWAY between the FIRST and SECOND image: the staff is tilted about halfway between the diagonal of the first image and the horizontal of the second, golden top on the LEFT side, hands in front of her chest."),
    'sm_m23a': ('sv_2', 'sv_3', "The staff rotates CLOCKWISE in her hands from the FIRST image (horizontal, golden top on the left) to the SECOND image (golden top up on the right). Draw ONE THIRD of the way: the staff is tilted steeply with the golden top UP on the upper LEFT above her head side (about 60 degrees from horizontal), the bottom end down on the right, hands in front of her chest."),
    'sm_m23b': ('sv_2', 'sv_3', "The staff rotates CLOCKWISE in her hands from the FIRST image (horizontal, golden top on the left) to the SECOND image (golden top up on the right). Draw TWO THIRDS of the way: the staff is almost VERTICAL, golden top straight up just slightly to the RIGHT of her head, the bottom end down, hands in front of her chest."),
    'sm_m24': ('sv_2', 'sv_4', "Draw the frame exactly HALFWAY between the FIRST image (staff horizontal, golden top on the left) and the SECOND image (staff upright): the staff is tilted about 45 degrees with the golden top on the upper LEFT, hands in front of her chest; eyes open, happy smile."),
}


def gen(out, refs, prompt):
    cmd = [EXE, 'gen', '--provider', 'codex'] + sum((['--ref', r] for r in refs), []) + ['--prompt', prompt, '--transparent', '--chroma-key', 'green', '--decontam', 'auto', '--out', out, '--report', out[:-4] + '.json']
    return subprocess.Popen(cmd, stdout=open(out[:-4] + '.log', 'w', encoding='utf-8'), stderr=subprocess.STDOUT)


for attempt in range(3):
    todo = [k for k in JOBS if not os.path.exists(P(k))]
    if not todo:
        break
    ps = [(k, gen(P(k), [P(JOBS[k][0]), P(JOBS[k][1]), MASTER], COMMON + KEEP + JOBS[k][2])) for k in todo]
    for k, p in ps:
        p.wait(); print(k, 'exit', p.returncode, flush=True)
print('left', [k for k in JOBS if not os.path.exists(P(k))], flush=True)
