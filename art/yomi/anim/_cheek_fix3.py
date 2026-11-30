import os, subprocess, sys
D=r'C:\Users\ehdrh\Desktop\프로젝트\스피키 클립보드\art\yomi\anim'; OUT=os.path.join(D,'raw_cheek'); sys.path.insert(0,D)
from gen import COMMON
EXE=os.path.expanduser(r'~\.claude\skills\sprite-gen\.venv\Scripts\sprite-gen.exe')
MASTER=os.path.join(D,'raw','idle_k0.png.raw.png')
NOFX=' Draw NO other hands, NO motion lines, NO effects, NO ground, NO shadow. Same colors and pixel style.'
EYE=('EYES: each eye is a round white blank eye with a dark outline, and the dark upper eyelid line sits ABOVE the white eye with a clear gap of skin (1-2 pixels) between them: the eyelid line must NOT touch the white eye circle. ')
def gen(out,refs,prompt):
    return subprocess.Popen([EXE,'gen','--provider','codex']+sum((['--ref',r] for r in refs),[])+['--prompt',prompt,'--transparent','--chroma-key','green','--decontam','auto','--out',out,'--report',out[:-4]+'.json'],stdout=open(out[:-4]+'.log','w',encoding='utf-8'),stderr=subprocess.STDOUT)
def run(jobs):
    for a in range(3):
        todo=[j for j in jobs if not os.path.exists(j[0])]
        if not todo: return
        ps=[(j[0],gen(*j)) for j in todo]
        for o,p in ps: p.wait(); print(os.path.basename(o),p.returncode,flush=True)
# 1) 기준 두 장: 눈만 고침(눈꺼풀과 흰 눈 사이 틈)
for s in ('L','R'):
    src=os.path.join(OUT,'_v2','ck_%s.png'%s); dst=os.path.join(OUT,'ck_%s.png'%s)
    if os.path.exists(dst): os.remove(dst)
run([(os.path.join(OUT,'ck_%s.png'%s),[os.path.join(OUT,'_v2','ck_%s.png'%s),MASTER],COMMON+'Edit the FIRST image with the smallest change: fix ONLY the eyes. '+EYE+'Keep everything else pixel-identical (cheek, hair lock, mouth, blush, body, arms, size, position).'+NOFX) for s in ('L','R')])
# 2) 팔 휘적이기: 새 기준에서, 팔은 반드시 어깨 소매에서 이어지게
KEEP=('Edit the FIRST image. Keep her head, face, eyes, the pulled cheek, hair, legs, feet, size and position EXACTLY the same. Change ONLY the two short arms. '
      'Each arm must stay ATTACHED to its shoulder: the sleeve starts at the shoulder of the coat and continues in one piece to the sleeve opening, never floating or separated from the body. '
      'The hands stay hidden inside the long wide white sleeves. ')
J=[]
for s,w in (('L','LEFT'),('R','RIGHT')):
    b=os.path.join(OUT,'ck_%s.png'%s)
    for n in ('a','b'):
        o=os.path.join(OUT,'ck_%s%s.png'%(s,n))
        if os.path.exists(o): os.remove(o)
    J+=[(os.path.join(OUT,'ck_%sa.png'%s),[b,MASTER],COMMON+KEEP+"both sleeves swing forward toward the viewer's %s (the side her cheek is pulled to): the sleeve nearer the %s is raised UP high, the other sleeve is DOWN low, both still connected at the shoulders."%(w,w)+NOFX),
        (os.path.join(OUT,'ck_%sb.png'%s),[b,MASTER],COMMON+KEEP+"both sleeves swing forward toward the viewer's %s (the side her cheek is pulled to): the sleeve nearer the %s is DOWN low, the other sleeve is raised UP high (opposite of before), both still connected at the shoulders."%(w,w)+NOFX)]
run(J); print('done',[os.path.basename(j[0]) for j in J if not os.path.exists(j[0])])
