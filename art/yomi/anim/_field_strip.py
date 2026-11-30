"""달바라기 꽃밭 띠(폰 하단, 가로 끝까지)·달 그리기(사용자 지시 2026-12-01, 참고: ref/user_field_moon.png 게임 화면)
→ bg/field_back.png(뒤쪽 먼 꽃밭), bg/field_front.png(앞쪽 꽃밭), bg/moon.png. 위쪽은 투명, 좌우 끝이 이어지게(가로 반복)."""
import os, subprocess
D = os.path.dirname(os.path.abspath(__file__))
EXE = os.path.expanduser(r'~\.claude\skills\sprite-gen\.venv\Scripts\sprite-gen.exe')
BG = os.path.join(D, 'bg'); REF = os.path.join(D, '..', 'ref', 'user_field_moon.png'); FLOWER = os.path.join(BG, 'flower_moon.png')
STYLE = os.path.join(D, '..', 'ref', 'our_style_sheet.png')
PIX = ("Pixel art in the chunky dot style of the THIRD image (clear pixel clusters, 1-pixel dark outlines only where needed, flat cel shading with 2-3 tones). ")
JOBS = {
    'field_front': ([REF, FLOWER, STYLE], PIX + "Draw ONLY a wide horizontal strip of a dense moonlit flower meadow, seen from the front, filling the LOWER 45 percent of the canvas from the left edge to the right edge; the upper part of the canvas is completely EMPTY (plain background only, no sky, no moon, no clouds). "
                   "The meadow is a thick carpet of small pale white and very light lavender flowers like the FIRST image, with a few bigger four-petal moonflowers like the SECOND image (pale blue-white petals, soft glow colors) scattered in it, and a few small light green-blue leaves. Soft lavender shadows between flowers. "
                   "The top edge of the meadow is a soft, uneven bumpy line of flower heads. The LEFT and RIGHT edges must match so the strip can repeat seamlessly side by side. Wide landscape composition (about 2:1). No characters, no text."),
    'field_back': ([REF, STYLE], PIX + "Draw ONLY a wide horizontal strip of a FAR-AWAY moonlit flower meadow (background layer): a band of tiny pale white and lavender flower dots fading into soft lavender haze, filling the LOWER 35 percent of the canvas from edge to edge; the rest is completely EMPTY plain background. "
                   "Lighter and less detailed than a foreground, with a gently rolling top edge. The LEFT and RIGHT edges must match so it repeats seamlessly. Wide landscape composition (about 2:1). No characters, no text, no sky, no moon."),
    'moon': ([REF, STYLE], PIX + "Draw ONLY a big round full moon, centered, filling most of the canvas: pale cream-white with soft lavender craters like the FIRST image, a thin soft lavender rim. Plain empty background around it, NO glow halo, NO sky, NO clouds, NO stars."),
}
ps = []
for n, (refs, prompt) in JOBS.items():
    out = os.path.join(BG, n + '.png')
    if os.path.exists(out):
        continue
    cmd = [EXE, 'gen', '--provider', 'codex'] + sum((['--ref', r] for r in refs), []) + ['--prompt', prompt, '--transparent', '--chroma-key', 'green', '--decontam', 'auto', '--out', out, '--report', out[:-4] + '.json']
    ps.append((n, subprocess.Popen(cmd, stdout=open(os.path.join(BG, 'log_' + n + '.txt'), 'w', encoding='utf-8'), stderr=subprocess.STDOUT)))
for n, p in ps:
    p.wait(); print(n, 'exit', p.returncode, os.path.exists(os.path.join(BG, n + '.png')), flush=True)
