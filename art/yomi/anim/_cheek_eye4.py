import os, subprocess, sys
D=r'C:\Users\ehdrh\Desktop\프로젝트\스피키 클립보드\art\yomi\anim'; OUT=os.path.join(D,'raw_cheek'); sys.path.insert(0,D)
from gen import COMMON
EXE=os.path.expanduser(r'~\.claude\skills\sprite-gen\.venv\Scripts\sprite-gen.exe')
REF=os.path.join(D,'..','ref','cheek_eye_shape_ref.png')
P=COMMON+('Edit the FIRST image with the smallest change: change ONLY the shape of the two white blank eyes to match the SECOND image: each eye is a slightly WIDE horizontal oval (a bit wider than tall, like a flattened circle), not a perfect circle, '
  'white inside with a dark outline, and the dark eyelid line stays ABOVE the eye with a small gap of skin between them. Keep everything else pixel-identical (cheek, hair, mouth, blush, arms, body, size, position). Draw NO effects, NO ground, NO shadow.')
names=['ck_L','ck_La','ck_Lb','ck_R','ck_Ra','ck_Rb']
ps=[]
for n in names:
    src=os.path.join(OUT,'_v3',n+'.png'); out=os.path.join(OUT,n+'.png')
    if os.path.exists(out): os.remove(out)
    ps.append((n,subprocess.Popen([EXE,'gen','--provider','codex','--ref',src,'--ref',REF,'--prompt',P,'--transparent','--chroma-key','green','--decontam','auto','--out',out,'--report',out[:-4]+'.json'],stdout=open(out[:-4]+'.log','w',encoding='utf-8'),stderr=subprocess.STDOUT)))
for n,p in ps: p.wait(); print(n,p.returncode,os.path.exists(os.path.join(OUT,n+'.png')),flush=True)
