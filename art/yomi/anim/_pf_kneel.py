"""넘어진 뒤 무릎으로 일어나는 장면을, 이미 쓰고 있는 무릎 꿇기 그림(raw/kneel_k1)을 고쳐 그린다 → raw_pfstyle/pk_XX.png
영상 자세를 따라 그리면 무릎 꿇은 키가 서 있는 키보다 커지므로(사용자 지적 2026-11-30), 키·크기·위치는 kneel_k1 그대로 두고 팔·몸 숙임·지팡이만 바꾼다.
그다음은 기존 kneel_k1 → kneel_mM1 → idle_k0 로 일어선다."""
import os, subprocess, sys, time
D = os.path.dirname(os.path.abspath(__file__))
EXE = os.path.expanduser(r'~\.claude\skills\sprite-gen\.venv\Scripts\sprite-gen.exe')
BASEIMG = os.path.join(D, 'raw', 'kneel_k1.png.raw.png')
SRC = os.path.join(D, 'raw_gemini', 'plant_fall')
OUT = os.path.join(D, 'raw_pfstyle')
STAFF = os.path.join(OUT, '_staff_ref.png')
sys.path.insert(0, D)
from gen import COMMON
EDIT = COMMON + ("Edit the FIRST image (her approved kneeling pose). Keep EXACTLY the same character size on the canvas, the same head size and head shape, the same short stubby arms and legs, "
                 "the same knees and feet position on the ground, the same outfit, moon ring (never mirrored) and colors. The SECOND image is only a loose hint for the pose; do NOT copy its proportions. "
                 "The THIRD image shows the staff: when drawn, the staff has exactly that golden top and thin straight shaft at the same size as in the first image. "
                 "Draw NO flower, NO ground, NO shadow, NO effects. Eyes open (the normal eyes of the first image), small happy smile. ")
POSE = {
    33: "Only change: from this kneeling pose she leans forward onto all fours: knees stay exactly where they are, her upper body bends forward and down so her head is clearly LOWER than in the first image, both short hands rest flat on the ground just in front of her knees. The staff is NOT in her hands: it lies flat on the ground to the left, in front of her.",
    35: "Only change: she kneels with her upper body upright exactly as in the first image (same head height), but the staff is NOT in her hand: it lies flat on the ground to the left in front of her, and one short hand reaches down toward it (the hand stays close to her body).",
    37: "Only change: she kneels exactly as in the first image (same head height) and picks the staff up from the ground: her short hand grips the staff, which is tilted diagonally with its bottom end still touching the ground to the left.",
}
names = sorted(POSE)
for attempt in range(4):
    todo = [k for k in names if not os.path.exists(os.path.join(OUT, 'pk_%02d.png' % k))]
    if not todo:
        break
    live = []
    for k in todo:
        out = os.path.join(OUT, 'pk_%02d.png' % k)
        cmd = [EXE, 'gen', '--provider', 'codex', '--ref', BASEIMG, '--ref', os.path.join(SRC, 'pf_%02d.png' % k), '--ref', STAFF, '--prompt', EDIT + POSE[k],
               '--transparent', '--chroma-key', 'green', '--decontam', 'auto', '--out', out, '--report', out[:-4] + '.json']
        live.append((k, subprocess.Popen(cmd, stdout=open(out[:-4] + '.log', 'w', encoding='utf-8'), stderr=subprocess.STDOUT)))
    for k, p in live:
        p.wait(); print(k, 'exit', p.returncode, flush=True)
    left = [k for k in names if not os.path.exists(os.path.join(OUT, 'pk_%02d.png' % k))]
    print('left', left, flush=True)
    if not left:
        break
    time.sleep(600)
