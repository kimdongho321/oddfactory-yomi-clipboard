"""요미 모션 프레임 생성. 사용: gen.py keys | gen.py mids | gen.py one <이름...>"""
import json, os, subprocess, sys, time
D = os.path.dirname(os.path.abspath(__file__))
MASTER = os.path.join(D, '..', 'candidates', 'hairfix_a.png')
RAW = os.path.join(D, 'raw')
POSE_RUN = os.path.join(D, '..', 'ref', 'pose_run.png')
POSE_SIT = os.path.join(D, '..', 'ref', 'pose_sit.png')
POSE_KNEEL = os.path.join(D, '..', 'ref', 'pose_kneel.png')
os.makedirs(RAW, exist_ok=True)
EXE = os.path.expanduser(r'~\.claude\skills\sprite-gen\.venv\Scripts\sprite-gen.exe')
COMMON = (
    "The FIRST attached image is the approved standing sprite of my pixel-art game character. Redraw this exact character in a new pose for ONE animation frame. "
    "Keep EXACTLY the same as the first image: the true pixel-art style with the same pixel (dot) size, the same dark maroon-brown 1-pixel stair-stepped outline, every color "
    "(very pale lavender hair with a soft violet band on the lower bangs and near-white highlights, pale skin, muted gold ornaments, indigo headband, bow and skirt, white robe), "
    "the same head size and face: big round head turned slightly toward the left of the picture, only the cheek on the left of the picture puffing out from under a straight side lock of hair "
    "while the right side of the face is covered by the long side hair with a round gold earring; flat eyes with NO white sclera (dark band on top, violet, lighter lilac band below, one white sparkle); "
    "a pink blush oval under each eye that touches the eye outline, with 3 short darker-pink strokes; tiny ':3' mouth; small ahoge; two long braids with indigo ribbons and fluffy ends; "
    "the ornate gold crescent-moon ring always floating upright behind her head; white priestess robe with very wide long sleeves; tiny baby-like body only 2 heads tall with stub legs, white socks, brown sandals; "
    "the long gold staff with a cloud-swirl head. Hands, when visible, are small simple rounded mitten-like pixel hands: one thumb bump and the rest of the fingers drawn as one rounded mass (never 5 fingers, never detailed knuckles). "
    "Same character scale as the first image (same head size in pixels) on a square canvas, and the same ground line for the feet unless the pose says she is in the air. "
    "Her whole body takes part in the motion (head tilt, torso lean, knees, sleeves, braids and skirt follow with a little delay), not just one arm. "
    "HEAD RULE (most important): the head is never turned to another direction. In every frame it keeps exactly the same three-quarter angle, face outline and hair silhouette as the first image: "
    "the puffed cheek sticks out on the LEFT side of the picture below the straight side lock, the RIGHT side of the face stays covered by the long side hair with the earring, both eyes keep the same spacing and size. "
    "To look somewhere she only moves her pupils or tilts the whole head a little; she never faces the right of the picture and never shows a front-on round face. "
    "No new accessories, no text, no effects, no sparkles, no shadow. Do not add any extra dark lines around the eyes. Pose for this frame: ")
KEYS = {
    'idle_k0': "exactly the same standing pose as the first image, nothing changed.",
    # 등장: 달빛을 타고 내려와 착지
    'enter_k1': "she is floating high in the air (feet about one head-height above the ground line), curled up small like a sleeping baby: knees tucked up, both arms hugging the staff against her chest, eyes closed in happy curves, head bowed. FALLING FROM THE SKY: strong upward air flow from the fall, so her long sleeves billow and flap upward, the skirt hem flares up and ripples (still covering properly, no underwear shown), her hair and bangs are lifted and streaming upward, both braids fly up high above her shoulders, the ribbons flutter.",
    'enter_k2': "she is still in the air (feet about half a head-height above the ground line), uncurling: legs stretching down with toes pointed, one arm holding the staff upright beside her, the other sleeve spread out for balance, eyes half open and sleepy. FALLING FROM THE SKY: strong upward air flow from the fall, so her long sleeves billow and flap upward, the skirt hem flares up and ripples (still covering properly, no underwear shown), her hair and bangs are lifted and streaming upward, both braids fly up high above her shoulders, the ribbons flutter.",
    'enter_k3': "she has just touched down: both feet on the ground, knees deeply bent in a small squat, body leaning a little forward, staff planted on the ground in one hand, the other sleeve out to the side, braids and sleeve ends still lifted in the air from the fall, eyes open and a little surprised.",
    'enter_k4': "she straightens up from the landing: knees almost straight, body upright with a slight backward lean, staff held upright in one hand, free sleeve lowering, braids settling down, a relieved soft smile with eyes closed in happy curves.",
    # 텍스트 드래그: 궁금해서 들여다봄
    'drag_k1': "she notices something to the right of the picture: head tilted toward the right, eyes looking to the right, body still upright, one sleeve lifting slightly, staff still leaning on her shoulder.",
    'drag_k2': "she leans her whole upper body toward the right of the picture on tiptoe (toes still touching the ground line), curious: the head keeps its usual angle and is only carried along by the leaning body, pupils glancing to the right, eyes wide and round, one sleeve raised up to her mouth, the staff held upright in her other hand, braids swinging to the left.",
    'drag_k3': "she holds the staff with both hands and points its cloud-swirl head toward the right of the picture at chest height, like carefully following something with it; body leaning forward to the right, knees slightly bent, feet on the ground line, the head keeps its usual angle with pupils glancing to the right, mouth a small 'o', braids hanging.",
    # 저장: 지팡이로 땅을 짚어 꽃을 피움
    'save_k1': "she lifts the staff high with both hands above her head, standing on tiptoe, body stretched up, sleeves sliding down her short arms, eyes looking up at the staff head, braids lifted a little.",
    'save_k2': "she brings the staff down and taps its bottom end on the ground in front of her right foot: both hands on the staff, knees bent, body leaning forward over it, eyes closed in concentration, braids and sleeves swinging forward.",
    'save_k3': "she crouches down low beside the planted staff (one hand still holding it), the other hand reaching down with the sleeve toward the ground at the right of the picture as if gently patting the bare ground there (draw NO plant, sprout, flower or any object on the ground), head tilted, eyes soft and open looking down at the ground on the right, braids pooling on the ground.",
    'save_k4': "she stands back up halfway with both sleeves pressed together in front of her chest in a delighted pose, staff tucked in the crook of her arm, body bouncing up on tiptoe, eyes closed in happy curves with a bigger smile, braids bouncing.",
    # 운석: 뛰어올라 지팡이를 내리쳐 별빛을 부름
    'star_k1': "wind-up: she crouches low with both hands gripping the staff horizontally near her waist, body twisted toward the left of the picture, head lowered with determined eyes looking toward the upper right, braids and sleeves dragging behind.",
    'star_k2': "she jumps up (feet about half a head-height above the ground line), swinging the staff upward: both hands raise the staff diagonally above her left shoulder, body arching back, legs tucked, sleeves and braids streaming downward, eyes looking up.",
    'star_k3': "top of the jump (feet about one head-height above the ground line): she holds the staff straight up above her head with both arms fully raised, body stretched, wide sleeves flared open like wings, braids flying up to the sides, eyes closed, mouth open in a small shout.",
    'star_k4': "coming down (feet about half a head-height above the ground line): she swings the staff forward and down so its cloud-swirl head points to the lower right of the picture, body leaning forward, one leg forward, sleeves and braids trailing up and back, the head keeps its usual angle with pupils glancing to the lower right, eyes open and focused.",
    'star_k5': "landed: feet on the ground in a wide small stance, knees bent, staff head pointing down to the lower right of the picture with both hands, body leaning forward after the swing, sleeves and braids swinging forward past her, the head keeps its usual angle with pupils glancing to where the staff points.",
    # 달려오기 등장: 화면 오른쪽에서 왼쪽으로 총총 달려와 멈춤(얼굴 방향과 같은 쪽)
    'run_k1': 'a quick cute toddler run toward the LEFT of the picture: the staff carried diagonally over one shoulder with both hands, the very long white sleeves covering the hands almost completely and flapping back like soft flags, body leaning forward, braids streaming back toward the right of the picture. LEG SHADING: the FAR leg (skin, sock, sandal) is drawn only slightly darker with a soft grey-lavender tint (NOT pink, NOT brown), the NEAR leg in normal light colors. CONTACT pose: legs spread wide apart, the LIGHTER near leg reaches far forward to the left with its heel touching the ground line, the DARKER far leg stretched far back behind her with its toes just off the ground. Eyes open, happy open mouth.',
    'run_k2': "a quick cute toddler trot toward the LEFT of the picture. Up position: both feet off the ground (lowest foot about a quarter head-height above the ground line), her FAR leg swinging forward with the knee raised, her NEAR leg kicked back behind her, body leaning forward, the staff carried diagonally over one shoulder with both hands, braids and sleeves lifted and streaming back toward the right of the picture, eyes open and eager, small open smiling mouth. LEG SHADING: draw the FAR leg (its skin, sock and sandal) only slightly darker (a soft grey-lavender shadow tint of the same white sock and pale skin, NOT pink, NOT brown), as if in shadow behind the body, and the NEAR leg in normal light colors, so the two legs are always easy to tell apart. SLEEVES: her white sleeves are very long and wide, hanging well past her hands so they cover the hands almost completely (only small fingertips show where she grips), the long sleeve ends flapping back in the wind like soft flags.",
    'run_k3': "a quick cute toddler trot toward the LEFT of the picture. Contact with the OTHER foot: now the other foot is in front, reaching forward to the left and touching the ground line, the first foot lifted behind her, body leaning forward, the staff carried diagonally over one shoulder with both hands, braids and sleeves streaming back toward the right of the picture, eyes open and eager, small open smiling mouth.",
    'run_k4': "a quick cute toddler trot toward the LEFT of the picture. Up position with the OTHER knee: both feet off the ground (lowest foot about a quarter head-height above the ground line), the other knee raised up in front, the first foot kicked back behind her, body leaning forward, the staff carried diagonally over one shoulder with both hands, braids and sleeves lifted and streaming back toward the right of the picture, eyes open and eager, small open smiling mouth.",
    'stop_k1': "she brakes hard after running toward the left of the picture: both feet planted on the ground line close together, body leaning back, knees bent, the staff held upright in front of her with both hands, braids and wide sleeves swinging forward toward the LEFT of the picture past her body from the momentum, eyes squeezed shut as '> <', mouth open.",
    'stop_k2': "she has stopped and bounces back up a little: standing upright on the ground line, body leaning very slightly forward, the staff resting on her shoulder like the standing pose, braids and sleeves swinging back toward the right of the picture, eyes open, happy little smile.",
    'sit_k1': 'she is halfway sitting down: knees bent deeply, bottom lowering toward the ground, one hand reaching down behind her, the staff held against her shoulder, sleepy half-closed eyes.',
    'doze_k1': "she sits on the ground line with her knees pulled up to her chest, both arms hugging her knees, the staff leaning against her shoulder on the left of the picture and held inside the hug; the staff passes BEHIND her head: it is hidden behind her cheek and hair and never drawn across or cutting into the face or cheek; braids resting on the ground, dozing with the head upright. FACE: eyes squeezed shut as cute '> <' shapes (each eye a small sideways V of dark pixels), a tiny open mouth with a small pink tongue tip sticking out, the mouth drawn with clear pixel detail (dark outline, darker inside, pink tongue), blush ovals under the eyes. Crisp true pixel art with chunky pixels and clean dot clusters, no smooth gradients or blur on the face.",
    'doze_k2': "she sits on the ground line with her knees pulled up to her chest, both arms hugging her knees, the staff leaning against her shoulder on the left of the picture and held inside the hug; the staff passes BEHIND her head: it is hidden behind her cheek and hair and never drawn across or cutting into the face or cheek; braids resting on the ground, dozing: the whole head drooping forward and down a little (about a quarter head-height lower than upright, the same head angle). FACE: eyes squeezed shut as cute '> <' shapes (each eye a small sideways V of dark pixels), a tiny open mouth with a small pink tongue tip sticking out, the mouth drawn with clear pixel detail (dark outline, darker inside, pink tongue), blush ovals under the eyes. Crisp true pixel art with chunky pixels and clean dot clusters, no smooth gradients or blur on the face.",
    'doze_k3': "she sits on the ground line with her knees pulled up to her chest, both arms hugging her knees, the staff leaning against her shoulder on the left of the picture and held inside the hug; the staff passes BEHIND her head: it is hidden behind her cheek and hair and never drawn across or cutting into the face or cheek; braids resting on the ground, dozing deeply: the whole head sunk down and forward so the chin touches the top of her knees (lower than normal but the same face angle: the face still fully visible, the cheek still puffs out on the left of the picture), ahoge drooping. FACE: eyes squeezed shut as cute '> <' shapes (each eye a small sideways V of dark pixels), a tiny open mouth with a small pink tongue tip sticking out, the mouth drawn with clear pixel detail (dark outline, darker inside, pink tongue), blush ovals under the eyes. Crisp true pixel art with chunky pixels and clean dot clusters, no smooth gradients or blur on the face.",
    'clap_k1': 'she claps happily: standing on the ground line, the staff stands planted on the ground beside her leaning on her shoulder, both hands apart in front of her chest with sleeves swinging open, bouncing a little on her toes, eyes closed in big happy curves, open laughing mouth.',
    'clap_k2': 'she claps happily: standing on the ground line, the staff stands planted on the ground beside her leaning on her shoulder, both palms pressed together in a clap in front of her chest, sleeves meeting, knees slightly bent, eyes closed in big happy curves, open laughing mouth.',
    'blow_k1': 'she crouches down low on the ground line and bends her upper body far forward so her head and shoulders lean over her knees, scooping with both hands cupped together just in front of her feet on the left of the picture (short arms, the hands reach the ground because the body leans down, not because the arms get longer), hands empty, the staff leaning against her shoulder on the left of the picture, eyes soft and open looking down at her hands, small closed smile.',
    'blow_k2': 'she is still crouching on the ground line and lifts both cupped hands up close in front of her chin (hands empty, palms up, simple mitten hands), the staff leaning against her shoulder on the left of the picture, she takes a breath: cheeks puffed up full of air, lips pressed closed, eyes looking at her hands.',
    'blow_k3': "she is still crouching on the ground line and blows gently: lips pushed forward in a tiny round 'o', cheeks puffed, both cupped hands opening and lifting up a little in front of her face (hands empty), the staff leaning against her shoulder, eyes closed.",
    'blow_k4': 'she stands up on the ground line with both hands pressed together in prayer in front of her chest, the staff leaning against her shoulder, eyes closed, gentle peaceful smile, like making a quiet wish.',
    'kneel_k1': 'she is going down onto her knees: knees bending, one knee touching the ground, upper body leaning a little forward, the staff held against her shoulder, eyes looking down at the ground on the left of the picture.',
    'look_k1': 'she kneels on the ground line sitting back on her heels, upper body upright, both hands resting together on her lap, the staff lying against her shoulder in the crook of one arm, braids resting on the ground, looking down toward the ground in front of her on the left of the picture with a happy dreamy face, eyes open, warm happy smile with a small open mouth, upper body perfectly upright.',
    'look_blink': 'she kneels on the ground line sitting back on her heels, upper body upright, both hands resting together on her lap, the staff lying against her shoulder in the crook of one arm, braids resting on the ground, looking down toward the ground in front of her on the left of the picture with a happy dreamy face, eyes closed in a quick blink (simple closed curves), warm happy smile, upper body perfectly upright.',
    'sway_kL': 'she kneels on the ground line sitting back on her heels, upper body upright, both hands resting together on her lap, the staff lying against her shoulder in the crook of one arm, braids resting on the ground, looking down toward the ground in front of her on the left of the picture with a happy dreamy face, eyes open, warm happy smile, the upper body and head tilted gently toward the LEFT of the picture (a small sway, about 6 degrees), hips and knees not moving.',
    'sway_kR': 'she kneels on the ground line sitting back on her heels, upper body upright, both hands resting together on her lap, the staff lying against her shoulder in the crook of one arm, braids resting on the ground, looking down toward the ground in front of her on the left of the picture with a happy dreamy face, eyes open, warm happy smile, the upper body and head tilted gently toward the RIGHT of the picture (a small sway, about 6 degrees, the head keeps its usual angle), hips and knees not moving.',
    'pick_k1': 'she kneels on the ground line and has just picked one small moonflower that is fully OPEN and upright: four rounded white petals with a pale sky-blue tint (the lower petal a deeper periwinkle blue), a tiny blue center with short stamen lines, the flower face looking up and out, on a short straight dark green stem: she holds it up by the stem in one hand in front of her face, looking at it with sparkling happy eyes and an open smile, the staff in the crook of her other arm on the left of the picture. STAFF SIDE: the staff stays on the LEFT side of the picture, its gold head up at the upper left.',
    'trot_k1': 'a quick cute toddler trot toward the LEFT of the picture, holding the staff upright in one hand and holding up one small moonflower that is fully OPEN and upright: four rounded white petals with a pale sky-blue tint (the lower petal a deeper periwinkle blue), a tiny blue center with short stamen lines, the flower face looking up and out, on a short straight dark green stem carefully in the other hand in front of her chest, the long sleeves covering most of the hands, body leaning forward, braids and sleeves streaming back toward the right of the picture. LEG SHADING: the FAR leg is drawn only slightly darker with a soft grey-lavender tint (NOT pink, NOT brown), the NEAR leg in normal light colors. CONTACT pose: legs spread wide apart, the LIGHTER near leg reaches forward to the left with its heel touching the ground line, the DARKER far leg stretched back behind her. Eyes open, happy smile.',
    'trot_k2': 'a quick cute toddler trot toward the LEFT of the picture, holding the staff upright in one hand and holding up one small pale sky-blue bell-shaped moonflower with a thin dark navy stem carefully in the other hand in front of her chest, body leaning forward, braids and sleeves streaming back toward the right of the picture, happy smile, up position: both feet off the ground (about a quarter head-height above the ground line), her FAR leg swinging forward with the knee raised, her NEAR leg kicked back behind her. LEG SHADING: draw the FAR leg (its skin, sock and sandal) only slightly darker (a soft grey-lavender shadow tint of the same white sock and pale skin, NOT pink, NOT brown), as if in shadow behind the body, and the NEAR leg in normal light colors, so the two legs are always easy to tell apart. SLEEVES: her white sleeves are very long and wide, hanging well past her hands so they cover the hands almost completely (only small fingertips show where she grips), the long sleeve ends flapping back in the wind like soft flags.',
    'trot_k3': 'a quick cute toddler trot toward the LEFT of the picture, holding the staff upright in one hand and holding up one small pale sky-blue bell-shaped moonflower with a thin dark navy stem carefully in the other hand in front of her chest, body leaning forward, braids and sleeves streaming back toward the right of the picture, happy smile, contact with the OTHER foot: the other foot now in front touching the ground line, the first foot lifted behind her.',
    'trot_k4': 'a quick cute toddler trot toward the LEFT of the picture, holding the staff upright in one hand and holding up one small pale sky-blue bell-shaped moonflower with a thin dark navy stem carefully in the other hand in front of her chest, body leaning forward, braids and sleeves streaming back toward the right of the picture, happy smile, up position with the OTHER knee raised: both feet off the ground (about a quarter head-height above the ground line).',
    'plant_k1': 'she crouches down low on the ground line and plants one small moonflower that is fully OPEN and upright: four rounded white petals with a pale sky-blue tint (the lower petal a deeper periwinkle blue), a tiny blue center with short stamen lines, the flower face looking up and out, on a short straight dark green stem into the ground in front of her on the left of the picture, pushing its stem into the ground with both hands, the staff leaning against her shoulder on the left of the picture, eyes focused, small determined mouth.',
    'plant_k2': 'she is still crouching on the ground line, gently patting the ground in front of her on the left of the picture with one hand (draw NO flower or plant), the other hand on her knee, the staff leaning against her shoulder, eyes closed in happy curves, big smile. STAFF SIDE: the staff stays on the LEFT side of the picture exactly like in the first image (its gold head up at the upper left), leaning against her shoulder on the left of the picture; it never moves to the right side.',
    'blow_k3b': "she stays crouched down LOW in a deep squat on the ground line exactly like the crouch before (knees fully bent, bottom down near her heels, she does NOT stand up) and blows HARD toward her hands and up to the upper left: her head and upper body push forward, lips pushed out in a small round 'o', cheeks half deflated, eyes squeezed shut, both cupped hands raised a little higher in front of her face (hands empty), hair and ahoge pushed back slightly, the staff leaning against her shoulder on the left of the picture.",
    'blow_k3c': "she is still crouching on the ground line at the end of a long blow: her body leans back a little, lips still a tiny 'o' with the last of the air, cheeks flat, eyes opening halfway and looking up to the upper right where the flower flew, both hands opened up high above her face as if releasing something (hands empty), the staff leaning against her shoulder on the left of the picture.",
}
# 중간 프레임: (앞, 뒤). 'M' = 스탠딩
MIDS = {
    'blow_mc4': ('blow_k3c', 'blow_m34'), 'blow_mc4a': ('blow_k3c', 'blow_mc4'), 'blow_mc4b': ('blow_mc4', 'blow_m34'),
    'enter_m12': ('enter_k1', 'enter_k2'), 'enter_m23': ('enter_k2', 'enter_k3'), 'enter_m34': ('enter_k3', 'enter_k4'), 'enter_m4M': ('enter_k4', 'idle_k0'),
    'drag_mM1': ('idle_k0', 'drag_k1'), 'drag_m12': ('drag_k1', 'drag_k2'), 'drag_m23': ('drag_k2', 'drag_k3'),
    'save_mM1': ('idle_k0', 'save_k1'), 'save_m12': ('save_k1', 'save_k2'), 'save_m23': ('save_k2', 'save_k3'), 'save_m34': ('save_k3', 'save_k4'), 'save_m4M': ('save_k4', 'idle_k0'),
    'run_m12': ('run_k1', 'run_k2'), 'run_m23': ('run_k2', 'run_k3'), 'run_m34': ('run_k3', 'run_k4'), 'run_m41': ('run_k4', 'run_k1'),
    'stop_mR1': ('run_k2', 'stop_k1'), 'stop_m12': ('stop_k1', 'stop_k2'), 'stop_m2M': ('stop_k2', 'idle_k0'),
    'sit_mM1': ('idle_k0', 'sit_k1'),
    'sit_m1D': ('sit_k1', 'doze_k1'),
    'doze_m12': ('doze_k1', 'doze_k2'),
    'doze_m23': ('doze_k2', 'doze_k3'),
    'doze_m31': ('doze_k3', 'doze_k1'),
    'clap_mM1': ('idle_k0', 'clap_k1'),
    'clap_m12': ('clap_k1', 'clap_k2'),
    'clap_m21': ('clap_k2', 'clap_k1'),
    'blow_mM1': ('idle_k0', 'blow_k1'),
    'blow_m12': ('blow_k1', 'blow_k2'),
    'blow_m23': ('blow_k2', 'blow_k3'),
    'blow_m3b': ('blow_k3', 'blow_k3b'), 'blow_mbc': ('blow_k3b', 'blow_k3c'), 'blow_m34': ('blow_k3c', 'blow_k4'),
    'blow_m4M': ('blow_k4', 'idle_k0'),
    'kneel_mM1': ('idle_k0', 'kneel_k1'),
    'kneel_m1C': ('kneel_k1', 'look_k1'),
    'sway_mCL': ('look_k1', 'sway_kL'),
    'sway_mCR': ('look_k1', 'sway_kR'),
    'pick_mC1': ('look_k1', 'pick_k1'),
    'trot_mP1': ('pick_k1', 'trot_k1'),
    'trot_m12': ('trot_k1', 'trot_k2'),
    'trot_m23': ('trot_k2', 'trot_k3'),
    'trot_m34': ('trot_k3', 'trot_k4'),
    'trot_m41': ('trot_k4', 'trot_k1'),
    'plant_mT1': ('trot_k2', 'plant_k1'),
    'plant_m12': ('plant_k1', 'plant_k2'),
    'plant_m2M': ('plant_k2', 'idle_k0'),
    'star_mM1': ('idle_k0', 'star_k1'), 'star_m12': ('star_k1', 'star_k2'), 'star_m23': ('star_k2', 'star_k3'), 'star_m34': ('star_k3', 'star_k4'), 'star_m45': ('star_k4', 'star_k5'), 'star_m5M': ('star_k5', 'idle_k0'),
}
MID = ("the SECOND and THIRD attached images are two consecutive animation frames of this same character (second = earlier, third = later). Draw the single in-between frame at exactly the halfway moment of the movement "
       "from the second to the third: every body part (head, torso, arms, staff, legs, feet height, sleeves, braids) is halfway between its two positions, and the expression is halfway too. "
       "Do not copy either frame; the pose must be visibly different from both, about equally. Style, size, colors and face rules come from the FIRST image only.")

MID_EXTRA = {
    'blow_mc4': ' She is coming down from the raised-arms pose: arms lowered to shoulder height and moving in toward her chest, the staff tilting from raised back toward upright, knees half straightened (rising from the squat), mouth relaxing.',
    'blow_mc4a': ' Arms still high but starting to come down, sleeves falling, knees still bent, staff starting to lower.',
    'blow_mc4b': ' Hands almost together in front of her chest, knees almost straight, staff nearly upright.',
    'enter_m12': ' She is still falling: sleeves, skirt hem, hair and braids flutter strongly upward from the air flow, in a flapping position between the two images (not a copy of either).',
    'enter_m23': ' She is about to land: sleeves, skirt hem, hair and braids are still lifted and fluttering upward from the fall, starting to come down.',
    'blow_m12': " FACE for this in-between: she has NOT started blowing yet: calm soft open eyes looking at her hands, small closed smile, cheeks normal (not puffed), lips not pursed.",
    'doze_m12': " Keep the dozing face of the second and third images ('> <' squeezed eyes, tiny open mouth with a pink tongue tip). The staff stays behind the head, never across the face.",
    'doze_m23': " Keep the dozing face of the second and third images ('> <' squeezed eyes, tiny open mouth with a pink tongue tip). The staff stays behind the head, never across the face.",
    'doze_m31': " Keep the dozing face of the second and third images ('> <' squeezed eyes, tiny open mouth with a pink tongue tip). The staff stays behind the head, never across the face.",
    'sit_m1D': " The staff stays behind the head, never across the face.",
    'star_m34': " In this in-between she is still near the top of the jump (feet almost one head-height above the ground line): the staff has only swung halfway, so it is held out HORIZONTALLY in front of her at head height with its cloud-swirl head pointing to the right of the picture (not yet down), arms stretched forward, body just starting to lean forward, legs still tucked, sleeves and braids lifting up behind her; the staff passes BELOW her chin so the whole face and mouth stay visible.",
}

# 다리 바꾼 짝: 앞 그림을 그대로 두고 다리만 반대로
SWAP = {}
SWAP_TXT = ("The SECOND attached image is the previous running frame of this character. Copy it EXACTLY (same head, face, hair, arms, long sleeves covering the hands, staff, flower, braids, body lean, height above the ground, position on the canvas) "
            "and change ONLY the legs: swap which leg is in front. In the second image the NEAR leg (the one closer to the viewer, drawn on top) and the FAR leg (partly hidden behind it) have certain positions; "
            "now the leg that was stepping forward goes back behind her and the leg that was behind comes forward, mirrored in timing, like the next step of a run cycle. "
            "In the second image the FAR leg is drawn one shade darker. Keep that shading on the same leg: now the DARKER (far) leg must be the one that is forward/raised in front, and the LIGHTER (near) leg must be the one behind her, drawn overlapping in front of the darker leg where they cross. Make the swap clearly readable. Style, colors and face rules come from the FIRST image only. No effects, no shadow.")

# 다리 위치를 글로 못박고 앞 장의 윗몸을 그대로 쓰는 장
LEGSET = {'run_k2': ('run_k1', 'PASSING pose: legs come TOGETHER under her body, NOT spread apart: the LIGHTER near leg is straight down under her hips with its foot on or just above the ground line right below her body, the DARKER far leg is bent with its knee raised forward in front of her at hip height, its foot tucked up next to the other shin; her body is at its highest point. EYES (this is the only face change from the second image): eyes half closed (sleepy half-lids, the start of a blink).'), 'run_k3': ('run_k1', 'CONTACT pose: legs spread wide apart, the DARKER far leg reaches far forward to the left with its heel touching the ground line, the LIGHTER near leg stretched far back behind her. EYES (this is the only face change from the second image): eyes fully closed as happy upward curves (a blink).'), 'run_k4': ('run_k1', 'PASSING pose: legs come TOGETHER under her body, NOT spread apart: the DARKER far leg is straight down under her hips with its foot on or just above the ground line right below her body, the LIGHTER near leg is bent with its knee raised forward in front of her at hip height, its foot tucked up next to the other shin; her body is at its highest point. EYES (this is the only face change from the second image): eyes open again, normal.'), 'trot_k2': ('trot_k1', 'PASSING pose: legs come TOGETHER under her body, NOT spread apart: the LIGHTER near leg is straight down under her hips with its foot on or just above the ground line right below her body, the DARKER far leg is bent with its knee raised forward in front of her at hip height, its foot tucked up next to the other shin; her body is at its highest point. EYES (this is the only face change from the second image): eyes half closed (the start of a blink).'), 'trot_k3': ('trot_k1', 'CONTACT pose: legs spread wide apart, the DARKER far leg reaches far forward to the left with its heel touching the ground line, the LIGHTER near leg stretched far back behind her. EYES (this is the only face change from the second image): eyes fully closed as happy upward curves (a blink).'), 'trot_k4': ('trot_k1', 'PASSING pose: legs come TOGETHER under her body, NOT spread apart: the DARKER far leg is straight down under her hips with its foot on or just above the ground line right below her body, the LIGHTER near leg is bent with its knee raised forward in front of her at hip height, its foot tucked up next to the other shin; her body is at its highest point. EYES (this is the only face change from the second image): eyes open again, normal.')}
LEGSET_TXT = ("The SECOND attached image is the previous frame of this running character, where the FAR leg is drawn slightly darker (grey-lavender shadow tint) than the NEAR leg. "
              "Draw the NEXT frame of the run: keep the head, hair, long sleeves covering the hands, staff, flower, braids and body lean exactly like the second image, keep the same leg shading (the darker leg stays the far leg), and set the legs like this: ")

# 다른 장의 얼굴을 그대로 따라 그리는 키
FACEREF = {'doze_k1': 'doze_m12'}
FACEREF_TXT = ("The SECOND attached image is the next frame of this dozing animation. Copy its FACE exactly: the same sleepy closed eyes (soft downward curves), the same small mouth, the same blush, "
               "the same pose of sitting with knees hugged and the same clothes and braids. Change only this: the head is fully upright (a little higher than in the second image, not drooping), "
               "The STAFF must stay fully drawn exactly like the second image: its wooden shaft runs diagonally from her hugged hands up past the LEFT side of her face to the ornate top, the whole shaft visible; "
               "the shaft passes just OUTSIDE the cheek outline (beside the cheek, with a small gap), never drawn across or cutting into the face or cheek. Do not remove or hide the shaft. "
               "Style, colors and face rules come from the FIRST image only. No effects, no shadow.")


def job(name):
    out = os.path.join(RAW, name + '.png')
    cmd = [EXE, 'gen', '--provider', 'codex', '--ref', MASTER]
    if name in FACEREF:
        cmd += ['--ref', os.path.join(RAW, FACEREF[name] + '.png.raw.png')]
        prompt = COMMON + FACEREF_TXT
    elif name in LEGSET:
        src, txt = LEGSET[name]
        cmd += ['--ref', os.path.join(RAW, src + '.png.raw.png')]
        prompt = LEGSET_TXT + txt + " Style, colors and face rules come from the FIRST image only. No effects, no shadow."
    elif name in SWAP:
        cmd += ['--ref', os.path.join(RAW, SWAP[name] + '.png.raw.png')]
        prompt = SWAP_TXT
    elif name in KEYS:
        prompt = COMMON + KEYS[name]
        pr = {'doze': POSE_SIT, 'sit_': POSE_SIT, 'look': POSE_KNEEL, 'sway': POSE_KNEEL}.get(name[:4])
        if pr:
            cmd += ['--ref', pr]
            prompt = ("The SECOND attached image is only a loose pose reference; do NOT copy its drawing, style, colors, face or background. " + prompt)
        if name.startswith('run_') or name.startswith('trot'):
            cmd += ['--ref', POSE_RUN]
            prompt = ("The SECOND attached image is only a loose pose reference for a cute running motion (staff over the shoulder, leaning forward); do NOT copy its drawing, style, colors or face. " + prompt)
    else:
        a, b = MIDS[name]
        cmd += ['--ref', os.path.join(RAW, a + '.png.raw.png'), '--ref', os.path.join(RAW, b + '.png.raw.png')]
        prompt = COMMON + MID + MID_EXTRA.get(name, '')
    cmd += ['--prompt', prompt, '--transparent', '--chroma-key', 'green', '--decontam', 'auto', '--out', out, '--report', out[:-4] + '.json']
    return name, cmd


def run(names, par=8):
    todo = [job(n) for n in names]
    live, res = [], {}
    while todo or live:
        while todo and len(live) < par:
            n, cmd = todo.pop(0)
            live.append((n, subprocess.Popen(cmd, stdout=open(os.path.join(RAW, 'log_%s.txt' % n), 'w', encoding='utf-8'), stderr=subprocess.STDOUT)))
        for it in live[:]:
            rc = it[1].poll()
            if rc is not None:
                live.remove(it)
                res[it[0]] = rc
                print(it[0], 'exit', rc, flush=True)
        time.sleep(1)
    return res


if __name__ == '__main__':
    mode = sys.argv[1]
    names = list(KEYS) if mode == 'keys' else list(MIDS) if mode == 'mids' else sys.argv[2:]
    if '--missing' in sys.argv:
        names = [n for n in names if not n.startswith('--') and not os.path.exists(os.path.join(RAW, n + '.png'))]
    run([n for n in names if not n.startswith('--')])
