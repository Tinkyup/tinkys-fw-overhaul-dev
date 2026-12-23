"""Chain set in motion, per clip (env CLIP, EVERY; file = the blend opened): link-gap change against rest; chain
vertices sunk into each surface (closer than 1 mm to it, or on the other side of it than at rest: the side
is the sign of (p - nearest point) . face normal, taken at rest and compared per frame), by surface:
hood, body, outfit split by place (pauldron: |x|>0.11 m and above the chest bone's z-0.05 in the rest frame; the
rest of the outfit: back plate / banner); frames where hood cloth hides an upper-shell vertex seen from behind.
Prints one SINK line."""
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
def pose(D,JI):
    eff={}
    for b in rig.data.bones:
        d=C4@D[JI[b.name]]@C4.T if b.name in JI else (eff[b.parent.name] if b.parent else np.eye(4))
        eff[b.name]=d; dp=eff[b.parent.name] if b.parent else np.eye(4); Ml=np.array(b.matrix_local)
        rig.pose.bones[b.name].matrix_basis=Matrix((np.linalg.inv(Ml)@np.linalg.inv(dp)@d@Ml).tolist())
    bpy.context.view_layer.update()
NAMES=('Credna • Hood revised','Credna • CD_414a_Body','Credna • CD_414a_Dress','Credna • CD_414a_Keep','Credna • CD_414a_Add')
me0=N.data; me0.calc_loop_triangles(); HT=[tuple(t.vertices) for t in me0.loop_triangles if not T[t.vertices[0]]]
for pb in rig.pose.bones: pb.matrix_basis=Matrix.Identity(4)
bpy.context.view_layer.update()
def meshes():
    deps=bpy.context.evaluated_depsgraph_get(); out={}
    for nm in NAMES:
        e=O[nm].evaluated_get(deps); me=e.to_mesh(); me.calc_loop_triangles()
        P=np.array([(e.matrix_world@v.co)[:] for v in me.vertices]); t=HT if nm==NAMES[0] else [tuple(x.vertices) for x in me.loop_triangles]
        out[nm]=(P,t); e.to_mesh_clear()
    return out
M0=meshes(); P0=M0[NAMES[0]][0][T]; lab=L[T]; ks=np.unique(lab)
# outfit triangles split by rest position: pauldron vs the rest
def split(nm):
    P,t=M0[nm]; c=np.array([P[list(x)].mean(0) for x in t]); return (np.abs(c[:,0])>0.11)&(c[:,2]>1.30)
SPL={nm:split(nm) for nm in NAMES[2:]}
pairs=[]
for i,a in enumerate(ks):
    for b in ks[i+1:]:
        d,_=cKDTree(P0[lab==b]).query(P0[lab==a])
        if d.min()<0.005: pairs.append((a,b,d.min()))
SH=np.isin(lab,(117,118,111,112))
clip=os.environ['CLIP']; Z=np.load(H+'clips/'+clip+'.npz'); JI={n:i for i,n in enumerate(Z['joints'])}
cnt={k:[] for k in ('hood','body','pauldron','backplate/banner')}; hid=[]; worst=0
def bvhs(M):
    B={}
    B['hood']=BVHTree.FromPolygons([Vector(p) for p in M[NAMES[0]][0]],M[NAMES[0]][1])
    B['body']=BVHTree.FromPolygons([Vector(p) for p in M[NAMES[1]][0]],M[NAMES[1]][1])
    for key,sel in (('pauldron',True),('backplate/banner',False)):
        ap=[];at=[]
        for nm in NAMES[2:]:
            Pm,t=M[nm]; o=len(ap); ap+=[Vector(p) for p in Pm]; at+=[tuple(o+i for i in x) for x,s in zip(t,SPL[nm]) if s==sel]
        B[key]=BVHTree.FromPolygons(ap,at)
    return B
B0=bvhs(M0); SIDE={}
for key,b in B0.items():
    sd=[]
    for p in P0[::2]:
        q,nn,_,dist=b.find_nearest(Vector(p),0.03)
        sd.append(0 if q is None else np.sign((Vector(p)-q).dot(nn)))
    SIDE[key]=sd
rest0={k:sum(1 for p in P0[::2] if (lambda r:r[0] is not None and r[3]<0.001)(b.find_nearest(Vector(p),0.03))) for k,b in B0.items()}
for f in range(0,len(Z['names']),int(os.environ.get('EVERY','4'))):
    pose(Z['D'][f].astype(float),JI); M=meshes(); P=M[NAMES[0]][0][T]
    for a,b,d0 in pairs:
        d,_=cKDTree(P[lab==b]).query(P[lab==a]); worst=max(worst,abs(d.min()-d0))
    B=bvhs(M)
    if f==0 or not SIDE:
        pass
    for key,b in B.items():
        n=0
        for j,p in enumerate(P[::2]):
            q,nn,_,dist=b.find_nearest(Vector(p),0.03)
            if q is None: continue
            sd=np.sign((Vector(p)-q).dot(nn))
            if dist<0.001 or (SIDE[key][j]!=0 and sd!=SIDE[key][j]): n+=1
        cnt[key].append(n)
    pb=rig.pose.bones['Jnt_C_Spine2']; Rb=np.array(rig.matrix_world.to_3x3())@np.array(pb.matrix.to_3x3())@np.linalg.inv(np.array(pb.bone.matrix_local.to_3x3()))
    h=0
    for az in (0,40,-40):
        a=np.radians(az); dv=Vector(Rb@np.array([np.sin(a)*np.cos(np.radians(15)),np.cos(a)*np.cos(np.radians(15)),np.sin(np.radians(15))]))
        for p in P[SH][::2]:
            if B['hood'].ray_cast(Vector(p)+dv*0.001,dv,0.5)[0] is not None: h+=1
    hid.append(h)
print('SINK %s %-24s link %.6f '%(os.path.basename(bpy.data.filepath),clip,worst)+' '.join('%s mean %.2f max %d frames %d/%d'%(k.replace(' ','_'),np.mean(v),max(v),sum(x>0 for x in v),len(v)) for k,v in cnt.items())+' shellhood mean %.2f max %d frames %d/%d'%(np.mean(hid),max(hid),sum(x>0 for x in hid),len(hid)),flush=True)
