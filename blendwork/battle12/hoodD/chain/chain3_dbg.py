"""Shells of the chain set (p8): for each drop DZ, how far each shell can move straight toward the back
(-y) before any of its vertices is within 3 mm of a surface, and which surface stops it. Read-only."""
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
NAMES=('Credna • Hood revised','Credna • CD_414a_Body','Credna • CD_414a_Dress','Credna • CD_414a_Keep','Credna • CD_414a_Add')
B={}
for nm in NAMES:
    e=O[nm].evaluated_get(deps); me=e.to_mesh(); me.calc_loop_triangles()
    P=[e.matrix_world@v.co for v in me.vertices]; t=[tuple(x.vertices) for x in me.loop_triangles]
    if nm==NAMES[0]: t=[x for x in t if not T[x[0]]]
    B[nm.split('•')[-1].strip()]=BVHTree.FromPolygons(P,t); e.to_mesh_clear()
PN=np.array([v.co for v in N.data.vertices]); S=PN[T]; lab=L[T]
for g,sh in (('upper shells 117/118',(117,118)),('shells 111/112',(111,112)),('shells 98/99',(98,99)),('shells 45/46',(45,46)),('shells 48/49',(48,49)),('shells 94/95',(94,95)),('heart 83/57',(83,57))):
    m=np.isin(lab,sh); print(g, 'centre z %.3f x %.3f'%(S[m,2].mean(),np.abs(S[m,0]).mean()))
    for dz in (0,0.01,0.02,0.03,0.04,0.05,0.06,0.08):
        Q=S[m].copy(); Q[:,2]-=dz; best=(9,None)
        for p in Q[::2]:
            for nm,b in B.items():
                r=b.ray_cast(Vector(p),Vector((0,-1,0)),0.3)
                if r[0] is not None and r[3]<best[0]: best=(r[3],nm)
        near=min((b.find_nearest(Vector(p))[3],nm) for p in Q[::2] for nm,b in B.items())
        print('   drop %.2f: free straight-back travel %.4f m (stopped by %s); nearest now %.4f (%s)'%(dz,best[0]-0.003,best[1],near[0],near[1]))
