"""(1) 꽃밭 대기 sway_mCL/sway_mCR 무릎을 맨살로, (2) 졸기 6장의 지팡이 머리를 기준(idle_k0) 지팡이로 지피티가 다시 그린 판.
결과: raw_kneefix/, raw_staff_gpt/ (원본 raw/ 는 건드리지 않음)"""
import os, subprocess, time
from PIL import Image
D = os.path.dirname(os.path.abspath(__file__))
EXE = os.path.expanduser(r'~\.claude\skills\sprite-gen\.venv\Scripts\sprite-gen.exe')
RAW = os.path.join(D, 'raw')
K = os.path.join(D, 'raw_kneefix'); S = os.path.join(D, 'raw_staff_gpt')
for p in (K, S): os.makedirs(p, exist_ok=True)
# 기준 지팡이 머리만 잘라 둔 참고 그림
staff_ref = os.path.join(S, '_staff_ref.png')
if not os.path.exists(staff_ref):
    a = Image.open(os.path.join(RAW, 'idle_k0.png')).convert('RGBA'); w = a.width
    bg = Image.new('RGBA', a.size, (255, 255, 255, 255)); bg.alpha_composite(a)
    bg.crop((0, int(w * .12), int(w * .4), int(w * .6))).save(staff_ref)
TAIL = " No effects, no shadow, keep the transparent-ready plain background."
KNEE = ("Edit the FIRST image. Keep EVERYTHING exactly the same (pose, face, hair, braids, clothes, staff, size and position, pixel style). "
        "Change ONLY her knees and lower legs where they show under the skirt: she is kneeling, so show only bare pale skin knees exactly like the SECOND image, "
        "with NO socks, NO stockings and NO shoes or sandals visible at all." + TAIL)
STAFF = ("Edit the FIRST image. Keep EVERYTHING exactly the same (pose, face, hair, braids, clothes, the staff's wooden shaft and its angle, size and position, pixel style). "
         "Change ONLY the ornate golden top of the staff: redraw it to match the SECOND image's staff top EXACTLY (same swirl shapes, same small center gem, "
         "same hanging tassels and charms, same size), placed at the same spot and tilted along the same shaft angle as in the first image." + TAIL)
jobs = []
for n in ('sway_mCL', 'sway_mCR'):
    jobs.append((os.path.join(K, n + '.png'), [os.path.join(RAW, n + '.png.raw.png'), os.path.join(RAW, 'look_k1.png.raw.png')], KNEE))
for n in ('doze_k1', 'doze_m12', 'doze_k2', 'doze_m23', 'doze_k3', 'doze_m31'):
    jobs.append((os.path.join(S, n + '.png'), [os.path.join(RAW, n + '.png.raw.png'), staff_ref], STAFF))
for attempt in range(3):
    todo = [j for j in jobs if not os.path.exists(j[0])]
    if not todo: break
    live = []
    while todo or live:
        while todo and len(live) < 6:
            out, refs, pr = todo.pop(0)
            cmd = [EXE, 'gen', '--provider', 'codex']
            for r in refs: cmd += ['--ref', r]
            cmd += ['--prompt', pr, '--transparent', '--chroma-key', 'green', '--decontam', 'auto', '--out', out, '--report', out[:-4] + '.json']
            live.append((out, subprocess.Popen(cmd, stdout=open(out[:-4] + '.log', 'w', encoding='utf-8'), stderr=subprocess.STDOUT)))
        for it in live[:]:
            if it[1].poll() is not None:
                live.remove(it); print(os.path.basename(it[0]), 'exit', it[1].returncode, flush=True)
        time.sleep(1)
print('left', [os.path.basename(j[0]) for j in jobs if not os.path.exists(j[0])])
