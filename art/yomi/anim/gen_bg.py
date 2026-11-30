"""달바라기 꽃·꽃밭 배경 생성. 사용: gen_bg.py [이름...]"""
import os, subprocess, sys
D = os.path.dirname(os.path.abspath(__file__))
EXE = os.path.expanduser(r'~\.claude\skills\sprite-gen\.venv\Scripts\sprite-gen.exe')
STYLE = os.path.join(D, '..', 'candidates', 'hairfix_a.png')
FIELD = os.path.join(D, '..', 'ref', 'user_field.png')
MOON = os.path.join(D, '..', 'ref', 'moonflower.png')
S = ("The FIRST attached image shows the pixel-art style of my game (same dot size, dark maroon-brown 1-pixel stair-stepped outlines, soft limited palette). "
     "The SECOND attached image is only a mood reference for a moonlit flower garden; do NOT copy or trace it, draw everything newly in the pixel-art style of the first image. No character, no text, no numbers, no UI. ")
JOBS = {
    'flower_moon': (True, "The FIRST attached image shows the pixel-art style of my game (same dot size, dark maroon-brown 1-pixel stair-stepped outlines, soft limited palette). The SECOND attached image is the flower design to follow (a moonflower); redraw it NEWLY as a clean pixel-art sprite, do not trace it and do not include its background, moon, circles or sparkles. "
                    "Draw ONE single upright flower sprite, centered, large, fully OPEN and facing the viewer, standing straight up (NOT drooping, NOT a bud): four wide rounded petals, white with a pale sky-blue tint and soft blue shading near the center, the lower petal a deeper periwinkle blue with a few tiny light speckles, "
                    "a small blue center with short stamen lines, a short dark green calyx and a straight dark green stem going straight down. No leaves, no text, no effects."),
    'field': (False, S + "Draw a square pixel-art background: a calm night sky in soft indigo-to-lavender gradient, a very large pale full moon at the top center partly cut by the top edge with a soft glow, "
              "a few big soft periwinkle-blue clouds at the left and right, a pale pink-lavender horizon haze, and in the lower third a wide field of small white flowers with dark navy leaves "
              "fading into a dark navy foreground strip at the very bottom. Keep the middle of the picture calm and uncluttered so a character can stand there."),
    'flower_bud': (True, S + "Draw ONE single flower sprite, centered, large: a closed tulip-like bud with rounded pale sky-blue petals (lighter highlight on the upper left, slightly deeper blue at the base), "
                   "a small dark navy calyx, and a long thin slightly curved dark navy stem with one small leaf. Front view, simple and cute, clean pixel art."),
    'flower_open': (True, S + "Draw ONE single flower sprite, centered, large: an opened bell-shaped flower with wide pale sky-blue petals spread like wings and a softly glowing white-blue center, "
                    "a small dark navy calyx, and a long thin slightly curved dark navy stem with one small leaf. Simple and cute, clean pixel art."),
}
ps = []
for n in (sys.argv[1:] or list(JOBS)):
    tr, prompt = JOBS[n]
    out = os.path.join(D, 'bg', n + '.png')
    cmd = [EXE, 'gen', '--provider', 'codex', '--ref', STYLE, '--ref', MOON if n == 'flower_moon' else FIELD, '--prompt', prompt, '--out', out, '--report', out[:-4] + '.json']
    if tr: cmd += ['--transparent', '--chroma-key', 'magenta', '--decontam', 'auto']
    ps.append((n, subprocess.Popen(cmd, stdout=open(os.path.join(D, 'bg', 'log_%s.txt' % n), 'w', encoding='utf-8'), stderr=subprocess.STDOUT)))
for n, p in ps:
    print(n, 'exit', p.wait(), flush=True)
