"""(사용자 지적 2026-11-30) 무릎 꿇은 키가 스탠딩과 같음 → 엉덩이를 발뒤꿈치에 붙인 낮은 무릎 꿇기(정좌)로 다시 그린다.
기준 ks0(kneel_k1을 고쳐 낮게) → 같은 그림에서 ks_35(지팡이에 손 뻗기), ks_37(지팡이 집기), ks_up(한쪽 무릎 세우고 일어나는 중) → raw_pfstyle/
꽃밭 대기용 kneel_k1은 그대로 둔다."""
import os, subprocess, sys
D = os.path.dirname(os.path.abspath(__file__))
EXE = os.path.expanduser(r'~\.claude\skills\sprite-gen\.venv\Scripts\sprite-gen.exe')
OUT = os.path.join(D, 'raw_pfstyle'); RAW = os.path.join(D, 'raw')
MASTER = os.path.join(RAW, 'idle_k0.png.raw.png'); KNEEL = os.path.join(RAW, 'kneel_k1.png.raw.png'); STAFF = os.path.join(OUT, '_staff_ref.png')
sys.path.insert(0, D)
from gen import COMMON
NOFX = " Draw NO flower, NO ground, NO shadow, NO effects. Eyes open (the normal eyes of the standing image), small happy smile."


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


K0 = os.path.join(OUT, 'ks0.png')
run([(K0, [KNEEL, MASTER], COMMON +
      "Edit the FIRST image (she kneels). She is kneeling far too TALL, almost as tall as when standing (SECOND image). Make her SIT BACK ON HER HEELS (seiza): her bottom rests on her heels, her short shins lie flat on the ground "
      "folded under her, the sandals peek out behind her bottom, her skirt spreads on the ground. Because of this her whole figure is clearly SHORTER: the top of her head is lower by about a fifth of her standing height compared to the first image. "
      "Keep EXACTLY the same head size and face, the same short stubby arms, the same outfit, the moon ring (never mirrored) and the staff held upright in her hand, same position on the canvas (only lower)." + NOFX)])
KEEP = (COMMON + "Edit the FIRST image with the SMALLEST possible change. Her head, face, hair, torso, skirt, folded legs, braids and moon ring stay PIXEL-IDENTICAL to the first image, at exactly the same place and size (do not redraw or resize them). She stays SITTING ON HER HEELS the whole time (bottom on her heels, shins flat on the ground): her head must stay at the SAME LOW HEIGHT as in the first image or lower, never higher; do not straighten the body or kneel up. Keep EXACTLY the same size, the same head size and face, the same legs folded under her, the same outfit and moon ring, same colors and pixel style. "
        "The THIRD image shows the staff shape (same golden top and thin shaft, same size as in the first image). ")
POSE = {
    'ks_35': "Only change her one arm and the staff: the staff is NOT in her hand: it lies flat on the ground in front of her to the left, and one short hand reaches down toward it (hand stays close to her body), her body does not move.",
    'ks_37': "Only change her one arm and the staff: she picks the staff up from the ground: her short hand grips it, the staff tilted diagonally with its bottom end still on the ground to the left.",
    'ks_up': "Exception for this frame: she rises only SLIGHTLY: her bottom lifts a little off her heels so her whole upper body (head, torso, moon ring, unchanged in size) moves UP by only about one fifth of her head height, and one short leg starts to come forward; leaning on the staff held upright. Her head stays clearly lower than when standing (SECOND image).",
}
run([(os.path.join(OUT, k + '.png'), [K0, MASTER, STAFF], KEEP + POSE[k] + NOFX) for k in POSE])
print('left', [k for k in POSE if not os.path.exists(os.path.join(OUT, k + '.png'))], flush=True)
