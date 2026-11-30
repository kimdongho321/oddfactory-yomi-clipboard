"""제미나이 영상 달리기(raw_gemini/run_vid/rv_XX)의 자세를 그대로 두고 우리 그림체로 다시 그린다.
결과는 raw_rvstyle/ 에 따로 보관(다른 프레임과 섞지 않음). 사용: _rv_style.py [--at HH:MM] [--step 2]"""
import datetime, os, subprocess, sys, time
D = os.path.dirname(os.path.abspath(__file__))
EXE = os.path.expanduser(r'~\.claude\skills\sprite-gen\.venv\Scripts\sprite-gen.exe')
MASTER = os.path.join(D, '..', 'candidates', 'hairfix_a.png')
SRC = os.path.join(D, 'raw_gemini', 'run_vid')
OUT = os.path.join(D, 'raw_rvstyle'); os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, D)
from gen import COMMON
PROMPT = COMMON + (
    "The SECOND attached image is a frame from a running animation of this same character drawn in a slightly different, blurrier style. "
    "Copy its POSE EXACTLY: the same leg positions (which leg is forward and which is back, knee bends, foot heights), the same body lean and bob height, "
    "the same arm, sleeve and braid positions, the same position and size on the canvas. Redraw it cleanly in the exact pixel-art style of the FIRST image "
    "(same dot size, dark maroon-brown 1-pixel outline, colors, face with flat eyes and blush with 3 short pink strokes). LEGS: bare legs with pale skin (NO stockings, NO grey or dark tights even if the second image shows them), short white ankle socks with a small frill, brown sandals. "
    "She holds the staff upright in one hand with a perfectly STRAIGHT wooden shaft, and holds one small open moonflower (four white petals with a pale blue tint, "
    "the lower petal periwinkle blue) in the other hand in front of her chest, exactly where the second image has them. No effects, no sparkles, no shadow.")
args = sys.argv[1:]
step = int(args[args.index('--step') + 1]) if '--step' in args else 2
if '--at' in args:
    hh, mm = map(int, args[args.index('--at') + 1].split(':'))
    t = datetime.datetime.now().replace(hour=hh, minute=mm, second=0)
    while datetime.datetime.now() < t:
        time.sleep(30)
names = sorted(f[:-4] for f in os.listdir(SRC) if f.startswith('rv_') and f.endswith('.png'))[::step]
for attempt in range(6):
    todo = [n for n in names if not os.path.exists(os.path.join(OUT, n + '.png'))]
    if not todo:
        break
    live = []
    while todo or live:
        while todo and len(live) < 6:
            n = todo.pop(0); out = os.path.join(OUT, n + '.png')
            cmd = [EXE, 'gen', '--provider', 'codex', '--ref', MASTER, '--ref', os.path.join(SRC, n + '.png'), '--prompt', PROMPT,
                   '--transparent', '--chroma-key', 'green', '--decontam', 'auto', '--out', out, '--report', out[:-4] + '.json']
            live.append((n, subprocess.Popen(cmd, stdout=open(os.path.join(OUT, 'log_%s.txt' % n), 'w', encoding='utf-8'), stderr=subprocess.STDOUT)))
        for it in live[:]:
            if it[1].poll() is not None:
                live.remove(it); print(it[0], 'exit', it[1].returncode, flush=True)
        time.sleep(1)
    left = [n for n in names if not os.path.exists(os.path.join(OUT, n + '.png'))]
    print('left', left, flush=True)
    if not left:
        break
    time.sleep(600)
