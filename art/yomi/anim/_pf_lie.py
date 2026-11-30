"""엎드린 구간(16~29)을 한 장의 기준 그림에서 고쳐 그려 크기·몸 길이·지팡이·달고리를 통일한다 → raw_pfstyle/pl0.png(기준), pq_XX.png
1단계: pf_17을 고쳐 기준 pl0(팔 짧게, 지팡이는 바닥에 놓임). 2단계: pl0을 고쳐 16·20·24·27·29.
장면마다 따로 그리면 몸 크기가 제각각이라(사용자 지적 2026-11-30) 같은 그림에서 표정·팔·고개만 바꾼다."""
import os, subprocess, sys, time
D = os.path.dirname(os.path.abspath(__file__))
EXE = os.path.expanduser(r'~\.claude\skills\sprite-gen\.venv\Scripts\sprite-gen.exe')
OUT = os.path.join(D, 'raw_pfstyle'); SRC = os.path.join(D, 'raw_gemini', 'plant_fall')
MASTER = os.path.join(D, 'raw', 'idle_k0.png.raw.png'); STAFF = os.path.join(OUT, '_staff_ref.png')
sys.path.insert(0, D)
from gen import COMMON
KEEP = ("Keep EXACTLY the same character size on the canvas, the same position, the same SHORT body length (do not make the body longer), head size and face shape, the same legs and feet, the same outfit, "
        "the same moon ring (same size and position, never mirrored), the same staff (same size, same golden top, lying in the same place on the ground) and the same colors and pixel style. "
        "Draw NO flower, NO ground, NO shadow, NO effects. ")
SHUT = "Her eyes are squeezed shut as '><' marks. "
OPEN = "Her eyes are OPEN, the normal eyes of her standing reference (never '^^', never round O O eyes). "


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


L0 = os.path.join(OUT, 'pl0.png')
LEN = os.path.join(OUT, '_len_ref.png')  # 서 있는 몸을 눕힌 길이 참고(결과물에 안 씀)
L1 = os.path.join(OUT, 'pl1.png')
run([(L0, [os.path.join(OUT, 'pf_17.png'), MASTER, STAFF], COMMON +
      "Edit the FIRST image. Keep her lying flat on her belly, chin and lower cheek on the ground, same size, same position, same legs, same moon ring, same eyes. " + SHUT +
      "Only change: she does NOT hold the staff; the staff (exactly like the THIRD image, same size as in the first image) lies flat on the ground in front of her face, a little away from her hand. "
      "Her short chibi arms are bent with both small hands resting on the ground right beside her face (arms only as long as in the SECOND image, never stretched). Draw NO flower, NO ground, NO shadow, NO effects.")])
# 2단계(사용자 지적: 허리·몸이 너무 길다): pl0의 몸 길이를 서 있는 몸 길이로 줄인 기준 pl1
run([(L1, [L0, LEN, MASTER], COMMON + "Edit the FIRST image. Her lying body is far TOO LONG: make it SHORTER. The SECOND image shows her real standing body laid on its side: the lying body must have exactly that length and those proportions: behind her big head the whole rest of the body (short torso, skirt and tiny stubby legs with socks and sandals) is only about as long as her head is wide. Very short waist, the skirt starts right after the shoulders, short chubby legs. Keep the same head (same size, position, face and '><' eyes), the same moon ring, the same staff lying on the ground in the same place, the same short arms and hands beside her face, the same outfit and pixel style. Draw NO flower, NO ground, NO shadow, NO effects.")])
POSE = {
    16: "Only change: this is the instant she slams onto the ground: braids and sleeves fly up a little behind her, mouth open in a small wail. " + SHUT,
    20: "Only change: she lies still, mouth a small open 'o'. " + SHUT,
    24: "Only change: she lies still, a little dizzy, mouth closed in a wavy line. " + SHUT,
    27: "Only change: she lifts her head slightly so her chin is just above the ground and opens her eyes, looking ahead at the spot in front of her. " + OPEN,
    29: "Only change: she props herself up on her short forearms (elbows on the ground beside her chest), head raised, smiling happily with a small open mouth at the spot in front of her. " + OPEN,
}
run([(os.path.join(OUT, 'pq_%02d.png' % k), [L1, MASTER, STAFF], COMMON + "Edit the FIRST image. " + KEEP + POSE[k]) for k in sorted(POSE)])
print('left', [k for k in POSE if not os.path.exists(os.path.join(OUT, 'pq_%02d.png' % k))], flush=True)
