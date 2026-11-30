import io, re
s = io.open('gen.py', encoding='utf-8').read()
assert 'FACEREF' not in s
s = s.replace("\n\ndef job(name):", '''
# 다른 장의 얼굴을 그대로 따라 그리는 키
FACEREF = {'doze_k1': 'doze_m12'}
FACEREF_TXT = ("The SECOND attached image is the next frame of this dozing animation. Copy its FACE exactly: the same sleepy closed eyes (soft downward curves), the same small mouth, the same blush, "
               "the same pose of sitting with knees hugged and the same clothes and braids. Change only this: the head is fully upright (a little higher than in the second image, not drooping), "
               "and the staff passes BEHIND her head: hidden behind her cheek and hair, never drawn across or cutting into the face or cheek. "
               "Style, colors and face rules come from the FIRST image only. No effects, no shadow.")


def job(name):''')
s = s.replace("""    if name in LEGSET:""", """    if name in FACEREF:
        cmd += ['--ref', os.path.join(RAW, FACEREF[name] + '.png.raw.png')]
        prompt = COMMON + FACEREF_TXT
    elif name in LEGSET:""")
io.open('gen.py', 'w', encoding='utf-8').write(s)
print('ok')
