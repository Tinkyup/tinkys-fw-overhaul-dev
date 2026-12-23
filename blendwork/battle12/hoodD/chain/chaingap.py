"""Link-to-link gaps of the ported chain set (p8) over every clip: pairs of set pieces closer than 5 mm at rest;
per frame the min vertex distance of each pair, compared with rest. Also the largest change of any vertex-pair
distance inside the set (0 = the set moves rigidly). env CLIP, EVERY. Prints one GAP line."""
import bpy, numpy as np, os
from mathutils import Matrix
from scipy.spatial import cKDTree
from mathutils import Vector
from mathutils.bvhtree import BVHTree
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
OUTF=('Credna • CD_414a_Body','Credna • CD_414a_Dress','Credna • CD_414a_Keep','Credna • CD_414a_Add')
me0=N.data; me0.calc_loop_triangles(); HT=[tuple(t.vertices) for t in me0.loop_triangles if not T[t.vertices[0]]]
def sink():
    # set vertices hidden by the hood, banner or the outfit/body, seen from the back (3 views, 15 deg above)
    deps=bpy.context.evaluated_depsgraph_get(); ap=[]; at=[]
    for nm in ('Credna • Hood revised',)+OUTF:
        e=O[nm].evaluated_get(deps); me=e.to_mesh(); o=len(ap)
        ap+=[e.matrix_world@v.co for v in me.vertices]
        if nm=='Credna • Hood revised': at+=HT
        else: me.calc_loop_triangles(); at+=[tuple(o+i for i in t.vertices) for t in me.loop_triangles]
        e.to_mesh_clear()
    bvh=BVHTree.FromPolygons(ap,at); P=np.array(ap[:len(T)])[T]
    sp=np.array([ap[0]])  # placeholder
    pb=rig.pose.bones['Jnt_C_Spine2']; Rb=np.array(rig.matrix_world.to_3x3())@np.array(pb.matrix.to_3x3())@np.linalg.inv(np.array(pb.bone.matrix_local.to_3x3()))
    h=0
    for az in (0,40,-40):
        a=np.radians(az); el=np.radians(15)
        # views from behind the chest as it moves: rest-frame back (+y) turned by the chest bone
        d=Rb@np.array([np.sin(a)*np.cos(el),np.cos(a)*np.cos(el),np.sin(el)])
        dv=Vector(d)
        for p in P[::2]:
            if bvh.ray_cast(Vector(p+d*0.001),dv,float(os.environ.get('RAYLEN','0.5')))[0] is not None: h+=1
    return h
worst=0; rig_=0; sk=[]
for f in range(0,len(Z['names']),int(os.environ.get('EVERY','2'))):
    pose(Z['D'][f].astype(float),JI); P=ev()[T]
    for a,b,d0 in pairs:
        d,_=cKDTree(P[lab==b]).query(P[lab==a]); worst=max(worst,abs(d.min()-d0))
    rig_=max(rig_,np.abs(dmat(P)-D0).max()); sk.append(sink())
print('GAP %-24s pairs %d  max link-gap change %.6f m  max in-set distance change %.6f m  hidden verts mean %.1f max %d frames-with-any %d/%d'%(clip,len(pairs),worst,rig_,np.mean(sk),max(sk),sum(x>0 for x in sk),len(sk)),flush=True)
