"""Credna chain, step 3 (owner card 2026-12-23 04:38Z "Lower it so shells lie flat"): the rigid port (p8) first lowered as a whole by the least DZ that lets every shell clear the hood corners (no hood cloth straight behind a shell vertex, none in front of it), then bent with the same single smooth field as step 2. Writes p10.blend, chain3.json.
Step 2 text follows.
Credna chain, step 2 (owner card 2026-12-23 04:18Z "Lay it closer to the back first"): the rigid port (p8)
bent as a whole toward the back with one smooth field, so it rests a few mm off what is under it.
Field: push along -y (toward the body) d(x,z) = c . [1, z', z'^2, x^2, x^2 z', x^4], z'=z-1.30, even in x
(left/right symmetric). Fitted (SLSQP) so each vertex with a surface straight behind it (hood, banner, outfit
at rest) ends TARGET m off it, never closer than MIN; vertices with nothing straight behind (tassels at the
sides) follow the field and must stay MIN from the nearest surface. Every piece moves by the same smooth field,
nothing individually. Reads p8.blend, writes p9.blend, chain2.json."""
import bpy,numpy as np,json,os
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from scipy.optimize import minimize
from scipy.spatial import cKDTree
H='/home/claude/deliver195/native12/credna-hood/blender/'
TARGET=float(os.environ.get('TARGET','0.006')); MIN=float(os.environ.get('MIN','0.004'))
L=np.load(H+'hood_comp.npy'); Og=np.load(H+'hood_orig.npz')['orig']
C=np.array([[1,0,0],[0,0,-1],[0,1,0]],float)
ext={k:np.ptp(Og[L==k],0).max() for k in np.unique(L)}
T=np.zeros(len(L),bool)
for k in np.unique(L):
    m=L==k; c=Og[m].mean(0)
    if c[2]<-0.12 and c[1]>0.88 and ext[k]<=0.3: T|=m
for k in (16,71,73): T&=~(L==k)
O=bpy.data.objects; rig=O['Rig • CD_414a_Credna']; N=O['Credna • Hood revised']
for pb in rig.pose.bones: pb.matrix_basis=Matrix.Identity(4)
bpy.context.view_layer.update(); deps=bpy.context.evaluated_depsgraph_get()
def evm(nm):
    e=O[nm].evaluated_get(deps); me=e.to_mesh(); me.calc_loop_triangles()
    P=[e.matrix_world@v.co for v in me.vertices]; t=[tuple(x.vertices) for x in me.loop_triangles]; e.to_mesh_clear(); return P,t
P,t=evm('Credna • Hood revised'); allp=list(P); allt=[x for x in t if not T[x[0]]]
for nm in ('Credna • CD_414a_Body','Credna • CD_414a_Dress','Credna • CD_414a_Keep','Credna • CD_414a_Add'):
    p,tt=evm(nm); o=len(allp); allp+=p; allt+=[tuple(o+i for i in x) for x in tt]
bvh=BVHTree.FromPolygons(allp,allt)
PN=np.array([v.co for v in N.data.vertices]); S=PN[T].copy(); idx=np.flatnonzero(T); lab=L[T]
HT_=[x for x in t if not T[x[0]]]; bvh_h=BVHTree.FromPolygons(P,HT_)
SHELLS0=(117,118,111,112,98,99,45,46,48,49,94,95); shm=np.isin(lab,SHELLS0)
def hoodhits(Sx):
    n=0
    for p in Sx[shm]:
        a=bvh.ray_cast(Vector(p),Vector((0,-1,0)),0.3); b=bvh_h.ray_cast(Vector(p),Vector((0,1,0)),0.3)
        ha=bvh_h.ray_cast(Vector(p),Vector((0,-1,0)),0.3)
        if (a[0] is not None and ha[0] is not None and abs(a[3]-ha[3])<1e-6) or b[0] is not None: n+=1
    return n
MARGIN=float(os.environ.get('MARGIN','0.005')); DZ=None
for k_ in range(0,41):
    dz=0.0025*k_; Sx=S.copy(); Sx[:,2]-=dz; n=hoodhits(Sx)
    print('lower %.4f m: shell vertices over or under the hood %d of %d'%(dz,n,shm.sum()))
    if n==0 and DZ is None:
        Sy=S.copy(); Sy[:,2]-=dz+MARGIN
        if hoodhits(Sy)==0: DZ=dz+MARGIN; break
DZ=float(os.environ.get('DZ',DZ if DZ is not None else 0)); print('LOWER the set by %.4f m (least clear drop + %.3f m margin)'%(DZ,MARGIN))
S[:,2]-=DZ
def basis(S):
    x2=S[:,0]**2; z=S[:,2]-1.30
    return np.stack([np.ones(len(S)),z,z*z,x2,x2*z,x2*x2],1)
B=basis(S)
g=np.full(len(S),np.nan)
for i,p in enumerate(S):
    r=bvh.ray_cast(Vector(p),Vector((0,-1,0)),0.3)
    if r[0] is not None: g[i]=r[3]
hit=~np.isnan(g)
print('vertices with a surface straight behind: %d of %d'%(hit.sum(),len(S)))
sc=np.array([1,10,100,30,300,1000.])
def d_of(c): return B@(c/sc)
# penalty on the push varying inside a piece (that bends the piece); shells (flat discs) weighted most
SW=float(os.environ.get('SW','50'))
SHELLS=(117,118,111,112,98,99,45,46,48,49,94,95)
PW={kk:(1. if kk in SHELLS else float(os.environ.get('CORDW','0'))) for kk in np.unique(lab)}
GR=[(lab==kk,PW[kk]) for kk in np.unique(lab)]
def bendpen(d): return sum(w*((d[m]-d[m].mean())**2).sum() for m,w in GR)
# penalty on the push varying inside a piece (that bends the piece); shells (flat discs) weighted most
SW=float(os.environ.get('SW','50'))
SHELLS=(117,118,111,112,98,99,45,46,48,49,94,95)
PW={kk:(1. if kk in SHELLS else float(os.environ.get('CORDW','0'))) for kk in np.unique(lab)}
GR=[(lab==kk,PW[kk]) for kk in np.unique(lab)]
def bendpen(d): return sum(w*((d[m]-d[m].mean())**2).sum() for m,w in GR)
obj=lambda c: float(((g[hit]-TARGET-d_of(c)[hit])**2).sum())+SW*bendpen(d_of(c))+SW*bendpen(d_of(c))
cons=[{'type':'ineq','fun':lambda c: g[hit]-MIN-d_of(c)[hit]}]
r=minimize(obj,np.zeros(6),constraints=cons,method='SLSQP',options={'maxiter':500,'ftol':1e-12})
c=r.x; d=d_of(c); print('fit',r.success,r.message,'coef',np.round(c/sc,4))
def apply(d):
    # each piece takes the rigid motion (Kabsch) that best fits the field on it: no piece changes shape
    Q=S.copy(); Q[:,1]-=d; R_=S.copy()
    for kk in np.unique(lab):
        m=lab==kk; a0=S[m].mean(0); b0=Q[m].mean(0); A=S[m]-a0; Bq=Q[m]-b0
        U,_,Vt=np.linalg.svd(A.T@Bq); Dd=np.eye(3); Dd[2,2]=np.sign(np.linalg.det(Vt.T@U.T)); R=Vt.T@Dd@U.T
        R_[m]=A@R.T+b0
    if os.environ.get('RIGID','0')=='1': return R_
    sm=np.isin(lab,SHELLS); Q[sm]=R_[sm]; return Q   # shells (flat discs and their rims) stay rigid
Q=apply(d)
# nearest-surface clearance and inside test (odd crossings along +y and -y) for every vertex
def clear(Q):
    near=np.array([bvh.find_nearest(Vector(p))[3] for p in Q])
    return near
near=clear(Q); worst=near.min()
# shrink the field where any vertex comes within MIN of a surface (no straight-behind ray: tassels)
k=1.0
while worst<MIN*0.75 and k>0.3:
    k-=0.05; Q=apply(d*k); near=clear(Q); worst=near.min()
print('field scale %.2f; nearest-surface clearance min %.4f m'%(k,worst))
gq=np.array([ (lambda r:(r[3] if r[0] is not None else np.nan))(bvh.ray_cast(Vector(p),Vector((0,-1,0)),0.3)) for p in Q])
print('gap straight behind after the bend: median %.4f min %.4f max %.4f m (before: median %.4f)'%(np.nanmedian(gq),np.nanmin(gq),np.nanmax(gq),np.nanmedian(g)))
for kk in (83,57,117,118,111,112,98,99,45,46,94,95,104,106,21,24):
    m=lab==kk; print('piece %d push %.4f, gap behind %s, nearest %.4f'%(kk,(S[m,1]-Q[m,1]).mean(),np.round(np.nanmedian(gq[m]),4) if (~np.isnan(gq[m])).any() else 'none',near[m].min()))
# links: pieces touching in the vanilla set, min distance change
V=(Og@C.T)[T]
ks=np.unique(lab); pairs=[]
for i,a in enumerate(ks):
    for b in ks[i+1:]:
        dd,_=cKDTree(V[lab==b]).query(V[lab==a])
        if dd.min()<0.005: pairs.append((a,b,dd.min()))
lg=max(abs(cKDTree(Q[lab==b]).query(Q[lab==a])[0].min()-d0) for a,b,d0 in pairs)
print('link pairs %d; largest link-gap change against the original %.5f m'%(len(pairs),lg))
# piece shape change by the bend (max vertex move relative to its piece's rigid best fit)
pd=0
for kk in ks:
    m=lab==kk; A=S[m]-S[m].mean(0); Bq=Q[m]-Q[m].mean(0); U,_,Vt=np.linalg.svd(A.T@Bq); R=(U@Vt).T
    e_=np.abs(A@R.T-Bq).max(); pd=max(pd,e_)
    if e_>0.002: print('  piece %d (%d verts, extent %.3f) bends %.4f m'%(kk,m.sum(),np.ptp(S[m],0).max(),e_))
print('largest in-piece shape change %.5f m'%pd)
mir=0
for kk in ks:
    m=lab==kk; cc=Q[m].mean(0)
    for kb in ks:
        mb=lab==kb; cb=Q[mb].mean(0)
        if kb!=kk and abs(cc[0]+cb[0])<2e-3 and abs(cc[0])>0.01 and np.linalg.norm(S[m].mean(0)[[1,2]]-S[mb].mean(0)[[1,2]])<0.003: mir=max(mir,np.abs(cc[[1,2]]-cb[[1,2]]).max())
print('mirrored piece pairs: largest left/right difference %.5f m'%mir)
for kk in (104,106,58,59):
    m=lab==kk; print('tassel %d length (z extent): original %.4f, installed x06 %.4f, new %.4f'%(kk,np.ptp(V[lab==kk][:,2]),np.ptp(np.array([v.co for v in O['Credna • Original • CD_006_Dress'].data.vertices])[idx[m]][:,2]),np.ptp(Q[m][:,2])))
me=N.data
for i,p in zip(idx,Q): me.vertices[int(i)].co=p
me.update()
json.dump(dict(lower=DZ,coef=[float(x) for x in c/sc],scale=float(k),target=TARGET,min=MIN,link_gap=float(lg),shape=float(pd),clear=float(worst)),open(H+os.environ.get('OUT','chain3')+'.json','w'))
bpy.ops.wm.save_as_mainfile(filepath=H+os.environ.get('OUT','p10')+'.blend',relative_remap=False); print('saved p10.blend')
