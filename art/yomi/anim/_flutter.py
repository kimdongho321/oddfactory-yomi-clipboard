"""등장 낙하 중 펄럭임 프레임: enter_k1/enter_k2 자세는 그대로, 소매·치마·머리·땋은머리만 다른 펄럭임 단계로 → raw/enter_f1a.. """
import os, subprocess, sys, time
D = os.path.dirname(os.path.abspath(__file__)); RAW = os.path.join(D, 'raw')
EXE = os.path.expanduser(r'~\.claude\skills\sprite-gen\.venv\Scripts\sprite-gen.exe')
MASTER = os.path.join(D, '..', 'candidates', 'hairfix_a.png')
sys.path.insert(0, D)
from gen import COMMON
HEAD = ("The SECOND attached image is one frame of her falling from the sky. Draw the NEXT flutter frame of the SAME moment: keep her body pose, legs, face, expression, head angle, staff "
        "and her position and size on the canvas EXACTLY the same as the second image. Change ONLY the cloth and hair that are blown by the strong upward wind of the fall, to a clearly different flap phase: ")
TAIL = " BRAIDS: keep both braids in almost the SAME place as in the second image (one rising up on each side of her head); only shift them a few pixels and let the tips and bows wiggle slightly. Do NOT swing the braids to one side and do NOT cross them. Her head, face and body stay EXACTLY the same size and place. Everything flutters UPWARD (air flows up from below). Skirt still covers properly. Style, colors and face rules come from the FIRST image only. No effects, no shadow."
PH = {
    'enter_f1a': ('enter_k1', "both long sleeves flip a little higher and curl outward at the ends, the skirt hem ripples in a wave moving left, the bangs and side hair blow up slightly to the left."),
    'enter_f1b': ('enter_k1', "both sleeves snap up and slightly inward, the skirt hem flares up a little more on the right, the hair puffs up a bit more."),
    'enter_f1c': ('enter_k1', "both sleeves spread a little wider sideways, the skirt hem flutters with small ripples moving right, the bangs blow up slightly to the right."),
    'enter_f2a': ('enter_k2', "the free sleeve flips up a little and curls, the skirt hem ripples in a wave moving left, the hair blows up slightly to the left."),
    'enter_f2b': ('enter_k2', "the free sleeve swings out a little wider, the skirt hem flares up a little on the right, the hair puffs up a bit more."),
}
names = [n for n in (sys.argv[1:] or list(PH)) if not os.path.exists(os.path.join(RAW, n + '.png'))]
live = []
while names or live:
    while names and len(live) < 6:
        n = names.pop(0); src, txt = PH[n]; out = os.path.join(RAW, n + '.png')
        cmd = [EXE, 'gen', '--provider', 'codex', '--ref', MASTER, '--ref', os.path.join(RAW, src + '.png.raw.png'), '--prompt', COMMON + HEAD + txt + TAIL,
               '--transparent', '--chroma-key', 'green', '--decontam', 'auto', '--out', out, '--report', out[:-4] + '.json']
        live.append((n, subprocess.Popen(cmd, stdout=open(os.path.join(RAW, 'log_%s.txt' % n), 'w', encoding='utf-8'), stderr=subprocess.STDOUT)))
    for it in live[:]:
        if it[1].poll() is not None:
            live.remove(it); print(it[0], 'exit', it[1].returncode, flush=True)
    time.sleep(1)
