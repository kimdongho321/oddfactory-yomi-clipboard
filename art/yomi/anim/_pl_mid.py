"""심기에서 툭 튀는 두 구간에 중간 프레임을 그린다 → raw_pvstyle/pv_22a,22m,22c (웅크림→허리 펴고 앉기), pv_29a,29m,29c (무릎 꿇음→일어서기)
1단계: 가운데(m), 2단계: 앞쪽 중간(a)·뒤쪽 중간(c)."""
import os, subprocess, sys, time
D = os.path.dirname(os.path.abspath(__file__))
EXE = os.path.expanduser(r'~\.claude\skills\sprite-gen\.venv\Scripts\sprite-gen.exe')
PV = os.path.join(D, 'raw_pvstyle'); MASTER = os.path.join(D, 'raw', 'idle_k0.png.raw.png')
sys.path.insert(0, D)
from gen import COMMON, MID
def src(n):
    return MASTER if n == 'idle' else os.path.join(PV, 'pv_%s.png.raw.png' % n)
KEEP = (" Keep the same head size, face shape, short chubby chibi legs (bare skin, short white frilled ankle socks, brown sandals), the same staff, the same moon ring behind her head (never mirrored) and the same canvas scale as the FIRST image. "
        "Her feet/knees stay on the same ground line as in the second and third images. Draw NO flower, NO ground, NO shadow, NO effects.")
EXTRA = {
    '22m': " She is straightening up from the low crouch into an upright kneeling sit: torso halfway raised, head halfway up, hands coming back toward her lap.",
    '22a': " She is STILL LOW and bent forward: torso only slightly raised from the second image, head only a little higher than in the second image (much lower than in the third image), back still curved forward, both hands still near the ground in front of her knees, just beginning to come back.",
    '29m': " She is getting up from kneeling to standing: one knee raised with that foot flat on the ground, the other knee still on the ground, torso upright, staff held upright in one hand as support.",
}
STAGES = [[('22m', '22', '23'), ('29m', '29', 'idle')],
          [('22a', '22', '22m'), ('22c', '22m', '23'), ('29a', '29', '29m'), ('29c', '29m', 'idle')]]
for stage in STAGES:
    for attempt in range(3):
        todo = [t for t in stage if not os.path.exists(os.path.join(PV, 'pv_%s.png' % t[0]))]
        live = []
        while todo or live:
            while todo and len(live) < 6:
                n, a, b = todo.pop(0); out = os.path.join(PV, 'pv_%s.png' % n)
                cmd = [EXE, 'gen', '--provider', 'codex', '--ref', MASTER, '--ref', src(a), '--ref', src(b),
                       '--prompt', COMMON + MID + EXTRA.get(n, '') + KEEP, '--transparent', '--chroma-key', 'green', '--decontam', 'auto',
                       '--out', out, '--report', out[:-4] + '.json']
                live.append((n, subprocess.Popen(cmd, stdout=open(out[:-4] + '.log', 'w', encoding='utf-8'), stderr=subprocess.STDOUT)))
            for it in live[:]:
                if it[1].poll() is not None:
                    live.remove(it); print(it[0], 'exit', it[1].returncode, flush=True)
            time.sleep(1)
        if all(os.path.exists(os.path.join(PV, 'pv_%s.png' % t[0])) for t in stage):
            break
print('left', [t[0] for s in STAGES for t in s if not os.path.exists(os.path.join(PV, 'pv_%s.png' % t[0]))], flush=True)
