import io, re
s = io.open('gen.py', encoding='utf-8').read()

# 손: 벙어리장갑처럼 단순하게
s = s.replace("Hands, when visible, have 4 fingers (3 fingers + 1 thumb). ",
              "Hands, when visible, are small simple rounded mitten-like pixel hands: one thumb bump and the rest of the fingers drawn as one rounded mass (never 5 fingers, never detailed knuckles). ")

def setkey(k, txt):
    global s
    pat = re.compile(r"^    '%s': .*$" % re.escape(k), re.M)
    line = "    %r: %r," % (k, txt)
    if pat.search(s):
        s = pat.sub(lambda m: line, s, count=1)
    else:
        s = s.replace("}\n# 중간 프레임", line + "\n}\n# 중간 프레임", 1)

FL = ("one small moonflower that is fully OPEN and upright: four rounded white petals with a pale sky-blue tint (the lower petal a deeper periwinkle blue), "
      "a tiny blue center with short stamen lines, the flower face looking up and out, on a short straight dark green stem")
PIX = " Crisp true pixel art with chunky pixels and clean dot clusters, no smooth gradients or blur on the face."
DOZE_FACE = (" FACE: eyes squeezed shut as cute '> <' shapes (each eye a small sideways V of dark pixels), a tiny open mouth with a small pink tongue tip sticking out, "
             "the mouth drawn with clear pixel detail (dark outline, darker inside, pink tongue), blush ovals under the eyes.")
SIT = ("she sits on the ground line with her knees pulled up to her chest, both arms hugging her knees, the staff leaning against her shoulder on the left of the picture and held inside the hug; "
       "the staff passes BEHIND her head: it is hidden behind her cheek and hair and never drawn across or cutting into the face or cheek; braids resting on the ground, ")
setkey('doze_k1', SIT + "dozing with the head upright." + DOZE_FACE + PIX)
setkey('doze_k2', SIT + "dozing: the whole head drooping forward and down a little (about a quarter head-height lower than upright, the same head angle)." + DOZE_FACE + PIX)
setkey('doze_k3', SIT + "dozing deeply: the whole head sunk down and forward so the chin touches the top of her knees (lower than normal but the same face angle: the face still fully visible, the cheek still puffs out on the left of the picture), ahoge drooping." + DOZE_FACE + PIX)

# 후 불기
setkey('blow_k1', "she crouches down low on the ground line and bends her upper body far forward so her head and shoulders lean over her knees, scooping with both hands cupped together just in front of her feet on the left of the picture (short arms, the hands reach the ground because the body leans down, not because the arms get longer), hands empty, the staff leaning against her shoulder on the left of the picture, eyes soft and open looking down at her hands, small closed smile.")
setkey('blow_k2', "she is still crouching on the ground line and lifts both cupped hands up close in front of her chin (hands empty, palms up, simple mitten hands), the staff leaning against her shoulder on the left of the picture, she takes a breath: cheeks puffed up full of air, lips pressed closed, eyes looking at her hands.")
setkey('blow_k3b', "she is still crouching on the ground line and blows HARD toward her hands and up to the upper left: her head and upper body push forward, lips pushed out in a small round 'o', cheeks half deflated, eyes squeezed shut, both cupped hands raised a little higher in front of her face (hands empty), hair and ahoge pushed back slightly, the staff leaning against her shoulder on the left of the picture.")
setkey('blow_k3c', "she is still crouching on the ground line at the end of a long blow: her body leans back a little, lips still a tiny 'o' with the last of the air, cheeks flat, eyes opening halfway and looking up to the upper right where the flower flew, both hands opened up high above her face as if releasing something (hands empty), the staff leaning against her shoulder on the left of the picture.")

# 달리기: 벌림 → 모임 → 반대로 벌림 → 모임
RUN = ("a quick cute toddler run toward the LEFT of the picture: the staff carried diagonally over one shoulder with both hands, the very long white sleeves covering the hands almost completely and flapping back like soft flags, "
       "body leaning forward, braids streaming back toward the right of the picture. LEG SHADING: the FAR leg (skin, sock, sandal) is drawn only slightly darker with a soft grey-lavender tint (NOT pink, NOT brown), the NEAR leg in normal light colors. ")
setkey('run_k1', RUN + "CONTACT pose: legs spread wide apart, the LIGHTER near leg reaches far forward to the left with its heel touching the ground line, the DARKER far leg stretched far back behind her with its toes just off the ground. Eyes open, happy open mouth.")
TROT = ("a quick cute toddler trot toward the LEFT of the picture, holding the staff upright in one hand and holding up " + FL + " carefully in the other hand in front of her chest, the long sleeves covering most of the hands, "
        "body leaning forward, braids and sleeves streaming back toward the right of the picture. LEG SHADING: the FAR leg is drawn only slightly darker with a soft grey-lavender tint (NOT pink, NOT brown), the NEAR leg in normal light colors. ")
setkey('trot_k1', TROT + "CONTACT pose: legs spread wide apart, the LIGHTER near leg reaches forward to the left with its heel touching the ground line, the DARKER far leg stretched back behind her. Eyes open, happy smile.")
setkey('pick_k1', "she kneels on the ground line and has just picked " + FL + ": she holds it up by the stem in one hand in front of her face, looking at it with sparkling happy eyes and an open smile, the staff in the crook of her other arm on the left of the picture. STAFF SIDE: the staff stays on the LEFT side of the picture, its gold head up at the upper left.")
setkey('plant_k1', "she crouches down low on the ground line and plants " + FL + " into the ground in front of her on the left of the picture, pushing its stem into the ground with both hands, the staff leaning against her shoulder on the left of the picture, eyes focused, small determined mouth.")

# 다리 배치는 k1 을 바탕으로 글로 못박음(눈은 따로 지정)
PASS = "PASSING pose: legs come TOGETHER under her body, NOT spread apart: the %s leg is straight down under her hips with its foot on or just above the ground line right below her body, the %s leg is bent with its knee raised forward in front of her at hip height, its foot tucked up next to the other shin; her body is at its highest point."
SPLIT = "CONTACT pose: legs spread wide apart, the %s leg reaches far forward to the left with its heel touching the ground line, the %s leg stretched far back behind her."
LS = {
    'run_k2': ('run_k1', PASS % ('LIGHTER near', 'DARKER far'), "eyes half closed (sleepy half-lids, the start of a blink)."),
    'run_k3': ('run_k1', SPLIT % ('DARKER far', 'LIGHTER near'), "eyes fully closed as happy upward curves (a blink)."),
    'run_k4': ('run_k1', PASS % ('DARKER far', 'LIGHTER near'), "eyes open again, normal."),
    'trot_k2': ('trot_k1', PASS % ('LIGHTER near', 'DARKER far'), "eyes half closed (the start of a blink)."),
    'trot_k3': ('trot_k1', SPLIT % ('DARKER far', 'LIGHTER near'), "eyes fully closed as happy upward curves (a blink)."),
    'trot_k4': ('trot_k1', PASS % ('DARKER far', 'LIGHTER near'), "eyes open again, normal."),
}
s = re.sub(r"^LEGSET = \{.*\}$", "LEGSET = " + repr({k: (v[0], v[1] + " EYES (this is the only face change from the second image): " + v[2]) for k, v in LS.items()}), s, count=1, flags=re.M)
s = s.replace("keep the head, face, hair, long sleeves covering the hands,", "keep the head, hair, long sleeves covering the hands,")
s = re.sub(r"^SWAP = \{.*\}$", "SWAP = {}", s, count=1, flags=re.M)

# 중간 프레임 목록
s = s.replace("'blow_m34': ('blow_k3', 'blow_k4')", "'blow_m3b': ('blow_k3', 'blow_k3b'), 'blow_mbc': ('blow_k3b', 'blow_k3c'), 'blow_m34': ('blow_k3c', 'blow_k4')")
assert "'blow_mbc'" in s
s = s.replace("MID_EXTRA = {", """MID_EXTRA = {
    'blow_m12': " FACE for this in-between: she has NOT started blowing yet: calm soft open eyes looking at her hands, small closed smile, cheeks normal (not puffed), lips not pursed.",
    'doze_m12': " Keep the dozing face of the second and third images ('> <' squeezed eyes, tiny open mouth with a pink tongue tip). The staff stays behind the head, never across the face.",
    'doze_m23': " Keep the dozing face of the second and third images ('> <' squeezed eyes, tiny open mouth with a pink tongue tip). The staff stays behind the head, never across the face.",
    'doze_m31': " Keep the dozing face of the second and third images ('> <' squeezed eyes, tiny open mouth with a pink tongue tip). The staff stays behind the head, never across the face.",
    'sit_m1D': " The staff stays behind the head, never across the face.",""", 1)
io.open('gen.py', 'w', encoding='utf-8').write(s)
print('ok')
