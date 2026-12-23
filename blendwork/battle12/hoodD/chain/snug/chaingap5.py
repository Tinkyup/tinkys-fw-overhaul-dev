"""Chain links in motion, per clip (env CLIP, EVERY default 1 = every frame; file = the blend opened): every pair of
chain pieces closer than 5 mm at rest; per frame the min vertex distance of each pair; the opening = that distance
minus the rest distance (positive = the links part). Also each upper shell's back face (disc vertices on the body
side) to the nearest cloth (hood without the chain, outfit Dress): min and max over frames of the per-frame min, and
max over frames of the per-frame median. Prints one LINK line."""
import bpy, numpy as np, os
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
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
def ev(nm):
    deps=bpy.context.evaluated_depsgraph_get(); e=O[nm].evaluated_get(deps); me=e.to_mesh(); me.calc_loop_triangles()
    P=np.array([v.co[:] for v in me.vertices]); t=[tuple(x.vertices) for x in me.loop_triangles]; e.to_mesh_clear(); return P,t
def pose(D,JI):
    eff={}
    for b in rig.data.bones:
        d=C4@D[JI[b.name]]@C4.T if b.name in JI else (eff[b.parent.name] if b.parent else np.eye(4))
        eff[b.name]=d; dp=eff[b.parent.name] if b.parent else np.eye(4); Ml=np.array(b.matrix_local)
        rig.pose.bones[b.name].matrix_basis=Matrix((np.linalg.inv(Ml)@np.linalg.inv(dp)@d@Ml).tolist())
    bpy.context.view_layer.update()
for pb in rig.pose.bones: pb.matrix_basis=Matrix.Identity(4)
bpy.context.view_layer.update()
P0,ht=ev(N.name); P0c=P0[T]; lab=L[T]; ks=np.unique(lab)
HT=[t for t in ht if not T[t[0]]]
pairs=[]
for i,a in enumerate(ks):
    for b in ks[i+1:]:
        d,_=cKDTree(P0c[lab==b]).query(P0c[lab==a])
        if d.min()<0.005: pairs.append((a,b,d.min()))
def backface(P,k):
    m=lab==k; Q=P[m]; c=Q.mean(0); U,s,Vt=np.linalg.svd(Q-c); n=Vt[2]; n=n if n[1]>0 else -n
    return m, ((Q-c)@n)<0
BF={k:backface(P0c,k) for k in (117,118)}
def cloth(Pall):
    Dp,Dt=ev('Credna • CD_414a_Dress'); o=len(Pall); return BVHTree.FromPolygons(list(map(tuple,Pall))+list(map(tuple,Dp)),HT+[tuple(o+i for i in t) for t in Dt])
clip=os.environ['CLIP']; Z=np.load(H+'clips/'+clip+'.npz'); JI={n:i for i,n in enumerate(Z['joints'])}
op=-1;opf=None;oppair=None; smin=9;smax=0;smed=0
for f in range(0,len(Z['names']),int(os.environ.get('EVERY','1'))):
    pose(Z['D'][f].astype(float),JI); Pall,_=ev(N.name); P=Pall[T]
    for a,b,d0 in pairs:
        d,_=cKDTree(P[lab==b]).query(P[lab==a]); o_=d.min()-d0
        if o_>op: op,opf,oppair=o_,f,(int(a),int(b))
    bvh=cloth(Pall)
    for k,(m,bf) in BF.items():
        g=np.array([bvh.find_nearest(Vector(p))[3] for p in P[m][bf]]); smin=min(smin,g.min()); smax=max(smax,g.min()); smed=max(smed,float(np.median(g)))
print('LINK %s %-24s pairs %d max-opening %.6f frame %s pieces %s shellback min %.5f maxmin %.5f maxmed %.5f frames %d'%(os.path.basename(bpy.data.filepath),clip,len(pairs),op,opf,oppair,smin,smax,smed,len(Z['names'])),flush=True)
