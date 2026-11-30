"""요미 터치 저장 모션(사용자 결정 2026-11-30): 글자 빛 조각을 지팡이 끝으로 모아 → 지팡이를 빙글 돌려 뭉치고 → 달바라기 꽃으로 피워 달고리에 저장
지팡이 든 그림(raw_moon/lm_2)을 고쳐 그림 → raw_moon/sv_1~4. 빛·꽃은 그리지 않음(웹 효과)."""
import os, subprocess, sys
D = os.path.dirname(os.path.abspath(__file__))
EXE = os.path.expanduser(r'~\.claude\skills\sprite-gen\.venv\Scripts\sprite-gen.exe')
OUT = os.path.join(D, 'raw_moon'); BASE = os.path.join(OUT, 'lm_2.png'); MASTER = os.path.join(D, 'raw', 'idle_k0.png.raw.png')
sys.path.insert(0, D)
from gen import COMMON
KEEP = ("Keep EXACTLY the same character size and position on the canvas, the same feet on the same ground line, the same head size and face shape, short stubby arms and legs, outfit, braids, "
        "the same moon ring behind her head (never mirrored) and the same staff shape and size. Same colors and pixel style as the SECOND image. Draw NO light, NO glow, NO sparkles, NO flower, NO effects, NO ground, NO shadow. ")
POSE = {
    'sv_1': "Only change: she pulls the raised staff in toward herself, holding it diagonally in front of her chest with both short hands, the golden staff top just above and in front of her face, as if drawing something toward it; eyes open and focused, small determined mouth.",
    'sv_2': "Only change: she twirls the staff: it is held up in front of her chest, turned to lie HORIZONTALLY, both short hands near the middle of the shaft; eyes open, cheerful small open mouth.",
    'sv_3': "Only change: she twirls the staff: it is held up in front of her chest, tilted toward the upper RIGHT (the golden top up on the right side, the bottom end down on the left), both short hands near the middle; eyes open, cheerful small open mouth.",
    'sv_4': "Only change: she holds the staff upright in front of her with both short hands, the golden top just above her head, and smiles happily with eyes closed in content curves.",
}


def gen(out, refs, prompt):
    cmd = [EXE, 'gen', '--provider', 'codex'] + sum((['--ref', r] for r in refs), []) + ['--prompt', prompt, '--transparent', '--chroma-key', 'green', '--decontam', 'auto', '--out', out, '--report', out[:-4] + '.json']
    return subprocess.Popen(cmd, stdout=open(out[:-4] + '.log', 'w', encoding='utf-8'), stderr=subprocess.STDOUT)


for attempt in range(3):
    todo = [k for k in POSE if not os.path.exists(os.path.join(OUT, k + '.png'))]
    if not todo:
        break
    ps = [(k, gen(os.path.join(OUT, k + '.png'), [BASE, MASTER], COMMON + "Edit the FIRST image. " + KEEP + POSE[k])) for k in todo]
    for k, p in ps:
        p.wait(); print(k, 'exit', p.returncode, flush=True)
print('left', [k for k in POSE if not os.path.exists(os.path.join(OUT, k + '.png'))], flush=True)
