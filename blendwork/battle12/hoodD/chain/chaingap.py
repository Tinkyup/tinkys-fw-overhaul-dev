"""Link-to-link gaps of the ported chain set (p8) over every clip: pairs of set pieces closer than 5 mm at rest;
per frame the min vertex distance of each pair, compared with rest. Also the largest change of any vertex-pair
distance inside the set (0 = the set moves rigidly). env CLIP, EVERY. Prints one GAP line."""
import bpy, numpy as np, os
from mathutils import Matrix
from scipy.spatial import cKDTree
H='/home/claude/deliver195/native12/credna-hood/blender/'
L=np.load(H+'hood_comp.npy'); Og=np.load(H+'hood_orig.npz')['orig']
ext={k:np.ptp(Og[L==k],0).max() for k in np.unique(L)}
T=np.zeros(len(L),bool)
for k in np.unique(L):
    m=L==k; c=Og[m].mean(0)
    if c[2]<-0.12 and c[1]>0.88 and ext[k]<=0.3: T|=m
for k in (16,71,73): T&=~(L==k)
O=bpy.data.objects; rig=O['Rig • CD_414a_Credna']; N=O['Credna • Hood revised']
C4=np.eye(4); C4[:3,:3]=[[1,0,0],[0,0,-1],[0,1,0]]
def ev():
    deps=bpy.context.evaluated_depsgraph_get(); e=N.evaluated_get(deps); me=e.to_mesh()
    P=np.array([v.co[:] for v in me.vertices]); e.to_mesh_clear(); return P
def pose(D,JI):
    eff={}
    for b in rig.data.bones:
        d=C4@D[JI[b.name]]@C4.T if b.name in JI else (eff[b.parent.name] if b.parent else np.eye(4))
        eff[b.name]=d; dp=eff[b.parent.name] if b.parent else np.eye(4); Ml=np.array(b.matrix_local)
        rig.pose.bones[b.name].matrix_basis=Matrix((np.linalg.inv(Ml)@np.linalg.inv(dp)@d@Ml).tolist())
    bpy.context.view_layer.update()
for pb in rig.pose.bones: pb.matrix_basis=Matrix.Identity(4)
bpy.context.view_layer.update()
P0=ev()[T]; lab=L[T]; ks=np.unique(lab)
pairs=[]
for i,a in enumerate(ks):
    for b in ks[i+1:]:
        d,_=cKDTree(P0[lab==b]).query(P0[lab==a]); 
        if d.min()<0.005: pairs.append((a,b,d.min()))
rng=np.random.default_rng(0); S=rng.choice(len(P0),400,replace=False)
def dmat(P): Q=P[S]; return np.linalg.norm(Q[:,None]-Q[None],axis=2)
D0=dmat(P0)
clip=os.environ['CLIP']; Z=np.load(H+'clips/'+clip+'.npz'); JI={n:i for i,n in enumerate(Z['joints'])}
worst=0; rig_=0
for f in range(0,len(Z['names']),int(os.environ.get('EVERY','2'))):
    pose(Z['D'][f].astype(float),JI); P=ev()[T]
    for a,b,d0 in pairs:
        d,_=cKDTree(P[lab==b]).query(P[lab==a]); worst=max(worst,abs(d.min()-d0))
    rig_=max(rig_,np.abs(dmat(P)-D0).max())
print('GAP %-24s pairs %d  max link-gap change %.6f m  max in-set distance change %.6f m'%(clip,len(pairs),worst,rig_),flush=True)
