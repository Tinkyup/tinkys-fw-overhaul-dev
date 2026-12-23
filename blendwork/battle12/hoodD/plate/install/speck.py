"""Back-plate edge points that came through the banner under the hood rim (Dress 11348 left; 10812/11229 right, one split point):
plate vertices within R of them take the weights of the hood/banner cloth over them (inverse-distance mean of the 4 nearest
non-chain robe vertices), full at the points and fading out at R. Positions unchanged. Env OUT (save path) or saves in place.
Idempotent: marks the object fw_plate_speck."""
import bpy,numpy as np,os
from scipy.spatial import cKDTree
R=float(os.environ.get('R','0.02')); SEEDS=tuple(int(s) for s in os.environ.get('SEEDS','11348,10812,11229').split(','))
H='/home/claude/deliver195/native12/credna-hood/blender/'
L=np.load(H+'hood_comp.npy'); Og=np.load(H+'hood_orig.npz')['orig']
ext={k:np.ptp(Og[L==k],0).max() for k in np.unique(L)}; T=np.zeros(len(L),bool)
for k in np.unique(L):
    m=L==k; c=Og[m].mean(0)
    if c[2]<-0.12 and c[1]>0.88 and ext[k]<=0.3: T|=m
for k in (16,71,73): T&=~(L==k)
O=bpy.data.objects
robe=O['Credna • Hood revised'] if 'Credna • Hood revised' in O else O['Credna • Original • CD_006_Dress']
d=O['Credna • CD_414a_Dress']
TAGK=os.environ.get('TAGK','fw_plate_speck')
if d.get(TAGK): print('SPECK already'); raise SystemExit
assert len(T)==len(robe.data.vertices)
RP=np.array([v.co[:] for v in robe.data.vertices]); RG=[g.name for g in robe.vertex_groups]
RW=np.zeros((len(RP),len(RG)))
for v in robe.data.vertices:
    for g in v.groups: RW[v.index,g.group]=g.weight
idx=np.flatnonzero(~T); kd=cKDTree(RP[idx])
DP=np.array([v.co[:] for v in d.data.vertices]); S=DP[list(SEEDS)]
DG={g.name:g for g in d.vertex_groups}; n=0
for i,p in enumerate(DP):
    dist=np.linalg.norm(S-p,axis=1).min()
    if dist>=R: continue
    t=1-dist/R; a=t*t*(3-2*t)
    dd,jj=kd.query(p,4); w=1/np.maximum(dd,1e-4); w/=w.sum(); rw=(w[:,None]*RW[idx[jj]]).sum(0)
    v=d.data.vertices[i]; own={d.vertex_groups[g.group].name:g.weight for g in v.groups}
    m={k:(1-a)*own.get(k,0) for k in own}
    for k,x in zip(RG,rw):
        if x>0: m[k]=m.get(k,0)+a*x
    top=sorted(m.items(),key=lambda x:-x[1])[:4]; s=sum(x for _,x in top); m={k:x/s for k,x in top if x/s>1e-5}; s=sum(m.values()); m={k:x/s for k,x in m.items()}
    for g in list(v.groups): d.vertex_groups[g.group].remove([i])
    for k,x in m.items():
        if k not in DG: DG[k]=d.vertex_groups.new(name=k)
        DG[k].add([i],x,'REPLACE')
    n+=1
d[TAGK]=R; print('SPECK reweighted',n,'plate vertices within %.0f mm'%(R*1000))
if os.environ.get('OUT'): bpy.ops.wm.save_as_mainfile(filepath=os.environ['OUT'])
else: bpy.ops.wm.save_mainfile()
print('SPECK saved')
