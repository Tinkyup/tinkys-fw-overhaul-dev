set -eo pipefail
cd /home/claude/deliver195/native12/credna-up; C=/home/claude/blendwork/battle12/Credna.blend; BL="taskset -c 26,27 blender -b --factory-startup --disable-autoexec"
cp -p before/Credna.blend $C; sha256sum $C
export ROBE='Credna • Original • CD_006_Dress'
SIDE=R Y0=0.03 Y1=0.08 OUT=$PWD/q1.blend $BL $C --python hoodsym.py 2>&1 | grep -E "HSYM changed|new lower|Error|Trace"
BEFORE=$PWD/bp.npz OUT=$PWD/q2.blend $BL q1.blend --python dressym.py 2>&1 | grep -E "DSYM left vertices set|Error|Trace"
SEEDS=3020,1323 TAGK=fw_plate_speck3 R=0.015 OUT=$PWD/q3.blend $BL q2.blend --python ../credna-plate/speck.py 2>&1 | grep -E "SPECK rew|Error|Trace"
VS=8776,8826 TK=0.0025 OUT=$PWD/q4.blend $BL q3.blend --python tuckv.py 2>&1 | grep -E "TUCK|Error|Trace"
DZ=0.015 FIT=1 FIT2=1 SEAT=2 TILT=1 HG=0.008 HOODW=1.0 MIRROR=1 OUT=$C $BL q4.blend --python up.py 2>&1 | grep -E "crossings with|mirror check pieces 117|Error|Trace"
D=../credna-plate/dump.py
$BL $C --python $D -- $PWD/port2.npz 2>&1 | grep DUMP; $BL S15.blend --python $D -- $PWD/S15.npz 2>&1 | grep DUMP
python3 - <<'P'
import numpy as np
a,b,c=np.load('port2.npz'),np.load('S15.npz'),np.load('cur.npz')
def D(z,k): return {g:z[k+'|W'][:,i] for i,g in enumerate(z[k+'|G'])}
for n,m in (('Credna • Original • CD_006_Dress','Credna • Hood revised'),('Credna • CD_414a_Dress',)*2,('Credna • CD_414a_Body',)*2,('Credna • CD_414a_Keep',)*2,('Credna • CD_414a_Add',)*2):
    A,B=D(a,n),D(b,m); zz=np.zeros(len(a[n+'|P'])); C_=D(c,n)
    wch=max(np.abs(A.get(g,zz)-C_.get(g,zz)) for g in set(A)|set(C_))
    print(n,'port vs study: pos %.1e'%np.abs(a[n+'|P']-b[m+'|P']).max(),'weight %.1e'%max(np.abs(A.get(g,zz)-B.get(g,zz)).max() for g in set(A)|set(B)),'| vs before: verts moved',int((np.abs(a[n+'|P']-c[n+'|P']).max(1)>1e-6).sum()),'weights changed',int((wch>1e-5).sum()))
P
