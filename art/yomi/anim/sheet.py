"""raw 프레임 점검 시트. 사용: sheet.py <출력이름> <프레임 이름...>"""
import os, sys
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(D, 'raw')
out, names = sys.argv[1], sys.argv[2:]
cols = min(6, len(names))
C = 400
rows = (len(names) + cols - 1) // cols
B = Image.new('RGB', (C * cols, C * rows), '#7d93b3')
d = ImageDraw.Draw(B)
font = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 20)
for i, n in enumerate(names):
    p = os.path.join(RAW, n + '.png')
    x, y = (i % cols) * C, (i // cols) * C
    if os.path.exists(p):
        im = Image.open(p).convert('RGBA')
        im = im.resize((C, C), Image.LANCZOS)
        B.paste(im, (x, y), im)
    d.line([x, y + int(C * 0.945), x + C, y + int(C * 0.945)], fill='#ffffff55')
    d.rectangle([x, y, x + C - 1, y + C - 1], outline='#44556a')
    d.text((x + 6, y + 4), n, fill='white', font=font)
B.save(os.path.join(D, out))
