set -eo pipefail
cd /home/claude/deliver195/native12/credna-plate
taskset -c 2,3 blender -b --factory-startup --disable-autoexec /home/claude/blendwork/battle12/Credna.blend --python dump.py -- after.npz 2>&1 | grep DUMP
python3 - <<'P'
import numpy as np
b,c,f=np.load('p21.npz'),np.load('after.npz'),np.load('cur.npz')
for n,m in (('Credna • Original • CD_006_Dress','Credna • Hood revised'),('Credna • CD_414a_Dress','Credna • CD_414a_Dress')):
    def D(z,k):
        G=list(z[k+'|G']); return {g:z[k+'|W'][:,i] for i,g in enumerate(G)}
    A,B,C=D(c,n),D(b,m),D(f,n); z=np.zeros(len(c[n+'|P']))
    gs=set(A)|set(B)|set(C)
    dB=np.max([np.abs(A.get(g,z)-B.get(g,z)) for g in gs],0); dC=np.max([np.abs(A.get(g,z)-C.get(g,z)) for g in gs],0)
    print(n,'vs p21: pos %.1e weight %.1e'%(np.abs(c[n+'|P']-b[m+'|P']).max(),dB.max()),'| vs installed: verts with weight change >1e-3',int((dC>1e-3).sum()),'pos moved >1e-6',int((np.abs(c[n+'|P']-f[n+'|P']).max(1)>1e-6).sum()))
P
