"""얼굴 확대 점검 시트 + 머리색 통계. 사용: faces.py <출력> <이름...>"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__)); RAW = os.path.join(D, 'raw')
out, names = sys.argv[1], sys.argv[2:]
C, cols = 300, 7
rows = (len(names) + cols - 1) // cols
B = Image.new('RGB', (C * cols, C * rows), '#7d93b3'); d = ImageDraw.Draw(B)
font = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 18)
for i, n in enumerate(names):
    im = Image.open(os.path.join(RAW, n + '.png')).convert('RGBA'); a = np.asarray(im).astype(int)
    r, g, b, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    skin = (al > 200) & (r > 240) & (g > 215) & (g < 242) & (b > 195) & (b < 235) & (r - b > 12)
    ys, xs = np.nonzero(skin)
    cx, cy = int(np.median(xs)), int(np.median(ys))
    h = 230
    box = (cx - h, cy - h - 40, cx + h, cy + h - 40)
    cr = im.crop(box).resize((C, C), Image.NEAREST)
    x, y = (i % cols) * C, (i // cols) * C
    B.paste(cr, (x, y), cr); d.text((x + 4, y + 2), n, fill='white', font=font)
    hair = (al > 200) & (b > 225) & (r > 190) & (r < 250) & (b - g > 12) & (r - g > 4)
    print(n, 'hair', a[hair][:, :3].mean(0).round(0), int(hair.sum()), 'skin', a[skin][:, :3].mean(0).round(0))
B.save(os.path.join(D, out))
