cd /home/claude/deliver195/native12/credna-plate; S=../credna-snug
for b in p16j p21; do taskset -c 2,3 blender -b --factory-startup --disable-autoexec $S/$b.blend --python dump.py -- $b.npz 2>&1 | grep DUMP; done
taskset -c 2,3 blender -b --factory-startup --disable-autoexec /home/claude/blendwork/battle12/Credna.blend --python dump.py -- cur.npz 2>&1 | grep DUMP
python3 - <<'P'
import numpy as np
for f in ('p16j','p21','cur'):
    z=np.load(f+'.npz'); print(f,sorted({k.split('|')[0] for k in z.files}))
import numpy as np
a,b,c=(np.load(f+'.npz') for f in ('p16j','p21','cur'))
def W(z,n):
    z={k:z[k] for k in (z.files if hasattr(z,'files') else z)}
    G=list(z[n+'|G']); return {g:z[n+'|W'][:,i] for i,g in enumerate(G)}
for n in sorted({k.split('|')[0] for k in c.files}):
    m=n.replace('Original • CD_006_Dress','Hood revised')
    A_={k.replace(m,n):a[k] for k in a.files if k.startswith(m+'|')}; B_={k.replace(m,n):b[k] for k in b.files if k.startswith(m+'|')}; C_={k:c[k] for k in c.files if k.startswith(n+'|')}
    a_,b_,c_=a,b,c; a,b,c=A_,B_,C_
    for lbl,x,y in (('cur-p16j',c,a),('p21-p16j',b,a)):
        dp=np.abs(x[n+'|P']-y[n+'|P']).max() if x[n+'|P'].shape==y[n+'|P'].shape else 'shape'
        wx,wy=W(x,n),W(y,n); gs=set(wx)|set(wy); z=np.zeros(len(x[n+'|P']))
        dw=max(np.abs(wx.get(g,z)-wy.get(g,z)).max() for g in gs); nv=int((np.max([np.abs(wx.get(g,z)-wy.get(g,z)) for g in gs],0)>1e-6).sum())
        npv=int((np.abs(x[n+'|P']-y[n+'|P']).max(1)>1e-7).sum()) if dp!='shape' else -1
        print(n,lbl,'pos max',dp,'moved',npv,'weight max %.4f verts %d'%(dw,nv))
    a,b,c=a_,b_,c_
P
