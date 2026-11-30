import os, subprocess, sys
D=r'C:\Users\ehdrh\Desktop\프로젝트\스피키 클립보드\art\yomi\anim'; OUT=os.path.join(D,'raw_cheek'); sys.path.insert(0,D)
from gen import COMMON
EXE=os.path.expanduser(r'~\.claude\skills\sprite-gen\.venv\Scripts\sprite-gen.exe')
KEEP=('Keep her head, face, eyes, the pulled cheek, hair, legs, feet, size and position EXACTLY the same as both images. Change ONLY the two short arms; each sleeve stays attached to its shoulder, hands hidden inside the long wide sleeves. '
      'Draw NO other hands, NO motion lines, NO effects, NO ground, NO shadow. Same colors and pixel style. ')
J=[]
for s,w in (('L','LEFT'),('R','RIGHT')):
    a=os.path.join(OUT,'ck_%sa.png'%s); b=os.path.join(OUT,'ck_%sb.png'%s); base=os.path.join(OUT,'ck_%s.png'%s)
    J+=[(os.path.join(OUT,'ck_%sm.png'%s),[base,a],COMMON+'Draw the frame exactly HALFWAY between the FIRST image (arms down) and the SECOND image (arms swung forward toward the %s): both sleeves are half raised, swinging forward. '%w+KEEP),
        (os.path.join(OUT,'ck_%sab.png'%s),[a,b],COMMON+'Draw the frame exactly HALFWAY between the FIRST and SECOND image: both sleeves are stretched forward toward the %s at about the SAME middle height (shoulder level), crossing past each other. '%w+KEEP)]
ps=[]
for o,refs,p in J:
    if os.path.exists(o): continue
    ps.append((o,subprocess.Popen([EXE,'gen','--provider','codex']+sum((['--ref',r] for r in refs),[])+['--prompt',p,'--transparent','--chroma-key','green','--decontam','auto','--out',o,'--report',o[:-4]+'.json'],stdout=open(o[:-4]+'.log','w',encoding='utf-8'),stderr=subprocess.STDOUT)))
for o,p in ps: p.wait(); print(os.path.basename(o),p.returncode,os.path.exists(o),flush=True)
