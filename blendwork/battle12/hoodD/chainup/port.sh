set -eo pipefail
cd /home/claude/deliver195/native12/credna-up; mkdir -p before
[ -f before/Credna.blend ] || cp -p /home/claude/blendwork/battle12/Credna.blend before/Credna.blend
sha256sum before/Credna.blend /home/claude/blendwork/battle12/Credna.blend
C=/home/claude/blendwork/battle12/Credna.blend
cp -p before/Credna.blend $C
(cd /home/claude/deliver195/native12/credna-snug; ROBE='Credna • Original • CD_006_Dress' DZ=0.015 DZL=0.005 FIT=1 FIT2=1 SEAT=2 TILT=1 HG=0.008 HOODW=1.0 taskset -c 31 blender -b --factory-startup --disable-autoexec $C --python /home/claude/deliver195/native12/credna-up/up.py 2>&1 | grep -E "^UP|Error|Trace|line ")
D=/home/claude/deliver195/native12/credna-plate/dump.py
taskset -c 31 blender -b --factory-startup --disable-autoexec $C --python $D -- /home/claude/deliver195/native12/credna-up/port.npz 2>&1 | grep DUMP
taskset -c 31 blender -b --factory-startup --disable-autoexec L05.blend --python $D -- /home/claude/deliver195/native12/credna-up/L05.npz 2>&1 | grep DUMP
taskset -c 31 blender -b --factory-startup --disable-autoexec before/Credna.blend --python $D -- /home/claude/deliver195/native12/credna-up/cur.npz 2>&1 | grep DUMP
python3 - <<'P'
import numpy as np
a,b,c=np.load('port.npz'),np.load('L05.npz'),np.load('cur.npz')
def D(z,k): return {g:z[k+'|W'][:,i] for i,g in enumerate(z[k+'|G'])}
for n,m in (('Credna • Original • CD_006_Dress','Credna • Hood revised'),('Credna • CD_414a_Dress',)*2,('Credna • CD_414a_Body',)*2,('Credna • CD_414a_Keep',)*2):
    A,B=D(a,n),D(b,m); zz=np.zeros(len(a[n+'|P']))
    print(n,'port vs study: pos %.1e'%np.abs(a[n+'|P']-b[m+'|P']).max(),'weight %.1e'%max(np.abs(A.get(g,zz)-B.get(g,zz)).max() for g in set(A)|set(B)), '| vs before: verts moved',int((np.abs(a[n+'|P']-c[n+'|P']).max(1)>1e-6).sum()))
P
