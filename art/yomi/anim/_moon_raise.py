"""글 선택 중 '달빛 비추기'(사용자 선택 2026-11-30): 서 있는 그림(idle_k0)에서 지팡이를 들어 올리는 장면 → raw_moon/
lm_1: 들어 올리는 중, lm_2: 높이 들고 비춤, lm_3: lm_2에서 아주 살짝 숨쉬기(반복용). 빛은 그리지 않음(웹 효과로)."""
import os, subprocess, sys
D = os.path.dirname(os.path.abspath(__file__))
EXE = os.path.expanduser(r'~\.claude\skills\sprite-gen\.venv\Scripts\sprite-gen.exe')
OUT = os.path.join(D, 'raw_moon'); os.makedirs(OUT, exist_ok=True)
MASTER = os.path.join(D, 'raw', 'idle_k0.png.raw.png')
sys.path.insert(0, D)
from gen import COMMON
KEEP = ("Keep EXACTLY the same character size and position on the canvas, the same feet on the same ground line, the same head size and face shape, short stubby arms and legs, outfit, braids, "
        "the same moon ring behind her head (never mirrored) and the same staff shape and size. Same colors and pixel style. Draw NO light beam, NO glow, NO sparkles, NO effects, NO ground, NO shadow. ")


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


L2 = os.path.join(OUT, 'lm_2.png')
run([(L2, [MASTER], COMMON + "Edit the FIRST image. " + KEEP +
      "Only change: she raises her staff HIGH up in front of her toward the upper LEFT with both short hands (arms lifted, the golden staff top held up above and to the left of her head), "
      "as if shining moonlight from it onto something on the left; she looks up toward the staff top with a calm, gentle, slightly sleepy smile.")])
run([(os.path.join(OUT, 'lm_1.png'), [MASTER, L2], COMMON + "Draw the frame HALFWAY between the FIRST image (standing, staff upright at her side) and the SECOND image (staff raised high to the upper left). " + KEEP +
      "The staff is lifted halfway, tilting toward the upper left, her arms halfway up, eyes looking up."),
     (os.path.join(OUT, 'lm_3.png'), [L2], COMMON + "Edit the FIRST image with a tiny change for a breathing loop: her shoulders and arms are 1-2 pixels lower and her eyes are gently closed in a content smile; "
      "everything else (size, position, staff angle, moon ring, feet) stays pixel-identical. Draw NO light beam, NO glow, NO effects, NO ground, NO shadow.")])
print('left', [n for n in ('lm_1', 'lm_2', 'lm_3') if not os.path.exists(os.path.join(OUT, n + '.png'))], flush=True)
