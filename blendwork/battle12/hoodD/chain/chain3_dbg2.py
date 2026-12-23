"""Shell pieces of the chain set (p8): size, facing, and the straight-back gap at each vertex (min/median/max), so
we see whether a shell stands off because of its tilt. Also the same for the original set on the original outfit
(c7 reference: p8's 'Original • CD_006_Dress' object). Read-only."""
import bpy,numpy as np
from mathutils import Vector, Matrix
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
for pb in rig.pose.bones: pb.matrix_basis=Matrix.Identity(4)
bpy.context.view_layer.update(); deps=bpy.context.evaluated_depsgraph_get()
ap=[];at=[]
for nm in ('Credna • Hood revised','Credna • CD_414a_Body','Credna • CD_414a_Dress','Credna • CD_414a_Keep','Credna • CD_414a_Add'):
    e=O[nm].evaluated_get(deps); me=e.to_mesh(); me.calc_loop_triangles(); o=len(ap)
    ap+=[e.matrix_world@v.co for v in me.vertices]; t=[tuple(o+i for i in x.vertices) for x in me.loop_triangles]
    if o==0: t=[x for x in t if not T[x[0]]]
    at+=t; e.to_mesh_clear()
bvh=BVHTree.FromPolygons(ap,at)
PN=np.array([v.co for v in N.data.vertices]); S=PN[T]; lab=L[T]
for k in (117,111,98,45,48,94,83,57):
    m=lab==k; Q=S[m]; c=Q.mean(0); U,s,Vt=np.linalg.svd(Q-c); n=Vt[2]
    g=[]; 
    for p in Q:
        r=bvh.ray_cast(Vector(p),Vector((0,-1,0)),0.3); g.append(r[3] if r[0] is not None else np.nan)
        hn=r[2] if r[0] is not None else None
    g=np.array(g)
    # surface normal under the piece centre
    r=bvh.ray_cast(Vector(c),Vector((0,-1,0)),0.3)
    sn=np.array(r[1][:]) if r[0] is not None else np.full(3,np.nan)
    ang=np.degrees(np.arccos(min(1,abs(n@sn)))) if r[0] is not None else np.nan
    print('piece %d: %d verts, size %.3f x %.3f x %.3f m (sv), facing %s, gap behind min %.4f med %.4f max %.4f, angle to surface under centre %.1f deg'%(k,m.sum(),*(s/np.sqrt(m.sum())*2),np.round(n,2),np.nanmin(g),np.nanmedian(g),np.nanmax(g),ang))
