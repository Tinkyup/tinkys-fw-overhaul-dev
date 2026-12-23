"""Hood back follows what it lies on (owner 2026-12-23 15:19Z "there is slight clipping of the back plate into the
hood"). The hood's back is weighted to Jnt_C_Spine2 alone, while the 414a outfit's white back plate and the skin
under it carry the clavicles and Arm1Twist, so in arm swings they slide out through the hood rim.
Every hood-cloth vertex (chain excluded) on the back (y > 0.03, z > 1.15) with the outfit (414a Dress or Body)
within GAP under it at rest takes a blend of its own weights and that surface's interpolated weights at the nearest
point: a = smoothstep(1 - d / GAP), then SMOOTH passes of neighbour averaging over the hood mesh (vertices without
an under-surface keep a = 0 as the boundary), times STRENGTH. At most 4 weights, renormalised. Positions, UVs, the
chain and the outfit stay. Reads the opened blend (p16j), writes OUTB.blend and hood_w.json."""
import bpy,os,numpy as np,json,collections
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
GAP=float(os.environ.get('GAP','0.03')); SMOOTH=int(os.environ.get('SMOOTH','4')); STRENGTH=float(os.environ.get('STRENGTH','1'))
H='/home/claude/deliver195/native12/credna-hood/blender/'
L=np.load(H+'hood_comp.npy'); Og=np.load(H+'hood_orig.npz')['orig']
ext={k:np.ptp(Og[L==k],0).max() for k in np.unique(L)}
T=np.zeros(len(L),bool)
for k in np.unique(L):
    m=L==k; c=Og[m].mean(0)
    if c[2]<-0.12 and c[1]>0.88 and ext[k]<=0.3: T|=m
for k in (16,71,73): T&=~(L==k)
O=bpy.data.objects; rig=O['Rig • CD_414a_Credna']; N=O[os.environ.get('HOOD','Credna • Hood revised')]
for pb in rig.pose.bones: pb.matrix_basis=Matrix.Identity(4)
bpy.context.view_layer.update()
def ev(o):
    deps=bpy.context.evaluated_depsgraph_get(); e=o.evaluated_get(deps); me=e.to_mesh()
    P=np.array([(e.matrix_world@v.co)[:] for v in me.vertices]); t=[tuple(x.vertices) for x in (me.calc_loop_triangles() or me.loop_triangles)]; e.to_mesh_clear(); return P,t
def wv(o,i): return {o.vertex_groups[g.group].name:g.weight for g in o.data.vertices[i].groups if g.weight>0}
UND=[O['Credna • CD_414a_Dress'],O['Credna • CD_414a_Body']]
ap=[];at=[];src=[]
for o in UND:
    P,t=ev(o); off=len(ap); ap+=list(P); at+=[tuple(off+i for i in x) for x in t]; src+=[(o,x) for x in t]
bvh=BVHTree.FromPolygons([Vector(p) for p in ap],at); AP=np.array(ap)
V,_=ev(N); n=len(V)
sp=np.array(rig.matrix_world@rig.pose.bones['Jnt_C_Spine2'].head)
a=np.zeros(n); under={}
for i,p in enumerate(V):
    if T[i] or p[1]<=0.03 or p[2]<=1.15: continue
    q,nn,ti,d=bvh.find_nearest(Vector(p),GAP)
    if q is None: continue
    q=np.array(q[:]); od=q-sp; od[2]*=0.3
    if (p-q)@od<=0: continue   # the hood must be outside the surface
    A=AP[list(at[ti])]; v0,v1=A[1]-A[0],A[2]-A[0]; v2=q-A[0]; d00,d01,d11=v0@v0,v0@v1,v1@v1
    den=d00*d11-d01*d01; b1=(d11*(v2@v0)-d01*(v2@v1))/den; b2=(d00*(v2@v1)-d01*(v2@v0))/den
    o,tri=src[ti]; w=collections.Counter()
    for b,vi in zip((1-b1-b2,b1,b2),tri):
        for k,v in wv(o,vi).items(): w[k]+=b*v
    t_=1-d/GAP; a[i]=t_*t_*(3-2*t_); under[i]=w
nb=[set() for _ in range(n)]
for poly in N.data.polygons:
    vs=list(poly.vertices)
    for x in vs: nb[x].update(vs)
for _ in range(SMOOTH):
    a=np.array([a[list(s)].mean() if i in under else 0.0 for i,s in enumerate(nb)])
a*=STRENGTH; out={}
for i,w in under.items():
    if a[i]<=1e-3: continue
    own=wv(N,i); mix=collections.Counter()
    for k,v in own.items(): mix[k]+=(1-a[i])*v
    for k,v in w.items(): mix[k]+=a[i]*v
    top=dict(sorted(mix.items(),key=lambda x:-x[1])[:4]); s=sum(top.values()); top={k:round(v/s,6) for k,v in top.items() if v/s>1e-4}
    out[i]=top
    for g in list(N.data.vertices[i].groups): N.vertex_groups[g.group].remove([i])
    for k,v in top.items(): (N.vertex_groups.get(k) or N.vertex_groups.new(name=k)).add([i],v,'REPLACE')
print('HOODW under',len(under),'reweighted',len(out),'a max %.2f mean %.2f'%(a.max(),a[list(out)].mean()))
json.dump({str(k):v for k,v in out.items()},open('/home/claude/deliver195/native12/credna-snug/hood_w.json','w'))
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/deliver195/native12/credna-snug/'+os.environ.get('OUTB','p18')+'.blend',relative_remap=False); print('HOODW saved')
