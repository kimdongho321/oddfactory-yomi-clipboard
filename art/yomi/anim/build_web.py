"""raw 프레임을 웹용(512px)으로 줄여 web/frames 에 넣고, 있는 프레임 목록을 web/frames.js 로 쓴다."""
import io, json, os
import numpy as np
from PIL import Image


def masks(a):
    r, g, b, al = (a[..., i].astype(int) for i in range(4))
    hair = (al > 200) & (b > 215) & (r > 185) & (r < 252) & (b - g > 8) & (r - g > 2) & (b >= r)
    skin = (al > 200) & (r > 240) & (g > 210) & (g < 244) & (b > 190) & (b < 238) & (r - b > 10)
    return hair, skin


def stats(a):
    return [(a[m][:, :3].mean(0), a[m][:, :3].std(0)) for m in masks(a)]


def unify(im, ref):
    """머리색·피부색의 평균과 퍼짐을 서 있는 기준 그림에 맞춘다(선·모양은 건드리지 않음)."""
    a = np.asarray(im).astype(float)
    for m, (rm, rs) in zip(masks(a), ref):
        if m.sum() < 500:
            continue
        px = a[m][:, :3]
        a[m, :3] = np.clip((px - px.mean(0)) * np.clip(rs / (px.std(0) + 1e-6), 0.7, 1.4) + rm, 0, 255)
    return Image.fromarray(a.round().astype('uint8'), 'RGBA')

D = os.path.dirname(os.path.abspath(__file__))
RAW, WEB = os.path.join(D, 'raw'), os.path.join(D, 'web')
os.makedirs(os.path.join(WEB, 'frames'), exist_ok=True)
SEQ = {
    # 떨어지는 동안 펄럭임 장면을 빠르게 반복(웅크린 자세 3바퀴 → 펴는 자세 2바퀴) 후 착지
    'enter': ['enter_k1', 'enter_f1a', 'enter_f1b', 'enter_f1c'] * 3 + ['enter_m12'] + ['enter_k2', 'enter_f2a', 'enter_f2b'] * 2 + ['enter_m23', 'enter_k3', 'enter_m34', 'enter_k4', 'enter_m4M', 'idle_k0'],
    'sit': ['idle_k0', 'sit_mM1', 'sit_k1', 'sit_m1D', 'doze_k1'],
    'doze': ['doze_k1', 'doze_m12', 'doze_k2', 'doze_m23', 'doze_k3', 'doze_m31'],
    'clapIn': ['idle_k0', 'clap_mM1'],
    'clap': ['clap_k1', 'clap_m12', 'clap_k2', 'clap_m21'],
    'blow': ['idle_k0', 'blow_mM1', 'blow_k1', 'blow_m12', 'blow_k2', 'blow_m23', 'blow_k3', 'blow_m3b', 'blow_k3b', 'blow_mbc', 'blow_k3c', 'blow_mc4a', 'blow_mc4', 'blow_mc4b', 'blow_m34', 'blow_k4', 'blow_m4M', 'idle_k0'],
    'kneel': ['idle_k0', 'kneel_mM1', 'kneel_k1', 'kneel_m1C', 'look_k1'],
    'sway': ['look_k1', 'sway_mCL', 'sway_kL', 'sway_mCL', 'look_k1', 'sway_mCR', 'sway_kR', 'sway_mCR'],
    'pick': ['look_k1', 'pick_mC1', 'pick_k1'],
    'plant': ['rs_08', 'plant_k1', 'plant_m12', 'plant_k2', 'plant_m2M', 'idle_k0'],
}
have = []
REF = stats(np.asarray(Image.open(os.path.join(RAW, 'idle_k0.png')).convert('RGBA')).astype(float))
for n in sorted({x for v in SEQ.values() for x in v if not x.startswith('rs_')}):
    p = os.path.join(RAW, n + '.png')
    if os.path.exists(os.path.join(D, 'raw_kneefix', n + '.png')):
        p = os.path.join(D, 'raw_kneefix', n + '.png')
    if os.path.exists(os.path.join(D, 'raw_dozefix', n + '.png')):  # 졸기: 다리 고정판(_doze_fix.py, 2026-11-30)
        p = os.path.join(D, 'raw_dozefix', n + '.png')
    if os.path.exists(os.path.join(D, 'raw_enterpix', n + '.png')):  # 도트 정리판 우선
        p = os.path.join(D, 'raw_enterpix', n + '.png')
    if not os.path.exists(p):
        continue
    im = Image.open(p).convert('RGBA')
    if n != 'idle_k0':
        im = unify(im, REF)
    im = im.resize((512, 512), Image.LANCZOS)
    im.save(os.path.join(WEB, 'frames', n + '.png'))
    have.append(n)
# 제미나이로 그린 프레임은 따로(web/frames_gemini), 미리보기에서 켜고 끌 수 있게
GEM = []
GD = os.path.join(D, 'raw_gemini'); os.makedirs(os.path.join(WEB, 'frames_gemini'), exist_ok=True)
for f in sorted(os.listdir(GD)):
    n = f[:-4]
    if f.endswith('.png') and not f.startswith('_') and '_gemini_src' not in n and not n.endswith('_cut'):
        im = unify(Image.open(os.path.join(GD, f)).convert('RGBA'), REF).resize((512, 512), Image.LANCZOS)
        im.save(os.path.join(WEB, 'frames_gemini', f)); GEM.append(n)
# 달리기는 제미나이 영상 자세를 지피티 그림체로 다시 그린 것(raw_rvstyle)만 쓴다(사용자 결정 2026-11-30)
RS = os.path.join(D, 'raw_rvstyle')
rs = sorted(f[:-4] for f in os.listdir(RS) if f.startswith('rv_') and f.endswith('.png') and not f.endswith('.raw.png')) if os.path.isdir(RS) else []
for n in rs:
    im = unify(Image.open(os.path.join(RS, n + '.png')).convert('RGBA'), REF).resize((512, 512), Image.LANCZOS)
    im.save(os.path.join(WEB, 'frames', 'rs' + n[2:] + '.png')); have.append('rs' + n[2:])
SEQ['run'] = ['rs' + n[2:] for n in rs]
# 달리다 꽃 심기(제미나이 영상 자세 → 지피티 그림체, raw_pvstyle): 발바닥을 같은 바닥선에 맞춤
PV = os.path.join(D, 'raw_pvflower'); PV_USE = ['01', '04', '06', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17', '18', '19', '20', '21', '22', '22a', '22m', '22c', '23', '24', '25', '26', '27', '28', '29', '29a', '29m', '29c']
pl = []
for k in PV_USE:
    p2 = os.path.join(PV, 'pv_%s.png' % k)
    if not os.path.exists(p2):
        p2 = os.path.join(PV, '_v4', 'pv_%s.png' % k)  # 새 판이 나오기 전엔 이전 판
    if not os.path.exists(p2):
        continue
    im = Image.open(p2).convert('RGBA'); bb = im.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox()
    o = Image.new('RGBA', im.size); o.alpha_composite(im, (0, 1196 - bb[3]))
    unify(o, REF).resize((512, 512), Image.LANCZOS).save(os.path.join(WEB, 'frames', 'pl_%s.png' % k)); have.append('pl_%s' % k); pl.append('pl_%s' % k)
SEQ['plantKneel'] = ['rs_08'] + pl + ([] if 'pl_29c' in pl else ['plant_m2M']) + ['idle_k0']  # 무릎 꿇고 심기(이전 판, 비교용)
# 달리다 넘어지며 꽃 심기(사용자 결정 2026-11-30): 제미나이 영상(plant_fall3) 자세 → 지피티 그림체(raw_pfstyle). 공중 장면(13,14)은 바닥에서 띄운 채
# 무릎 꿇은 뒤부터는 영상 자세 대신 기존 무릎 꿇기 그림(kneel_k1)을 고친 pk_XX(_pf_kneel.py) → kneel_k1 → kneel_mM1 → idle_k0 (영상 자세는 무릎 꿇은 키가 서 있는 키보다 커짐, 사용자 지적 2026-11-30)
PF = os.path.join(D, 'raw_pfstyle'); PF_USE = ['pf_10', 'pf_12', 'pf_13', 'pf_14', 'pf_15', 'pr_16', 'pe_17', 'pr_27', 'pr_29', 'pm_a', 'pm_b', 'pk_33', 'pn_a', 'pn_b']; PF_AIR = {13: 33, 14: 33}
PF_HEAD = json.load(open(os.path.join(PF, '_head.json'), encoding='utf-8')) if os.path.exists(os.path.join(PF, '_head.json')) else {}
# 머리 가운데 x 목표(원본 1254칸): 엎드린 동안 한 자리, 무릎 꿇기 그림(머리 x≈608) 쪽으로 천천히
PF_HX = {'LIE': 600, 'pm_b': 606, '10': 604, '12': 602, '13': 601, '14': 600, '15': 600, '16': 600, '17': 600, '20': 600, '24': 600, '27': 602, '29': 605, '31': 608, 'pk_33': 610}
# 달리기(rs_08) 머리는 기준의 0.925라, 넘어지는 동안 1.0까지 천천히 키움(갑자기 커지지 않게)
PF_TS = {'10': .94, '12': .955, '13': .97, '14': .98, '15': .99}
WIDE = 1881
# (크기 배율, 지금 달고리 가로, 목표 달고리 가로) - 엎드린 장면(달고리 0.97)에 비해 커 보이던 두 장을 줄이고, 가로 축을 엎드림(409)→서 있기(447)로 천천히
PF_ADJ = {'pn_a': (0.91, 380, 380), 'pn_b': (0.95, 380, 380), 'pm_b': (0.97 * 0.99 / 1.03, 460, 425), 'pk_33': (0.95 * 0.99 / 1.05, 456, 433)}  # 사용자 지적: 앞 장면보다 커 보임 → 더 줄이되 머리끝 키가 앞 장면보다 내려가지 않게(pm_b 0.97, pk_33 0.95)
# 사용자 지시: 일어나는 중간 2·네발의 손을 중간 1(pm_a)의 손 높이(697)로 올림(731→697), 이후 무릎 꿇기까지 천천히 바닥으로
PF_DY = {'pm_b': 34, 'pk_33': 34, 'pn_a': 22, 'pn_b': 10}
pf = []
for nm in PF_USE:
    k = int(nm[3:5]) if nm[3:5].isdigit() else 30; key = str(k) if nm.startswith('pf_') else nm
    p2 = os.path.join(PF, nm + '.png')
    if not os.path.exists(p2):
        continue
    im = Image.open(p2).convert('RGBA'); bb = im.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox()
    # 크기 맞춤: 달고리로 잰 비율(_scale.json)만큼 몸 바닥 가운데를 기준으로 키움. 키우면 칸을 넘으므로 1.5배 넓은 칸(WIDE)에 담는다(웹에서 .wide로 같은 배율 표시)
    # 머리 맞춤(_head.json, _pf_measure.py로 잼): 머리 크기를 기준과 같게(f), 머리 가운데 x를 구간별 목표(PF_HX)에 고정, 발/몸 바닥은 바닥선
    LIE = nm in ('pl4', 'pm_a') or nm[:3] in ('pr_', 'pe_')  # 엎드린 구간(_pf_lie.py): 기준 pl0에서 고쳐 그린 것이라 모두 같은 배율·같은 자리(pl0 기준)
    if LIE:
        key = 'LIE'; bb = bb if nm == 'pm_a' else Image.open(os.path.join(PF, 'pl4.png')).getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox()  # pm_a는 자기 바닥으로(16px 떠 있었음)
    h = PF_HEAD.get(key); f = PF_TS.get(key, 1.0) / h['s'] if h else 1.0
    big = im.resize((round(im.width * f), round(im.height * f)), Image.LANCZOS)
    hx = h['cx'] if h else (bb[0] + bb[2]) / 2
    tx = PF_HX.get(key, hx) + (WIDE - 1254) / 2
    if nm.startswith('pf_') and k in PF_AIR:  # 공중: 머리 높이는 원래 장면 그대로(바닥선 기준으로 옮김)
        oy = round((h['cy'] + PF_AIR[k]) + (WIDE - 58 - 1196) - h['cy'] * f)
    else:
        oy = round(WIDE - 58 - bb[3] * f)
    o = Image.new('RGBA', (WIDE, WIDE)); o.alpha_composite(big, (round(tx - hx * f), oy))
    if nm in PF_ADJ:  # 달고리로 잰 크기·가로 위치 보정(웹 768칸 기준): 바닥선·달고리 가로를 축으로 줄이고 옮김
        m, rx, tx2 = PF_ADJ[nm]; k2 = WIDE / 768; gy = WIDE - 58
        sm = o.resize((round(WIDE * m), round(WIDE * m)), Image.LANCZOS); o = Image.new('RGBA', (WIDE, WIDE)); o.alpha_composite(sm, (round(rx * k2 - rx * k2 * m + (tx2 - rx) * k2), round(gy - gy * m)))
    if nm in PF_DY:  # 위로 올림(웹 768칸 px): 앞 장면 손 높이에 맞춤
        o2 = Image.new('RGBA', (WIDE, WIDE)); o2.alpha_composite(o, (0, -round(PF_DY[nm] * WIDE / 768))); o = o2
    unify(o, REF).resize((768, 768), Image.LANCZOS).save(os.path.join(WEB, 'frames', nm + '.png')); have.append(nm); pf.append(nm)
# 낮은 무릎 꿇기(정좌, _pf_seiza.py): 키를 머리끝 기준으로 서 있기의 83~85%로. kneel_k1(94%)를 고쳐 그린 것이라 칸·배율이 같아 발 기준(ks0)으로 그대로 맞춤
KS = ['ks_35', 'ks_37', 'ks0', 'ks_up']; ks = []
if os.path.exists(os.path.join(PF, 'ks0.png')):
    kb = Image.open(os.path.join(PF, 'ks0.png')).getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox()
    for nm in KS:
        p2 = os.path.join(PF, nm + '.png')
        if os.path.exists(p2):
            o = Image.new('RGBA', (1254, 1254)); o.alpha_composite(Image.open(p2).convert('RGBA'), (0, 1196 - kb[3]))
            unify(o, REF).resize((512, 512), Image.LANCZOS).save(os.path.join(WEB, 'frames', nm + '.png')); have.append(nm); ks.append(nm)
SEQ['plant'] = ['rs_08'] + pf + (ks or ['kneel_k1']) + ['kneel_mM1', 'idle_k0'] if pf else SEQ['plantKneel']
# 글 선택 중: 지팡이 휘두르기(1회) → 별가루 뿌리기(반복). 제미나이 영상 → 지피티 그림체(raw_twstyle). 09~15는 달고리 반전이라 뺌(사용자 결정 2026-11-30)
TW = os.path.join(D, 'raw_twstyle'); TW_SWING = [3, 5, 7, 17, 19, 21]; TW_SPRINKLE = [28, 30, 32, 34]
def _tw(ks):
    out = []
    for k in ks:
        p2 = os.path.join(TW, 'tw_%02d.png' % k)
        if not os.path.exists(p2):
            continue
        im = Image.open(p2).convert('RGBA'); bb = im.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox()
        o = Image.new('RGBA', im.size); o.alpha_composite(im, (0, 1196 - bb[3]))
        unify(o, REF).resize((512, 512), Image.LANCZOS).save(os.path.join(WEB, 'frames', 'tw_%02d.png' % k)); have.append('tw_%02d' % k); out.append('tw_%02d' % k)
    return out
SEQ['twirl'] = _tw(TW_SWING); SEQ['sprinkle'] = _tw(TW_SPRINKLE)
# 글 선택 중 달빛 비추기(_moon_raise.py, 2026-11-30): 서 있는 그림을 고쳐 그린 것이라 칸·배율 같음, 발을 바닥선(1196)에 맞춤
MN = os.path.join(D, 'raw_moon'); mn = []
for nm in ['lm_1', 'lm_2', 'lm_3', 'sv_1', 'sv_2', 'sv_3', 'sv_4', 'sm_m01', 'sm_m12', 'sm_m23a', 'sm_m23b', 'sm_m24', 'sw0', 'sw_1', 'sw_2', 'sw_3', 'sw_4', 'sw_5', 'sw_6']:
    p2 = os.path.join(MN, nm + '.png')
    if os.path.exists(p2):
        im = Image.open(p2).convert('RGBA'); bb = im.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox()
        o = Image.new('RGBA', im.size); o.alpha_composite(im, (0, 1196 - bb[3]))
        unify(o, REF).resize((512, 512), Image.LANCZOS).save(os.path.join(WEB, 'frames', nm + '.png')); have.append(nm); mn.append(nm)
SEQ['moonUp'] = ['idle_k0'] + [n for n in mn if n == 'lm_1'] + [n for n in mn if n == 'lm_2']
SEQ['moonHold'] = [n for n in mn if n in ('lm_2', 'lm_3')] if 'lm_2' in mn else []
SEQ['saveSwirl'] = [n for n in ['sw0', 'sw_1', 'sw_2', 'sw_3', 'sw_4', 'sw_5', 'sw_6', 'sw_1', 'sw_2', 'sw_3', 'sw_4', 'sw_5', 'sw_6'] if n in mn] if 'sw0' in mn else []
SEQ['saveBloom'] = [n for n in ['sm_m01', 'sv_1', 'sm_m12', 'sv_2', 'sm_m23a', 'sm_m23b', 'sv_3', 'sm_m23b', 'sm_m23a', 'sv_2', 'sm_m24', 'sv_4'] if n in mn] if all(n in mn for n in ('sv_1', 'sv_2', 'sv_3', 'sv_4')) else []
# 길게 눌러 옮길 때 볼 당김(_cheek_pull.py): 서 있는 그림을 고친 것이라 칸·배율 같음
CK = os.path.join(D, 'raw_cheek'); ck = []
for nm in ['ck_L', 'ck_R', 'ck_La', 'ck_Lb', 'ck_Ra', 'ck_Rb', 'ck_Lm', 'ck_Rm', 'ck_Lab', 'ck_Rab']:
    p2 = os.path.join(CK, nm + '.png')
    if os.path.exists(p2):
        im = Image.open(p2).convert('RGBA'); bb = im.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox()
        o = Image.new('RGBA', im.size); o.alpha_composite(im, (0, 1196 - bb[3]))
        unify(o, REF).resize((512, 512), Image.LANCZOS).save(os.path.join(WEB, 'frames', nm + '.png')); have.append(nm); ck.append(nm)
SEQ['cheek'] = ck
SEQ['cheekL'] = [n for n in ck if n.startswith('ck_L')]  # 앱에는 왼쪽 볼 당김만
BG = os.path.join(D, 'bg')
for src, dst, crop in (('flower_moon.png' if os.path.exists(os.path.join(D, 'bg', 'flower_moon.png')) else 'flower_bud.png', 'flower.png', True),):
    p = os.path.join(BG, src)
    if not os.path.exists(p):
        continue
    im = Image.open(p).convert('RGBA')
    if crop:  # 꽃은 줄기 바닥을 맞추기 위해 그림이 있는 범위만 남긴다
        im = im.crop(im.getchannel('A').point(lambda a: 255 if a > 40 else 0).getbbox())
        im.thumbnail((256, 512), Image.LANCZOS)
    else:
        im = im.resize((1024, 1024), Image.LANCZOS)
    im.save(os.path.join(WEB, dst))
extra = [f for f in ('flower.png', 'flower_open.png') if os.path.exists(os.path.join(WEB, f))]
io.open(os.path.join(WEB, 'frames.js'), 'w', encoding='utf-8').write('const SEQ=%s;\nconst HAVE=%s;\nconst EXTRA=%s;\nconst GEM=%s;\n' % (json.dumps(SEQ), json.dumps(have), json.dumps(extra), json.dumps(GEM)))
print(len(have), 'frames;', {k: '%d/%d' % (sum(x in have for x in v), len(v)) for k, v in SEQ.items()}, extra)
