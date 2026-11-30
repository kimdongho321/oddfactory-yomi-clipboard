"""지피티 한도가 풀리는 시각까지 기다렸다가 남은 프레임을 그린다."""
import datetime, subprocess, sys, time, os
D = os.path.dirname(os.path.abspath(__file__)); PY = sys.executable
t = datetime.datetime.now().replace(hour=23, minute=44, second=0)
while datetime.datetime.now() < t:
    time.sleep(30)
names = ['doze_k1', 'trot_m34', 'trot_m41', 'pick_mC1', 'trot_mP1', 'plant_mT1', 'plant_m12']
for attempt in range(6):
    subprocess.call([PY, os.path.join(D, 'gen.py'), 'one'] + names + ['--missing'], cwd=D)
    left = [n for n in names if not os.path.exists(os.path.join(D, 'raw', n + '.png'))]
    print('left', left, flush=True)
    if not left:
        break
    time.sleep(600)
subprocess.call([PY, os.path.join(D, 'sheet.py'), '_later.png', 'doze_k1', 'doze_m12', 'doze_k2', 'look_k1', 'pick_mC1', 'pick_k1', 'trot_mP1', 'trot_k1', 'trot_k3', 'trot_m34', 'trot_k4', 'trot_m41', 'trot_k2', 'plant_mT1', 'plant_k1', 'plant_m12', 'plant_k2'], cwd=D)
