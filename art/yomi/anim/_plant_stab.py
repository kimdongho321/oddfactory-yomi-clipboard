"""심기 프레임 흔들림 잡기(그림은 그대로, 위치·크기만): web/frames/pl_*.png 를 고친다. build_web.py 끝에서 부른다.
- 크기: 달고리 너비가 장면마다 198~246px로 달라 캐릭터가 커졌다 작아졌다 함 → 고리 너비를 기준(234px)에 맞춰 바닥 가운데 기준으로 확대·축소
- 좌우: 무릎 꿇고 가만히 있는 구간(22a~29c)에서 고리 가운데가 좌우로 16px씩 튐 → 같은 x로 맞춤"""
import os, re, json
import numpy as np
from PIL import Image
D = os.path.dirname(os.path.abspath(__file__)); WEB = os.path.join(D, 'web')
RING_W = 234; STILL_CX = 328; GROUND = 487
def ring(a):
    r, g, b, al = (a[..., i].astype(int) for i in range(4))
    gold = (al > 128) & (r > 200) & (g > 150) & (g < 215) & (b < 140)
    H, W = gold.shape; gold[:, :int(W * .38)] = False; gold[int(H * .5):] = False
    ys, xs = np.nonzero(gold)
    return xs.max() - xs.min(), xs.mean()
seq = json.loads(re.search(r'const SEQ=(\{.*?\});', open(os.path.join(WEB, 'frames.js'), encoding='utf-8').read()).group(1))['plant']
pl = [k for k in seq if k.startswith('pl_')]
still = pl[pl.index('pl_22a'):] if 'pl_22a' in pl else []
for k in pl:
    p = os.path.join(WEB, 'frames', k + '.png'); im = Image.open(p).convert('RGBA')
    w, cx = ring(np.asarray(im)); s = RING_W / w
    W = im.width; nw = round(W * s)
    big = im.resize((nw, nw), Image.LANCZOS)
    # 바닥선(GROUND)과 고리 가운데 x를 고정점으로 확대·축소
    fx = cx; tx = STILL_CX if k in still else cx
    ox = round(tx - fx * s); oy = round(GROUND - GROUND * s)
    out = Image.new('RGBA', im.size); out.alpha_composite(big, (0, 0), (max(0, -ox), max(0, -oy), max(0, -ox) + W - max(0, ox), max(0, -oy) + W - max(0, oy))) if False else None
    canvas = Image.new('RGBA', (W * 3, W * 3)); canvas.alpha_composite(big, (W + ox, W + oy))
    canvas.crop((W, W, 2 * W, 2 * W)).save(p)
    print(k, 'scale %.3f' % s, 'dx %d' % (tx - cx))
