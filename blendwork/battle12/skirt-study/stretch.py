"""Shear of the rear centre panel per pose: triangles of Dress with rest |x|<.08, y>0 (back), z<.95; edge-length ratio posed/rest.
Reports the spread (max/min edge ratio per triangle, i.e. how much a triangle is sheared) for live, free08, fit."""
import sys,numpy as np,zstandard
sys.path.insert(0,'/home/claude/native12'); from divine import B
S='/home/claude/blendwork/battle12/skirt-study/'
def shp(p):
    d=zstandard.ZstdDecompressor().decompress(open(p,'rb').read(),max_output_size=1<<30); return B.bfres_shapes(d)[3]
fit=shp('/home/claude/deliver195/native12/battle12/CD_x06.bfres.zst'); P0=fit[1]; F=fit[3].reshape(-1,3)
c=P0[F].mean(1); import os; zs=float(os.environ.get('ZS','-1')); sel=F[(np.abs(c[:,0])<.08)&(c[:,2]*zs>0.02)&(c[:,1]<.95)&(c[:,1]>.35)]; print('ranges',P0.min(0),P0.max(0))
def ed(P,f): return np.stack([np.linalg.norm(P[f[:,a]]-P[f[:,b]],axis=1) for a,b in ((0,1),(1,2),(2,0))],1)
e0=ed(P0,sel); print('panel triangles',len(sel))
for lbl in ('live','free08','fit'):
    z=np.load(S+f'pose_{"core08" if 0 else lbl}.npz'); out=[]
    for k in sorted(z.files):
        if not k.endswith('|3'): continue
        r=ed(z[k],sel)/e0; sh=r.max(1)/r.min(1); out.append(f"{k.split('|')[0].split(':',2)[2]}: shear p95 {np.percentile(sh,95):.2f} max {sh.max():.2f}")
    print(lbl,'; '.join(out))
