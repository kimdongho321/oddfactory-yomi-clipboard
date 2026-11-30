"""졸기 프레임의 지팡이 머리를 기준 그림(idle_k0)의 지팡이 머리 하나로 교체한 비교판(raw_staff_swap/). 원본 raw/는 그대로.
1) 지팡이 머리 = 가장 왼쪽 금색 덩어리에서 넓혀 이은 금색 + 그 테두리
2) 기준 머리를 회전·크기·위치를 바꿔 가며 대상 프레임 머리와 가장 많이 겹치는 자리를 찾음
3) 대상의 옛 머리를 지우고(뒤가 투명인 곳만 투명, 머리카락 위는 기준 머리로 덮임) 기준 머리를 얹음"""
import os, sys
import numpy as np
from PIL import Image, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)); RAW = os.path.join(D, 'raw')
OUT = os.path.join(D, 'raw_staff_swap'); os.makedirs(OUT, exist_ok=True)


def grow(m, k):
    return np.asarray(Image.fromarray((m * 255).astype('uint8')).filter(ImageFilter.MaxFilter(k))) > 0


def label(m):
    """간단한 4-이웃 연결 성분(union-find 대신 BFS)"""
    H, W = m.shape; lab = np.zeros((H, W), int); n = 0
    for y0, x0 in zip(*np.nonzero(m)):
        if lab[y0, x0]: continue
        n += 1; st = [(y0, x0)]; lab[y0, x0] = n
        while st:
            y, x = st.pop()
            for yy, xx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                if 0 <= yy < H and 0 <= xx < W and m[yy, xx] and not lab[yy, xx]:
                    lab[yy, xx] = n; st.append((yy, xx))
    return lab, n


def head_mask(a, xmax):
    r, g, b, al = (a[..., i].astype(int) for i in range(4))
    gold = (al > 200) & (r > 200) & (g > 140) & (g < 230) & (b < 160) & (r - b > 70)
    gold[:, xmax:] = False
    sm = np.asarray(Image.fromarray((gold * 255).astype('uint8')).resize((gold.shape[1] // 4, gold.shape[0] // 4), Image.BOX)) > 40
    sm = grow(sm, 3)
    lab, n = label(sm)
    ys, xs = np.nonzero(sm); i = np.argmin(xs); keep = lab == lab[ys[i], xs[i]]
    keep = np.asarray(Image.fromarray((keep * 255).astype('uint8')).resize((gold.shape[1], gold.shape[0]), Image.NEAREST)) > 0
    g2 = gold & grow(keep, 9)
    dark = (al > 200) & (r < 100) & (g < 40) & (b < 40)
    return g2, (grow(g2, 29) & dark) | g2


def place(src, M, ang, sc, dx, dy, cx, cy, size):
    im = Image.fromarray(src)
    im = im.rotate(ang, resample=Image.NEAREST, center=(cx, cy), translate=(dx, dy))
    if sc != 1:
        big = im.resize((round(size * sc), round(size * sc)), Image.NEAREST)
        o = Image.new(im.mode, (size, size)); off = round(cx - cx * sc), round(cy - cy * sc)
        o.paste(big, off); im = o
    return np.asarray(im)


ref = np.asarray(Image.open(os.path.join(RAW, 'idle_k0.png')).convert('RGBA'))
W = ref.shape[1]
rg, rfull = head_mask(ref, int(W * .36))
ys, xs = np.nonzero(rfull); cx, cy = xs.mean(), ys.mean()
sprite = ref.copy(); sprite[~rfull] = 0
Image.fromarray(sprite).save(os.path.join(OUT, '_ref_head.png'))
names = sys.argv[1:] or ['doze_k1', 'doze_m12', 'doze_k2', 'doze_m23', 'doze_k3', 'doze_m31']
for n in names:
    a = np.asarray(Image.open(os.path.join(RAW, n + '.png')).convert('RGBA'))
    tg, tfull = head_mask(a, int(W * .36))
    S = 4; tgs = tg[::S, ::S]; best = None
    gm = (sprite[..., 3] > 0) & ~((sprite[..., 0] < 120))  # 기준 머리의 금색만
    ty, tx = np.nonzero(tg); tcx, tcy = tx.mean(), ty.mean()
    for ang in np.arange(-30, 31, 3):
        for sc in (0.85, 0.92, 1.0, 1.08, 1.16):
            base = place((gm * 255).astype('uint8'), None, ang, sc, 0, 0, cx, cy, W) > 0
            by, bx = np.nonzero(base)
            if len(bx) == 0: continue
            ox, oy = tcx - bx.mean(), tcy - by.mean()
            for ddx in range(-24, 25, 8):
                for ddy in range(-24, 25, 8):
                    sh = np.roll(np.roll(base, int(oy + ddy), 0), int(ox + ddx), 1)[::S, ::S]
                    iou = (sh & tgs).sum() / ((sh | tgs).sum() + 1)
                    if best is None or iou > best[0]: best = (iou, ang, sc, int(ox + ddx), int(oy + ddy))
    iou, ang, sc, ox, oy = best
    # 세밀 조정
    for ddx in range(-6, 7, 2):
        for ddy in range(-6, 7, 2):
            base = place((gm * 255).astype('uint8'), None, ang, sc, 0, 0, cx, cy, W) > 0
            sh = np.roll(np.roll(base, oy + ddy, 0), ox + ddx, 1)
            v = (sh & tg).sum() / ((sh | tg).sum() + 1)
            if v > iou: iou, best = v, (v, ang, sc, ox + ddx, oy + ddy)
    _, ang, sc, ox, oy = best
    sp = place(sprite, None, ang, sc, 0, 0, cx, cy, W); sp = np.roll(np.roll(sp, oy, 0), ox, 1)
    o = a.copy()
    old = grow(tfull, 9) & (sp[..., 3] == 0)
    # 막대가 끊기지 않게: 새 머리 아래쪽(아래 15%)과 나무 막대 색은 지우지 않고 원래 그림을 남김
    sy = np.nonzero(sp[..., 3] > 0)[0]; cut = int(sy.min() + (sy.max() - sy.min()) * .85)
    old[cut:] = False
    r_, g_, b_ = (a[..., i].astype(int) for i in range(3))
    old &= ~((r_ > 90) & (r_ < 200) & (g_ > 40) & (g_ < 130) & (b_ < 100) & (r_ - g_ > 30))
    o[old] = 0  # 옛 머리 중 새 머리로 안 덮이는 곳은 지움
    m = sp[..., 3] > 0; o[m] = sp[m]
    Image.fromarray(o).save(os.path.join(OUT, n + '.png'))
    print(n, 'iou %.2f ang %d sc %.2f' % (iou, ang, sc), flush=True)
