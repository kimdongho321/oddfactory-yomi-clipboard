"""_pv_style.py 의 공통 지시문만 따로(가져다 쓰기용, 실행해도 아무것도 안 그림)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen import COMMON
BASE = COMMON + (
    "The SECOND attached image is a frame from an animation of this same character drawn in a slightly different, blurrier style on a dark background. "
    "Copy its POSE (body lean, which leg is where, knees, arms, sleeves, braids, head tilt, staff angle) and its position on the canvas, but the BODY PROPORTIONS must be exactly those of the FIRST image: the same big head size and the same very SHORT, stubby chibi legs as the standing first image (the lower legs are only about half a head long; when kneeling, the folded shins behind her are short and stubby too). Do NOT make the legs longer than in the first image, even if the second image has longer legs. ARMS: the arms are short chibi arms exactly as long as in the first image; never stretch an arm to reach something. Redraw it cleanly in the exact pixel-art style of the FIRST image "
    "(same dot size, dark maroon-brown 1-pixel outline, colors, face with flat eyes and blush with 3 short pink strokes). FACE AND HEAD: exactly the same head size, face shape, cheek shape and bangs as the first image in every frame. "
    "OUTFIT: exactly the outfit of the first image (white wide-sleeved coat, big dark blue bow on the chest, gold brooch with white frilled collar, dark blue pleated skirt, long dark blue cloth panels hanging at the sides). "
    "OBJECT SHAPES MUST MATCH THE FIRST IMAGE EXACTLY: the golden ornate staff top (same swirls, small center gem, hanging tassels), the straight wooden staff shaft, the big golden moon ring behind her head (never mirrored), the gold earring, the dark blue headband, the braids with dark blue bows. "
    "LEGS: bare pale skin (NO stockings, NO tights), short white ankle socks with a small frill and brown sandals only on the feet. Eyes open unless stated. Transparent-ready plain background: NO ground, NO shadow, NO glow, NO sparkles, NO dust, NO effects. ")
LEGS4 = (" The THIRD attached image shows her real legs from the standing reference: draw every visible leg with exactly that THICKNESS and that SHORT length "
         "(chubby stubby chibi legs, thick calves, short white frilled ankle socks, brown sandals). Thin or long legs are wrong.")
STANDBASE = COMMON + ("Edit the FIRST image (the standing reference): keep her body proportions, short thick legs, long robe, face shape and all objects EXACTLY the same. "
    "Use the SECOND image only as a loose hint for the pose. Do NOT copy the second image's legs, skirt length or proportions. "
    "Keep the staff upright in one hand. No ground, no shadow, no effects. ")
