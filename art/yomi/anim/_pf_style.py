"""제미나이 '넘어지며 꽃 심기' 영상(raw_gemini/video/plant_fall3_gemini.mp4, 6fps 60장)에서 고른 장을 우리 그림체로 다시 그린다 → raw_pfstyle/pf_XX.png
- 영상은 팔다리가 길고 엎드린 뒤 커지므로: 비율·크기는 서 있는 기준 그림(idle_k0)을 따르게 한다
- 엎드린 장면은 얼굴 아래(턱)와 볼이 바닥에 닿게(사용자 지시 2026-11-30)
- 꽃은 그리지 않는다(_flower_on 방식으로 따로 얹음)"""
import os, subprocess, sys, time
from PIL import Image
D = os.path.dirname(os.path.abspath(__file__))
EXE = os.path.expanduser(r'~\.claude\skills\sprite-gen\.venv\Scripts\sprite-gen.exe')
MASTER = os.path.join(D, 'raw', 'idle_k0.png.raw.png')
LEGS = os.path.join(D, 'raw_pvstyle', '_legs_ref.png')
FR = os.path.join(D, 'raw_gemini', '_pf3', 'f')
SRC = os.path.join(D, 'raw_gemini', 'plant_fall'); os.makedirs(SRC, exist_ok=True)
OUT = os.path.join(D, 'raw_pfstyle'); os.makedirs(OUT, exist_ok=True)
STAFF = os.path.join(OUT, '_staff_ref.png')
sys.path.insert(0, D)
from gen import COMMON
from _pv_style_base import BASE, STANDBASE, LEGS4  # noqa

PINCH = "her free hand makes a small closed pinch as if holding a thin flower stem, but draw NO flower and NO stem (the flower is added separately later)"
SHUT = " Her eyes are squeezed tightly shut as '><' marks (two small sideways V shapes), mouth a small open wail."
OPEN = " Her eyes are OPEN, the normal eyes of the first image (never '^^' closed smiling eyes, never round O O eyes)."
CHEEK = (" HEAD ON THE GROUND: she lies flat on her belly with her round face turned toward the viewer, and the BOTTOM of her round face (chin and the lower part of her cheek) rests directly ON the ground line, "
         "squished very slightly; the head is the lowest part together with the body, not lifted. Her head keeps exactly the same size and round face shape as the first image.")
LIE_LEGS = " Her legs behind her are very SHORT and chubby (just the sandals and a bit of calf sticking out from under the skirt), never long."
STAFF_DOWN = " The staff has fallen and lies flat on the ground in front of her (same staff shape as the first image)."
FLOW = {
    10: "She is running to the left and her foot catches: body tipping forward, one leg kicked back, staff still in one hand, " + PINCH + "." + OPEN,
    12: "She trips and starts to fall forward to the left: body leaning far forward, both short arms bent up in front of her chest, the staff slipping out of her hand, " + PINCH + "." + SHUT,
    13: "She is falling forward to the left, body tilted about 45 degrees, short arms bent, hands up near her face, the staff flying out of her hand, " + PINCH + "." + SHUT,
    14: "She is in the air falling forward to the left, body almost horizontal, short arms bent, hands just in front of her face, " + PINCH + ", the staff falling ahead of her." + SHUT,
    15: "She is just about to hit the ground, body horizontal and low, short bent arm, hand just in front of her face, with " + PINCH + " touching the ground in front of her face." + SHUT + LIE_LEGS,
    16: "She lands on her belly with a thud." + CHEEK + SHUT + LIE_LEGS + STAFF_DOWN + " Her short arm lies forward on the ground, hand right in front of her face.",
    17: "She lies flat after falling." + CHEEK + SHUT + LIE_LEGS + STAFF_DOWN + " Her short arm lies forward on the ground, hand right in front of her face.",
    20: "She lies still after falling." + CHEEK + SHUT + LIE_LEGS + STAFF_DOWN + " Her short arm lies forward on the ground, hand right in front of her face.",
    24: "She lies still, a little dizzy." + CHEEK + SHUT + LIE_LEGS + STAFF_DOWN + " Both short arms rest on the ground beside her head.",
    27: "Still lying on her belly, she lifts her head slightly off the ground (chin just above the ground) and opens her eyes, looking at the spot in front of her." + OPEN + LIE_LEGS + STAFF_DOWN,
    29: "Lying on her belly propped on her short forearms, head raised, she smiles happily with a small open mouth at the spot in front of her." + OPEN + LIE_LEGS + STAFF_DOWN,
    31: "She pushes her upper body up with her short arms, hands flat on the ground, smiling with a small open mouth." + OPEN + LIE_LEGS + STAFF_DOWN,
    33: "She is getting up onto her knees: knees on the ground, hands on the ground in front, torso rising, smiling." + OPEN + STAFF_DOWN,
    35: "She kneels with her torso upright, sitting back on her short legs, smiling, one hand reaching toward the staff on the ground." + OPEN + STAFF_DOWN,
    37: "She kneels upright and picks up the staff from the ground with one hand, the staff tilted." + OPEN,
    39: "She kneels upright holding the staff, its bottom planted on the ground, about to stand up." + OPEN,
    41: "She is standing up from kneeling, using the staff for support: one knee raised with that foot flat on the ground, the other knee still on the ground." + OPEN,
    43: "She has almost stood up, knees still slightly bent, holding the staff upright." + OPEN,
}
STAND = {
    46: "She has just stood up and is brushing herself off, staff held upright in one hand, smiling with eyes open.",
    50: "She stands still with the staff upright in one hand, smiling with eyes open, settling back into the standing pose.",
}
ARMS = (' ARMS ARE SHORT: each arm from shoulder to fingertips is only about HALF of her head height, a stubby chibi arm with a small round hand, hidden mostly inside the wide sleeve, exactly as short as in the first image. '
        'Even when reaching or pushing, the hand stays close to her body (never further than half a head from the shoulder). Long or thin arms are wrong.')
STAFFR = (' STAFF: the FOURTH image shows her staff. Draw the staff with exactly that ornate golden top (same swirls, small gem, two hanging tassels) and the same thin straight wooden shaft, '
          'at the SAME SIZE in every frame: the golden top is about as wide as her head and the whole staff is about as long as her standing height (head + body). Never draw it smaller, bigger, thicker or with a different top.'
          ' HEAD SIZE: her head (hair, face) must be exactly the same size in pixels as in the first image, on the same canvas scale.')
CROP = (90, -120, 930, 720)  # 모든 장면 같은 칸으로 잘라 위치(축)가 유지되게


def cut(k):
    p = os.path.join(SRC, 'pf_%02d.png' % k)
    if not os.path.exists(p):
        im = Image.open(os.path.join(FR, 'r%02d.png' % k)).convert('RGB')
        c = Image.new('RGB', (840, 840), im.getpixel((5, 5))); c.paste(im.crop((CROP[0], 0, CROP[2], 720)), (0, -CROP[1]))
        c.save(p)
    return p


ALL = {**FLOW, **STAND}
names = sorted(ALL)
for attempt in range(4):
    todo = [k for k in names if not os.path.exists(os.path.join(OUT, 'pf_%02d.png' % k))]
    if not todo:
        break
    live = []
    while todo or live:
        while todo and len(live) < 6:
            k = todo.pop(0); out = os.path.join(OUT, 'pf_%02d.png' % k)
            prompt = (STANDBASE if k in STAND else BASE) + ALL[k] + LEGS4 + ARMS + STAFFR
            cmd = [EXE, 'gen', '--provider', 'codex', '--ref', MASTER, '--ref', cut(k), '--ref', LEGS, '--ref', STAFF, '--prompt', prompt,
                   '--transparent', '--chroma-key', 'green', '--decontam', 'auto', '--out', out, '--report', out[:-4] + '.json']
            live.append((k, subprocess.Popen(cmd, stdout=open(out[:-4] + '.log', 'w', encoding='utf-8'), stderr=subprocess.STDOUT)))
        for it in live[:]:
            if it[1].poll() is not None:
                live.remove(it); print(it[0], 'exit', it[1].returncode, flush=True)
        time.sleep(1)
    left = [k for k in names if not os.path.exists(os.path.join(OUT, 'pf_%02d.png' % k))]
    print('left', left, flush=True)
    if not left:
        break
    time.sleep(600)
