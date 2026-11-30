"""길게 눌러 옮길 때 볼 당김(전역 규칙: 터치 유지 → 볼 당기며 위치 이동) → raw_cheek/ck_L(화면 왼쪽으로 당김), ck_R(오른쪽), ck_mL/ck_mR(살짝)
서 있는 기준(idle_k0)을 고쳐 그림. 얼굴 전체를 늘이거나 회전하지 않고, 당기는 쪽 볼만 말랑하게 늘어나고 > < 눈."""
import os, subprocess, sys
D = os.path.dirname(os.path.abspath(__file__))
EXE = os.path.expanduser(r'~\.claude\skills\sprite-gen\.venv\Scripts\sprite-gen.exe')
OUT = os.path.join(D, 'raw_cheek'); os.makedirs(OUT, exist_ok=True)
MASTER = os.path.join(D, 'raw', 'idle_k0.png.raw.png')
sys.path.insert(0, D)
from gen import COMMON
KEEP = ("Edit the FIRST image. Keep EXACTLY the same character size and position, feet on the same ground line, the same head size, hair, outfit, braids, moon ring (never mirrored) and staff, same colors and pixel style. "
        "Do NOT stretch or rotate the whole face or head. Draw NO hand, NO finger, NO cursor (the pulling hand is off-screen), NO effects, NO ground, NO shadow. ")
JOBS = {
    'ck_L': "Her soft cheek on the viewer's LEFT side is being pinched and pulled far out toward the LEFT: that cheek stretches out like soft mochi in a long rounded bulge (about half a head wide) while the rest of the face keeps its shape; her eyes are squeezed shut as '><' with a tiny tear, mouth a wobbly open wail; her body leans slightly toward the left as if dragged.",
    'ck_R': "Her soft cheek on the viewer's RIGHT side is being pinched and pulled far out toward the RIGHT: that cheek stretches out like soft mochi in a long rounded bulge (about half a head wide) while the rest of the face keeps its shape; her eyes are squeezed shut as '><' with a tiny tear, mouth a wobbly open wail; her body leans slightly toward the right as if dragged.",
    'ck_mL': "Her soft cheek on the viewer's LEFT side is pinched and pulled a LITTLE toward the left (a small rounded bulge, about a quarter of a head); eyes squeezed '><', small surprised open mouth.",
    'ck_mR': "Her soft cheek on the viewer's RIGHT side is pinched and pulled a LITTLE toward the right (a small rounded bulge, about a quarter of a head); eyes squeezed '><', small surprised open mouth.",
}
ps = []
for n, p in JOBS.items():
    out = os.path.join(OUT, n + '.png')
    if os.path.exists(out):
        continue
    ps.append((n, subprocess.Popen([EXE, 'gen', '--provider', 'codex', '--ref', MASTER, '--prompt', COMMON + KEEP + p, '--transparent', '--chroma-key', 'green', '--decontam', 'auto', '--out', out, '--report', out[:-4] + '.json'],
                                   stdout=open(out[:-4] + '.log', 'w', encoding='utf-8'), stderr=subprocess.STDOUT)))
for n, p in ps:
    p.wait(); print(n, 'exit', p.returncode, os.path.exists(os.path.join(OUT, n + '.png')), flush=True)
