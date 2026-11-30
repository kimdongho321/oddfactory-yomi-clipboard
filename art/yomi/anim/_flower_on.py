"""심기 프레임(raw_pvstyle/pv_XX, 꽃 없이 그린 것)에 같은 달바라기 그림 한 장(bg/flower_moon.png)을 같은 크기로 얹는다 → raw_pvflower/pv_XX.png
POS: 프레임 크기 대비 (x, y) = 줄기를 쥔 손 위치(쥔 점은 줄기 위에서 GRIP 비율 지점). 'g' = 땅에 심김(줄기 끝을 바닥선에)."""
import os, sys
from PIL import Image, ImageDraw
D = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(D, 'raw_pvstyle'); OUT = os.path.join(D, 'raw_pvflower'); os.makedirs(OUT, exist_ok=True)
FH = 0.14      # 꽃 전체(줄기 포함) 높이 = 프레임의 14%
GRIP = 0.50    # 손이 쥐는 곳: 꽃 위에서 50% 지점(꽃송이 바로 아래)
GROUND = 0.954
POS = {1: (0.48, 0.67), 4: (0.45, 0.62), 6: (0.49, 0.625), 8: (0.43, 0.63), 9: (0.45, 0.68), 11: (0.38, 0.75),
       13: (0.375, 0.85), 15: (0.36, 'g'), 17: (0.33, 'g'), 20: (0.30, 'g')}
if os.path.exists(os.path.join(OUT, 'pos.txt')):
    for line in open(os.path.join(OUT, 'pos.txt'), encoding='utf-8'):
        k, x, y = line.split(); POS[int(k)] = (float(x), y if y == 'g' else float(y))
def _num(v): return 0.89 if v == 'g' else v
for _k in range(1, 30):
    if _k in POS: continue
    lo = [x for x in POS if x < _k]; hi = [x for x in POS if x > _k]
    if not lo or not hi or min(hi) > 22: continue
    a, b = max(lo), min(hi); (xa, ya), (xb, yb) = POS[a], POS[b]
    t = (_k - a) / (b - a)
    POS[_k] = (xa + (xb - xa) * t, 'g' if ya == 'g' else (_num(ya) + (_num(yb) - _num(ya)) * t))
fl = Image.open(os.path.join(D, 'bg', 'flower_moon.png')).convert('RGBA')
fl = fl.crop(fl.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox())
for f in sorted(os.listdir(SRC)):
    if not (f.startswith('pv_') and f.endswith('.png')) or f.endswith('.raw.png'):
        continue
    k = int(f[3:5]); im = Image.open(os.path.join(SRC, f)).convert('RGBA'); W = im.width
    if k in POS:
        h = int(W * FH); w = int(fl.width * h / fl.height); s = fl.resize((w, h), Image.NEAREST)
        x, y = POS[k]
        top = int(GROUND * W - h) if y == 'g' else int(y * W - GRIP * h)
        im.alpha_composite(s, (int(x * W - w / 2), top))
    im.save(os.path.join(OUT, f))
# 확인 시트
ks = sorted(POS); C = 300
B = Image.new('RGB', (C * 5, C * 2), '#7d93b3'); d = ImageDraw.Draw(B)
for i, k in enumerate(ks):
    p = os.path.join(OUT, 'pv_%02d.png' % k)
    if os.path.exists(p):
        im = Image.open(p).convert('RGBA').resize((C, C), Image.LANCZOS); B.paste(im, ((i % 5) * C, (i // 5) * C), im); d.text(((i % 5) * C + 4, (i // 5) * C + 4), str(k), fill='black')
B.save(os.path.join(OUT, '_sheet.png'))
