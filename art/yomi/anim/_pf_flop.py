"""넘어져 엎드린 구간: 우로스 '엎어진 대기'처럼 흰 겉옷이 몸(상의·하의·팔다리)을 다 덮고 얼굴만 나오게, 얼굴은 살짝 작게(사용자 지시 2026-11-30)
1단계: pl1(엎드린 기준)을 고쳐 pl2. 2단계: pl2를 고쳐 pr_16·20·24·27·29. → raw_pfstyle/
우로스 그림은 '몸을 옷으로 덮고 납작하게 엎어진 모양' 참고로만 쓴다(캐릭터·색은 요미 그대로)."""
import os, subprocess, sys
D = os.path.dirname(os.path.abspath(__file__))
EXE = os.path.expanduser(r'~\.claude\skills\sprite-gen\.venv\Scripts\sprite-gen.exe')
OUT = os.path.join(D, 'raw_pfstyle')
MASTER = os.path.join(D, 'raw', 'idle_k0.png.raw.png')
UROS = r'C:\Users\ehdrh\Desktop\프로젝트\우로스 스크롤 스트레치\assets\uros-standby-flopped-v1.png'
sys.path.insert(0, D)
from gen import COMMON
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


L1 = os.path.join(OUT, 'pl1.png'); L2 = os.path.join(OUT, 'pl2.png'); L3 = os.path.join(OUT, 'pl3.png')
run([(L2, [L1, UROS, MASTER], COMMON +
      "Edit the FIRST image (Yomi lying flat on her belly after falling). Make her lie like the SECOND image (a different character, use it ONLY for the pose idea, never copy its character, colors or clothes): "
      "flat and melted on the ground, her WHOLE body (upper body, skirt, arms and legs) completely hidden under her big white wide-sleeved coat, which spreads flat over her like a blanket in a low soft mound behind her head; "
      "no arms, no hands, no legs, no feet, no socks and no skirt visible at all. Only her head and round face peek out at the front, resting on the ground with the chin and lower cheek touching the ground. "
      "Make her head a little SMALLER than in the first image (about 90 percent), keeping the same round face shape, hair, headband, earring and '><' eyes. "
      "Her long lavender braids lie on top of the coat. Keep the same big golden moon ring behind her head (never mirrored) and the same staff lying flat on the ground in front of her in the same place. "
      "Same colors and pixel style as the THIRD image. Draw NO flower, NO ground, NO shadow, NO effects. " + SHUT)])
# 3단계(사용자 지적: 너무 이불 같음, 얼굴 왼쪽 소매 빼기): 덮은 것이 '옷'으로 보이게 → pl3
run([(L3, [L2, MASTER], COMMON + "Edit the FIRST image. The white cover looks too much like a blanket: make it clearly read as her CLOTHES from the SECOND image draped over her lying body: her white wide-sleeved coat with its dark blue dashed trim lines and gold shoulder trim, soft cloth folds following her body shape, the coat hem and a bit of her dark blue pleated skirt hem visible at the back end, and the long dark blue cloth panel. It stays low and flat with no arms, hands, legs or feet visible. REMOVE the white sleeve piece that sticks out on the left side of her face: nothing pokes out in front of her face. Keep the same head (size, position, face, '><' eyes), the same braids lying on top, the same moon ring, the same staff in the same place, the same overall size and length. Draw NO flower, NO ground, NO shadow, NO effects.")])
# 4단계: 1회로 부족해서 한 번 더(얼굴 왼쪽 흰 천 완전히 없애기, 옷 모양 더 분명히) → pl4
L4 = os.path.join(OUT, 'pl4.png')
run([(L4, [L3, MASTER], COMMON + "Edit the FIRST image. 1) DELETE every bit of the white cloth that is to the LEFT of her face and under her chin: her face must be the front-most (left-most) part of her body, with only the ground line under her chin. "
      "2) The white mound behind her head must clearly look like CLOTHES, not a blanket: show her coat's wide white sleeve lying along her side with its dark blue dashed trim, the coat's front edge with the gold shoulder trim, "
      "and her dark blue pleated skirt (with the white stripe on the hem) clearly visible at the back end where her legs would be, tucked under the coat; give the cloth a few fold lines. Still no arms, hands, legs or feet visible. "
      "Keep the same head (size, position, face, '><' eyes), braids, moon ring, staff, overall size and length. Draw NO flower, NO ground, NO shadow, NO effects.")])
KEEP = ("Keep EXACTLY the same size, position, the same coat and skirt draped over her whole body exactly as in the first image (no arms or legs visible unless stated, nothing poking out in front of her face), the same head size and face shape, the same braids, "
        "the same moon ring (never mirrored), the same staff lying in the same place, the same colors and pixel style. Draw NO flower, NO ground, NO shadow, NO effects. ")
POSE = {
    16: "Only change: this is the instant she lands: the coat and braids puff up a little, mouth open in a small wail. " + SHUT,
    20: "Only change: mouth a small open 'o'. " + SHUT,
    24: "Only change: a little dizzy, mouth closed in a wavy line. " + SHUT,
    27: "Only change: she lifts her head slightly so her chin is just above the ground and opens her eyes, looking ahead. " + OPEN,
    29: "Only change: her head is raised a bit more, smiling happily with a small open mouth, and her two small hands just peek out from the front edge of the coat sleeves on the ground under her chin. " + OPEN,
}
run([(os.path.join(OUT, 'pr_%02d.png' % k), [L4, MASTER], COMMON + "Edit the FIRST image. " + KEEP + POSE[k]) for k in sorted(POSE)])
print('left', [k for k in POSE if not os.path.exists(os.path.join(OUT, 'pr_%02d.png' % k))], flush=True)
