"""넘어지기 장면(raw_pfstyle/pf_XX)의 머리 크기·위치를 서 있는 기준(idle_k0) 머리와 모양 맞추기로 잰다 → raw_pfstyle/_head.json
머리 = 연보라 머리카락 + 남색 머리띠(얼굴 표정·팔다리와 상관없이 비교적 같은 모양). 크기 비율·기울기·머리 가운데 좌표(원본 1254 칸 기준)."""
import json, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.signal import fftconvolve
D = os.path.dirname(os.path.abspath(__file__)); PF = os.path.join(D, 'raw_pfstyle'); R = 4


def feat(p):
    a = np.asarray(Image.open(p).convert('RGBA')).astype(int); r, g, b, al = (a[..., i] for i in range(4))
    hair = (al > 128) & (b > 200) & (r > 175) & (b - g > 8) & (b >= r)
    band = (al > 128) & (b > 110) & (r < 120) & (g < 110) & (b - r > 30)
    m = hair * 1.0 + band * 1.0
    return np.asarray(Image.fromarray((m * 255).astype('uint8')).resize((a.shape[1] // R, a.shape[0] // R), Image.BILINEAR)) / 255.


idle = feat(os.path.join(D, 'raw', 'idle_k0.png'))
X0, Y0, X1, Y1 = 420, 330, 850, 760  # 기준 머리 칸(원본 좌표)
T = idle[Y0 // R:Y1 // R, X0 // R:X1 // R]
CX, CY = (X0 + X1) / 2, (Y0 + Y1) / 2


def match(F):
    best = (-1, 1, 0, 0, 0)
    for s in np.arange(0.70, 1.42, 0.025):
        for th in range(-45, 46, 5):
            t = ndimage.rotate(ndimage.zoom(T, s, order=1), th, reshape=True, order=1)
            if t.shape[0] >= F.shape[0] or t.shape[1] >= F.shape[1]:
                continue
            t2 = t - t.mean(); c = fftconvolve(F, t2[::-1, ::-1], mode='valid')
            y, x = np.unravel_index(c.argmax(), c.shape)
            win = F[y:y + t.shape[0], x:x + t.shape[1]]
            sc = c[y, x] / ((t2 * t2).sum() ** .5 * (((win - win.mean()) ** 2).sum() ** .5 + 1e-6))
            if sc > best[0]:
                best = (sc, s, th, (x + t.shape[1] / 2) * R, (y + t.shape[0] / 2) * R)
    return best


ks = sorted(int(f[3:5]) for f in os.listdir(PF) if f.startswith('pf_') and f.endswith('.png') and not f.endswith('.raw.png'))
out = {'_note': '머리 크기 비율(s, 1=기준)·기울기(rot)·머리 가운데(cx,cy, 원본 1254칸). score는 맞춤 정도(0.5 아래면 의심)', 'ref': [CX, CY]}
for k in ks:
    sc, s, th, x, y = match(feat(os.path.join(PF, 'pf_%02d.png' % k)))
    out[str(k)] = {'s': round(float(s), 3), 'rot': th, 'cx': round(float(x)), 'cy': round(float(y)), 'score': round(float(sc), 2)}
    print(k, out[str(k)], flush=True)
json.dump(out, open(os.path.join(PF, '_head.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
