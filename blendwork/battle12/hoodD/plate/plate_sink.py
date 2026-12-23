"""Outfit vs hood in motion (CLIP, EVERY; file = the blend opened). Every vertex of the x06 outfit pieces under the
hood (Body, 414a Dress/Keep/Add) whose nearest hood-cloth point (chain excluded) is within 4 cm at rest, on the
inner side, gets that point as (triangle, barycentric). Per frame the point and its normal are rebuilt from the posed
hood; the vertex's signed distance along it (positive = inside, as at rest) is taken. Through = negative distance.
Prints one PLATE line: per object, the most through-vertices in one frame, the deepest (mm), frames with any, and
the worst frame; plus the worst 8 vertices (object:index:depth mm:frame) and the material of each."""
import bpy, numpy as np, os, collections
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
H='/home/claude/deliver195/native12/credna-hood/blender/'
L=np.load(H+'hood_comp.npy'); Og=np.load(H+'hood_orig.npz')['orig']
ext={k:np.ptp(Og[L==k],0).max() for k in np.unique(L)}
T=np.zeros(len(L),bool)
for k in np.unique(L):
    m=L==k; c=Og[m].mean(0)
    if c[2]<-0.12 and c[1]>0.88 and ext[k]<=0.3: T|=m
for k in (16,71,73): T&=~(L==k)
O=bpy.data.objects; rig=O['Rig • CD_414a_Credna']; N=O[os.environ.get('HOOD','Credna • Hood revised')]
C4=np.eye(4); C4[:3,:3]=[[1,0,0],[0,0,-1],[0,1,0]]
def pose(D,JI):
    eff={}
    for b in rig.data.bones:
        d=C4@D[JI[b.name]]@C4.T if b.name in JI else (eff[b.parent.name] if b.parent else np.eye(4))
        eff[b.name]=d; dp=eff[b.parent.name] if b.parent else np.eye(4); Ml=np.array(b.matrix_local)
        rig.pose.bones[b.name].matrix_basis=Matrix((np.linalg.inv(Ml)@np.linalg.inv(dp)@d@Ml).tolist())
    bpy.context.view_layer.update()
OUT=('Credna • CD_414a_Body','Credna • CD_414a_Dress','Credna • CD_414a_Keep','Credna • CD_414a_Add')
me0=N.data; me0.calc_loop_triangles(); HT=[tuple(t.vertices) for t in me0.loop_triangles if not T[t.vertices[0]]]
def ev(o):
    deps=bpy.context.evaluated_depsgraph_get(); e=o.evaluated_get(deps); me=e.to_mesh()
    P=np.array([(e.matrix_world@v.co)[:] for v in me.vertices]); e.to_mesh_clear(); return P
for pb in rig.pose.bones: pb.matrix_basis=Matrix.Identity(4)
bpy.context.view_layer.update()
V0=ev(N); bvh=BVHTree.FromPolygons([Vector(p) for p in V0],HT)
# hood inner side: the hood is worn over the body; inner = toward the body's spine axis
ANC=[];mats={}
for nm in OUT:
    o=O[nm]; P=ev(o)
    vm={}
    for poly in o.data.polygons:
        for v in poly.vertices: vm.setdefault(v,o.material_slots[poly.material_index].name if o.material_slots else '')
    for i,p in enumerate(P):
        q,nn,ti,dist=bvh.find_nearest(Vector(p),0.04)
        if q is None: continue
        A=V0[list(HT[ti])]; v0,v1=A[1]-A[0],A[2]-A[0]; v2=np.array(q[:])-A[0]; d00,d01,d11=v0@v0,v0@v1,v1@v1
        den=d00*d11-d01*d01; b1=(d11*(v2@v0)-d01*(v2@v1))/den; b2=(d00*(v2@v1)-d01*(v2@v0))/den
        nrm=np.cross(v0,v1); nrm/=np.linalg.norm(nrm); s0=(p-np.array(q[:]))@nrm
        if abs(s0)<1e-5: continue
        ANC.append((nm,i,ti,np.array([1-b1-b2,b1,b2]),np.sign(s0),abs(s0))); mats[(nm,i)]=vm.get(i,'')
# keep only vertices on the inner side at rest: inner = the side the body is on
bodyc=np.array(ev(O['Credna • CD_414a_Body'])).mean(0)
keep=[]
for a in ANC:
    nm,i,ti,bc,s0,d0=a; A=V0[list(HT[ti])]; q=bc@A; nrm=np.cross(A[1]-A[0],A[2]-A[0]); nrm/=np.linalg.norm(nrm)
    # the hood normal side the vertex is on vs the side pointing away from the neck/spine line
    sp=np.array(rig.matrix_world@rig.pose.bones['Jnt_C_Spine2'].head); out_dir=q-sp; out_dir[2]*=0.3
    if (nrm*s0)@out_dir<0: keep.append(a)
ANC=keep
if os.environ.get("BACK"):
    RP={nm:ev(O[nm]) for nm in OUT}
    x0,z0,z1=(float(v) for v in os.environ["BACK"].split(","))
    ANC=[a for a in ANC if RP[a[0]][a[1]][1]>0.03 and abs(RP[a[0]][a[1]][0])<x0 and z0<RP[a[0]][a[1]][2]<z1]
clip=os.environ['CLIP']; Z=np.load(H+'clips/'+clip+'.npz'); JI={n:i for i,n in enumerate(Z['joints'])}
stat=collections.defaultdict(lambda:[0,0.0,0,None]); worst={}
for f in range(0,len(Z['names']),int(os.environ.get('EVERY','1'))):
    pose(Z['D'][f].astype(float),JI); V=ev(N); Pm={nm:ev(O[nm]) for nm in OUT}; cnt=collections.Counter(); deep=collections.defaultdict(float)
    for nm,i,ti,bc,s0,d0 in ANC:
        A=V[list(HT[ti])]; q=bc@A; nrm=np.cross(A[1]-A[0],A[2]-A[0]); nrm/=np.linalg.norm(nrm)
        d=(Pm[nm][i]-q)@nrm*s0
        if d<0:
            cnt[nm]+=1; deep[nm]=max(deep[nm],-d)
            if -d>worst.get((nm,i),(0,0))[0]: worst[(nm,i)]=(-d,f)
    for nm in OUT:
        s=stat[nm]
        if cnt[nm]: s[2]+=1
        if cnt[nm]>s[0]: s[0]=cnt[nm]; s[3]=f
        s[1]=max(s[1],deep[nm])
w=sorted(worst.items(),key=lambda x:-x[1][0])[:8]
print('PLATE %-24s anchored %d '%(clip,len(ANC))+' '.join('%s max %d deep %.1f frames %d worst %s'%(nm.split('_')[-1],*stat[nm][:1],stat[nm][1]*1000,stat[nm][2],stat[nm][3]) for nm in OUT)+' frames %d WORST '%len(Z['names'])+';'.join('%s:%d:%.1f:%d:%s'%(k[0].split('_')[-1],k[1],v[0]*1000,v[1],mats[k]) for k,v in w),flush=True)
if os.environ.get('LOC'):
    for pb in rig.pose.bones: pb.matrix_basis=Matrix.Identity(4)
    bpy.context.view_layer.update()
    for (nm,i),(d,f) in w:
        p=ev(O[nm])[i]; a=[x for x in ANC if x[0]==nm and x[1]==i][0]
        print('LOC',nm.split('_')[-1],i,'rest xyz %.3f %.3f %.3f'%tuple(p),'rest gap %.1f mm'%(a[5]*1000),'depth %.1f f%d'%(d*1000,f))
