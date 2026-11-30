"""볼 당기기 중 팔 휘적이기(사용자 지시 2026-12-01): 볼이 당겨지는 쪽으로 두 팔을 앞으로 뻗어 번갈아 위아래로 허우적 → raw_cheek/ck_La·ck_Lb(왼쪽으로 당김), ck_Ra·ck_Rb(오른쪽)
각 방향의 볼 당김 그림(ck_L/ck_R)을 고쳐 그림: 얼굴·볼·크기·발은 그대로, 팔만."""
import os, subprocess, sys
D = os.path.dirname(os.path.abspath(__file__))
EXE = os.path.expanduser(r'~\.claude\skills\sprite-gen\.venv\Scripts\sprite-gen.exe')
OUT = os.path.join(D, 'raw_cheek'); MASTER = os.path.join(D, 'raw', 'idle_k0.png.raw.png')
sys.path.insert(0, D)
from gen import COMMON
KEEP = ("Edit the FIRST image. Keep her head, face, the stretched cheek, eyes, hair, moon ring (never mirrored), legs, feet, size and position EXACTLY the same. "
        "Change ONLY her two short chibi arms (with the wide white sleeves and small mitten hands; the staff may stay tucked against her body): ")
POSE = {
    'ck_La': "both arms are stretched forward toward the viewer's LEFT (the side her cheek is pulled to), flailing in panic: the arm nearer the left is raised UP high, the other arm is DOWN low.",
    'ck_Lb': "both arms are stretched forward toward the viewer's LEFT (the side her cheek is pulled to), flailing in panic: the arm nearer the left is DOWN low, the other arm is raised UP high (the opposite of before).",
    'ck_Ra': "both arms are stretched forward toward the viewer's RIGHT (the side her cheek is pulled to), flailing in panic: the arm nearer the right is raised UP high, the other arm is DOWN low.",
    'ck_Rb': "both arms are stretched forward toward the viewer's RIGHT (the side her cheek is pulled to), flailing in panic: the arm nearer the right is DOWN low, the other arm is raised UP high (the opposite of before).",
}
NOFX = " Small motion lines are NOT drawn. Draw NO hand of another person, NO effects, NO ground, NO shadow. Same colors and pixel style."
ps = []
for n, p in POSE.items():
    out = os.path.join(OUT, n + '.png')
    if os.path.exists(out):
        continue
    base = os.path.join(OUT, 'ck_L.png' if n.startswith('ck_L') else 'ck_R.png')
    ps.append((n, subprocess.Popen([EXE, 'gen', '--provider', 'codex', '--ref', base, '--ref', MASTER, '--prompt', COMMON + KEEP + p + NOFX, '--transparent', '--chroma-key', 'green', '--decontam', 'auto', '--out', out, '--report', out[:-4] + '.json'],
                                   stdout=open(out[:-4] + '.log', 'w', encoding='utf-8'), stderr=subprocess.STDOUT)))
for n, p in ps:
    p.wait(); print(n, 'exit', p.returncode, os.path.exists(os.path.join(OUT, n + '.png')), flush=True)
