"""등장 낙하 장면을 그림은 그대로 두고 도트만 서 있는 기준 그림(idle_k0) 수준으로 정리 → raw_enterpix/ (원본 raw/는 그대로)"""
import os, subprocess, time
D = os.path.dirname(os.path.abspath(__file__)); RAW = os.path.join(D, 'raw')
EXE = os.path.expanduser(r'~\.claude\skills\sprite-gen\.venv\Scripts\sprite-gen.exe')
OUT = os.path.join(D, 'raw_enterpix'); os.makedirs(OUT, exist_ok=True)
NAMES = ['enter_k1', 'enter_f1a', 'enter_f1b', 'enter_f1c', 'enter_m12', 'enter_k2', 'enter_f2a', 'enter_f2b', 'enter_m23']
PROMPT = ("Edit the FIRST image. Do NOT change anything about the drawing: same pose, same face and expression, same hair and braids, same clothes, same staff, "
          "same moon ring, same position and size on the canvas, same colors. ONLY clean up the pixel art so it matches the SECOND image's pixel quality: "
          "the same chunky dot size, crisp dark maroon-brown 1-pixel outlines on every edge, flat cel colors with only 1-2 shading tones, no soft gradients, "
          "no blur, no anti-aliasing, no stray noisy pixels. No effects, no shadow.")
for attempt in range(4):
    todo = [n for n in NAMES if not os.path.exists(os.path.join(OUT, n + '.png'))]
    if not todo:
        break
    live = []
    while todo or live:
        while todo and len(live) < 6:
            n = todo.pop(0); out = os.path.join(OUT, n + '.png')
            cmd = [EXE, 'gen', '--provider', 'codex', '--ref', os.path.join(RAW, n + '.png.raw.png'), '--ref', os.path.join(RAW, 'idle_k0.png.raw.png'),
                   '--prompt', PROMPT, '--transparent', '--chroma-key', 'green', '--decontam', 'auto', '--out', out, '--report', out[:-4] + '.json']
            live.append((n, subprocess.Popen(cmd, stdout=open(out[:-4] + '.log', 'w', encoding='utf-8'), stderr=subprocess.STDOUT)))
        for it in live[:]:
            if it[1].poll() is not None:
                live.remove(it); print(it[0], 'exit', it[1].returncode, flush=True)
        time.sleep(1)
    left = [n for n in NAMES if not os.path.exists(os.path.join(OUT, n + '.png'))]
    print('left', left, flush=True)
    if not left:
        break
    time.sleep(600)
