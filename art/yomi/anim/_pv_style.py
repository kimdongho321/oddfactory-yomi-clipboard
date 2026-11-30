"""제미나이 '달리다 꽃 심기' 영상에서 고른 장(raw_gemini/plant_vid/pv_XX)을 우리 그림체로 다시 그린다 → raw_pvstyle/ (따로 보관)"""
import os, subprocess, sys, time
D = os.path.dirname(os.path.abspath(__file__))
EXE = os.path.expanduser(r'~\.claude\skills\sprite-gen\.venv\Scripts\sprite-gen.exe')
MASTER = os.path.join(D, 'raw', 'idle_k0.png.raw.png')  # 서 있는 기준 그림: 짧은 다리 비율 기준
SRC = os.path.join(D, 'raw_gemini', 'plant_vid')
OUT = os.path.join(D, 'raw_pvstyle'); os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, D)
from gen import COMMON
FLOWER = "NOTHING: draw NO flower and NO stem; her free hand makes a small closed pinch as if holding a thin flower stem (the flower is added separately later)"
BASE = COMMON + (
    "The SECOND attached image is a frame from an animation of this same character drawn in a slightly different, blurrier style on a dark background. "
    "Copy its POSE (body lean, which leg is where, knees, arms, sleeves, braids, head tilt, staff angle) and its position on the canvas, but the BODY PROPORTIONS must be exactly those of the FIRST image: the same big head size and the same very SHORT, stubby chibi legs as the standing first image (the lower legs are only about half a head long; when kneeling, the folded shins behind her are short and stubby too). Do NOT make the legs longer than in the first image, even if the second image has longer legs. ARMS: the arms are short chibi arms exactly as long as in the first image; never stretch an arm to reach something. Redraw it cleanly in the exact pixel-art style of the FIRST image "
    "(same dot size, dark maroon-brown 1-pixel outline, colors, face with flat eyes and blush with 3 short pink strokes). FACE AND HEAD: exactly the same head size, face shape, cheek shape and bangs as the first image in every frame. "
    "OBJECT SHAPES MUST MATCH THE FIRST IMAGE EXACTLY: the golden ornate staff top (same swirls, small center gem, hanging tassels), the straight wooden staff shaft, the big golden moon ring behind her head, the gold earring, the dark blue headband, the braids with dark blue bows. "
    "LEGS: bare pale skin (NO stockings, NO tights), short white ankle socks with a small frill and brown sandals only on the feet. Eyes open unless stated. Transparent-ready plain background: NO ground, NO shadow, NO glow, NO sparkles, NO effects. ")

LEGS4 = (" The THIRD attached image shows her real legs from the standing reference: draw every visible leg with exactly that THICKNESS and that SHORT length "
         "(chubby stubby chibi legs, thick calves, short white frilled ankle socks, brown sandals). Thin or long legs are wrong.")
# 서 있는 장면은 영상 그림 대신 서 있는 기준 그림을 바탕으로(다리 비율 그대로)
STAND_K = (1, 4, 6)
STANDBASE = COMMON + ("Edit the FIRST image (the standing reference): keep her body proportions, short thick legs, long robe, face shape and all objects EXACTLY the same. "
    "Use the SECOND image only as a loose hint for the pose (she has just stopped running). Do NOT copy the second image's legs, skirt length or proportions. "
    "Keep the staff upright in one hand. No ground, no shadow, no effects. ")
FLOW = {
    1: "She has just stopped from running: body leaning slightly forward, braids and robe hem still swinging back a little, free hand holds "+FLOWER+" in front of her chest.",
    4: "She is settling after stopping: body upright, braids swinging down, free hand holds "+FLOWER+" in front of her chest.",
    6: "She stands still and looks down at the flower, about to kneel; free hand holds "+FLOWER+" in front of her chest.",
    8: "She holds " + FLOWER + " in front of her chest, starting to crouch. CALVES: her calves/shins are very SHORT and chubby: when kneeling or crouching, the folded lower leg behind her is only about as long as her foot plus a little (roughly one third of a head), the sandal sits right behind the knee; never long shins.",
    9: "She holds " + FLOWER + " low in front of her, kneeling down. CALVES: her calves/shins are very SHORT and chubby: when kneeling or crouching, the folded lower leg behind her is only about as long as her foot plus a little (roughly one third of a head), the sandal sits right behind the knee; never long shins.",
    11: "She holds " + FLOWER + " low in front of her knees. CALVES: her calves/shins are very SHORT and chubby: when kneeling or crouching, the folded lower leg behind her is only about as long as her foot plus a little (roughly one third of a head), the sandal sits right behind the knee; never long shins.",
    13: "Draw NO flower and NO stem (the flower is added separately later). Kneeling, her free hand in a small closed pinch (as if holding a thin stem) is lowered halfway toward the ground just in front of her knees. She bends her upper body far forward and down, head lowered over the spot right in front of her knees; her elbow is bent and her hand stays close to her body, so the short arm does not reach out at all.  CALVES: her calves/shins are very SHORT and chubby: when kneeling or crouching, the folded lower leg behind her is only about as long as her foot plus a little (roughly one third of a head), the sandal sits right behind the knee; never long shins.",
    15: "Draw NO flower and NO stem (the flower is added separately later). Kneeling, her free hand in a small closed pinch is at the ground line RIGHT in front of her knees, as if pushing a stem into the soil. She bends her upper body far forward and down, head lowered over the spot right in front of her knees; her elbow is bent and her hand stays close to her body, so the short arm does not reach out at all.  CALVES: her calves/shins are very SHORT and chubby: when kneeling or crouching, the folded lower leg behind her is only about as long as her foot plus a little (roughly one third of a head), the sandal sits right behind the knee; never long shins.",
    17: "Draw NO flower and NO stem (the flower is added separately later). Kneeling, her free hand in a small closed pinch rests at the ground line RIGHT in front of her knees, as if holding a just-planted stem. She bends her upper body far forward and down, head lowered over the spot right in front of her knees; her elbow is bent and her hand stays close to her body, so the short arm does not reach out at all.  CALVES: her calves/shins are very SHORT and chubby: when kneeling or crouching, the folded lower leg behind her is only about as long as her foot plus a little (roughly one third of a head), the sandal sits right behind the knee; never long shins.",
    20: "Draw NO flower and NO stem (the flower is added separately later). Kneeling, her free hand is opening and lifting a little from the spot RIGHT in front of her knees, as if letting go of a planted stem. She bends her upper body far forward and down, head lowered over the spot right in front of her knees; her elbow is bent and her hand stays close to her body, so the short arm does not reach out at all.  CALVES: her calves/shins are very SHORT and chubby: when kneeling or crouching, the folded lower leg behind her is only about as long as her foot plus a little (roughly one third of a head), the sandal sits right behind the knee; never long shins.",
    23: "She has just let go of the planted flower: her free hand is pulled back near her knees. Do NOT draw any flower (the planted flower is added separately). CALVES: her calves/shins are very SHORT and chubby: when kneeling or crouching, the folded lower leg behind her is only about as long as her foot plus a little (roughly one third of a head), the sandal sits right behind the knee; never long shins.",
    26: "She smiles with eyes closed as happy upward curves, hands resting on her knees. Do NOT draw any flower. CALVES: her calves/shins are very SHORT and chubby: when kneeling or crouching, the folded lower leg behind her is only about as long as her foot plus a little (roughly one third of a head), the sandal sits right behind the knee; never long shins.",
    29: "She smiles happily with eyes open and a small open mouth, hands resting on her knees. Do NOT draw any flower. CALVES: her calves/shins are very SHORT and chubby: when kneeling or crouching, the folded lower leg behind her is only about as long as her foot plus a little (roughly one third of a head), the sandal sits right behind the knee; never long shins.",
}
for _k in [10, 12, 14, 16, 18, 19, 21, 22, 24, 25, 27, 28]:
    _prev = max(x for x in FLOW if x < _k)
    FLOW[_k] = FLOW[_prev]
names = sorted(FLOW)
for attempt in range(4):
    todo = [k for k in names if not os.path.exists(os.path.join(OUT, 'pv_%02d.png' % k))]
    if not todo:
        break
    live = []
    while todo or live:
        while todo and len(live) < 6:
            k = todo.pop(0); out = os.path.join(OUT, 'pv_%02d.png' % k)
            cmd = [EXE, 'gen', '--provider', 'codex', '--ref', MASTER, '--ref', os.path.join(SRC, 'pv_%02d.png' % k), '--ref', os.path.join(OUT, '_legs_ref.png'), '--prompt', (STANDBASE if k in STAND_K else BASE) + FLOW[k] + LEGS4,
                   '--transparent', '--chroma-key', 'green', '--decontam', 'auto', '--out', out, '--report', out[:-4] + '.json']
            live.append((k, subprocess.Popen(cmd, stdout=open(out[:-4] + '.log', 'w', encoding='utf-8'), stderr=subprocess.STDOUT)))
        for it in live[:]:
            if it[1].poll() is not None:
                live.remove(it); print(it[0], 'exit', it[1].returncode, flush=True)
        time.sleep(1)
    left = [k for k in names if not os.path.exists(os.path.join(OUT, 'pv_%02d.png' % k))]
    print('left', left, flush=True)
    if not left:
        break
    time.sleep(600)
