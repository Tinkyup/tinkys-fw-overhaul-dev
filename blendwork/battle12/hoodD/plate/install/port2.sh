set -e
cd /home/claude/deliver195/native12/credna-plate; mkdir -p before-specks
[ -f before-specks/Credna.blend ] || cp -p /home/claude/blendwork/battle12/Credna.blend before-specks/
C=/home/claude/blendwork/battle12/Credna.blend; BL="taskset -c 0,1 blender -b --factory-startup --disable-autoexec $C --python"
$BL speck.py 2>&1 | grep -E "SPECK|Error"
$BL side2.py 2>&1 | grep -E "SIDE|Error"
OBJ='Credna • Original • CD_006_Dress' $BL side2.py 2>&1 | grep -E "SIDE|Error"
$BL tuck2.py 2>&1 | grep -E "TUCK2|Error"
$BL dump.py -- final2.npz 2>&1 | grep DUMP
taskset -c 0,1 blender -b --factory-startup --disable-autoexec ../credna-snug/p29.blend --python dump.py -- p29.npz 2>&1 | grep DUMP
python3 - <<'P'
import numpy as np
a,b=np.load('final2.npz'),np.load('p29.npz')
for n,m in (('Credna • Original • CD_006_Dress','Credna • Hood revised'),('Credna • CD_414a_Dress',)*2,('Credna • CD_414a_Body',)*2,('Credna • CD_414a_Keep',)*2):
    def D(z,k): return {g:z[k+'|W'][:,i] for i,g in enumerate(z[k+'|G'])}
    A,B=D(a,n),D(b,m); zz=np.zeros(len(a[n+'|P']))
    print(n,'pos %.1e'%np.abs(a[n+'|P']-b[m+'|P']).max(),'weight %.1e'%max(np.abs(A.get(g,zz)-B.get(g,zz)).max() for g in set(A)|set(B)))
P
