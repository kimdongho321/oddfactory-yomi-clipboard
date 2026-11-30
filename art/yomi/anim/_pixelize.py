"""그림은 그대로 두고 도트만 기준 그림(idle_k0, 도트 약 10px) 수준으로 정리: 10px 칸마다 가장 많은 색 하나로 채우고 색 수를 줄인다.
사용: _pixelize.py <출력폴더> 이름... (raw/<이름>.png → <출력폴더>/<이름>.png)"""
import os, sys
import numpy as np
from PIL import Image
D = os.path.dirname(os.path.abspath(__file__)); RAW = os.path.join(D, 'raw')
CELL = 10
out = os.path.join(D, sys.argv[1]); os.makedirs(out, exist_ok=True)
for n in sys.argv[2:]:
    im = Image.open(os.path.join(RAW, n + '.png')).convert('RGBA'); W, H = im.size
    # 색 수를 줄인 뒤(48색) 칸마다 최빈색
    rgb = Image.new('RGB', im.size, (0, 0, 0)); rgb.paste(im, mask=im.getchannel('A'))
    q = rgb.quantize(48, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    idx = np.asarray(q); pal = np.array(q.getpalette()[:48 * 3]).reshape(-1, 3)
    al = np.asarray(im.getchannel('A'))
    gw, gh = W // CELL, H // CELL
    o = np.zeros((gh, gw, 4), 'uint8')
    for gy in range(gh):
        for gx in range(gw):
            a = al[gy * CELL:(gy + 1) * CELL, gx * CELL:(gx + 1) * CELL]
            if (a > 128).mean() < 0.5:
                continue
            c = idx[gy * CELL:(gy + 1) * CELL, gx * CELL:(gx + 1) * CELL][a > 128]
            o[gy, gx, :3] = pal[np.bincount(c).argmax()]; o[gy, gx, 3] = 255
    big = Image.fromarray(o, 'RGBA').resize((gw * CELL, gh * CELL), Image.NEAREST)
    res = Image.new('RGBA', (W, H)); res.paste(big, (0, 0))
    res.save(os.path.join(out, n + '.png')); print(n, flush=True)
