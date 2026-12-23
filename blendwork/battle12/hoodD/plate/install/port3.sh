set -e
cd /home/claude/deliver195/native12/credna-plate; mkdir -p before-specks
cp -p before-specks/Credna.blend /home/claude/blendwork/battle12/Credna.blend
C=/home/claude/blendwork/battle12/Credna.blend; BL="taskset -c 0,1 blender -b --factory-startup --disable-autoexec $C --python"
$BL speck.py 2>&1 | grep -E "SPECK|Error"
$BL side2.py 2>&1 | grep -E "SIDE|Error"
OBJ='Credna • Original • CD_006_Dress' $BL side2.py 2>&1 | grep -E "SIDE|Error"
SEEDS=8753,8748,8751 TAGK=fw_plate_speck2 R=0.015 $BL speck.py 2>&1 | grep -E "SPECK|Error"
$BL dump.py -- final3.npz 2>&1 | grep DUMP
taskset -c 0,1 blender -b --factory-startup --disable-autoexec ../credna-snug/p32.blend --python dump.py -- p32.npz 2>&1 | grep DUMP
python3 - <<'P'
import numpy as np
a,b=np.load('final3.npz'),np.load('p32.npz')
for n,m in (('Credna • Original • CD_006_Dress','Credna • Hood revised'),('Credna • CD_414a_Dress',)*2,('Credna • CD_414a_Body',)*2,('Credna • CD_414a_Keep',)*2):
    def D(z,k): return {g:z[k+'|W'][:,i] for i,g in enumerate(z[k+'|G'])}
    A,B=D(a,n),D(b,m); zz=np.zeros(len(a[n+'|P']))
    print(n,'pos %.1e'%np.abs(a[n+'|P']-b[m+'|P']).max(),'weight %.1e'%max(np.abs(A.get(g,zz)-B.get(g,zz)).max() for g in set(A)|set(B)))
P
