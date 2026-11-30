"""저장 모션 새안(사용자 결정 2026-11-30): 한 팔로 지팡이 높이 들고 한 다리 든 자세 고정, 지팡이 끝만 한 바퀴 휘적 → raw_moon/sw0(기준), sw_1~6
지팡이 끝 궤적(손 위쪽 원): 왼쪽 → 왼쪽 위 → 오른쪽 위 → 오른쪽 → 오른쪽 아래(앞으로 기울어 짧아 보임) → 왼쪽 아래 → (왼쪽)"""
import os, subprocess, sys
D = os.path.dirname(os.path.abspath(__file__))
EXE = os.path.expanduser(r'~\.claude\skills\sprite-gen\.venv\Scripts\sprite-gen.exe')
OUT = os.path.join(D, 'raw_moon'); MASTER = os.path.join(D, 'raw', 'idle_k0.png.raw.png'); STAFF = os.path.join(D, 'raw_pfstyle', '_staff_ref.png')
sys.path.insert(0, D)
from gen import COMMON
NOFX = " Draw NO light, NO glow, NO sparkles, NO flower, NO effects, NO ground, NO shadow."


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


S0 = os.path.join(OUT, 'sw0.png')
run([(S0, [MASTER, STAFF], COMMON + "Edit the FIRST image (her standing reference). Keep EXACTLY the same character size, head size and face shape, short stubby chibi arms and legs, outfit, braids, the moon ring behind her head (never mirrored) and the staff shape and size (THIRD... see SECOND image for the staff). "
      "New playful casting pose: ONE short arm (the arm on the viewer's LEFT) is raised up high holding the staff upright by its lower middle, the golden staff top well above her head on the left; her other hand rests on her hip; "
      "she stands on one leg: the leg on the viewer's RIGHT is bent at the knee and lifted back cutely (the sandal up behind her), the other foot on the same ground line as in the first image. Cheerful smile, eyes open." + NOFX)])
KEEP = (COMMON + "Edit the FIRST image. Keep her whole body PIXEL-IDENTICAL (head, face, hair, torso, skirt, legs, lifted leg, the hand on her hip, braids, moon ring) at the same place and size. "
        "Change ONLY the raised arm a little and the staff angle: the hand holding the staff stays at almost the same place and the staff keeps exactly the same length and golden top shape (SECOND image shows the staff). " )
POS = {
    'sw_1': "The staff is tilted so its golden top is about half a head to the LEFT of where it is in the first image, at about the same height.",
    'sw_2': "The staff is tilted slightly so its golden top is a little to the LEFT and a little HIGHER than in the first image (staff almost upright).",
    'sw_3': "The staff is tilted slightly so its golden top is a little to the RIGHT and a little HIGHER than in the first image (staff almost upright, leaning right).",
    'sw_4': "The staff is tilted so its golden top is about half a head to the RIGHT of where it is in the first image, at about the same height.",
    'sw_5': "The staff is tilted forward toward the viewer and to the right, so its golden top is a little to the RIGHT and a little LOWER than in the first image (the staff looks slightly shorter because it leans toward us).",
    'sw_6': "The staff is tilted forward toward the viewer and to the left, so its golden top is a little to the LEFT and a little LOWER than in the first image (the staff looks slightly shorter because it leans toward us).",
}
run([(os.path.join(OUT, k + '.png'), [S0, STAFF], KEEP + POS[k] + NOFX) for k in POS])
print('left', [k for k in POS if not os.path.exists(os.path.join(OUT, k + '.png'))], flush=True)
