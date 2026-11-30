"""앱 아이콘: 다른 ODD FACTORY 앱(나이아·두두)처럼 크림색 바탕에 캐릭터가 상자에서 빼꼼 + 노란 커서 → bg/icon.png"""
import os, subprocess, sys
D = os.path.dirname(os.path.abspath(__file__))
EXE = os.path.expanduser(r'~\.claude\skills\sprite-gen\.venv\Scripts\sprite-gen.exe')
NAIA = r'C:\Users\ehdrh\Desktop\프로젝트\나이아 알림 청소\android\app\app\src\main\res\mipmap-xxxhdpi\ic_launcher.png'
DUDU = r'C:\Users\ehdrh\Desktop\프로젝트\두두 도트 모션\android\runtime\launcher-box-128.png'
MASTER = os.path.join(D, 'raw', 'idle_k0.png.raw.png')
sys.path.insert(0, D)
from gen import COMMON
P = (COMMON + "Make an app icon in EXACTLY the same layout and style as the FIRST and SECOND images (other apps of the same series): a square icon with a plain soft cream background, "
     "the character's head and shoulders peeking up out of a small light-brown cardboard box at the bottom center, both short hands resting on the box edge, a small pink tag on the box, and a small yellow mouse-cursor arrow at the lower right of the box. "
     "The character is the girl in the THIRD image (Yomi): same face, lavender hair with headband, the big golden moon ring behind her head (never mirrored), happy smile, same pixel style and colors. "
     "Chunky pixel art, centered, the character fills most of the icon. No text.")
out = os.path.join(D, 'bg', 'icon.png')
r = subprocess.run([EXE, 'gen', '--provider', 'codex', '--ref', NAIA, '--ref', DUDU, '--ref', MASTER, '--prompt', P, '--out', out, '--report', out[:-4] + '.json'], capture_output=True, text=True, encoding='utf-8', errors='replace')
print(r.returncode, os.path.exists(out), r.stderr[-300:] if r.returncode else '')
