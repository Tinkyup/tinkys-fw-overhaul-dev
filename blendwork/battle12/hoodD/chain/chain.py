"""Credna special outfit: the back accessory ported from the vanilla CD_006 as ONE rigid piece, then placed
with one rigid transform (owner 2026-12-23: "port it from the original outfit exactly and then adjust placement").
Set = TRIM (hood_comp pieces with orig centre z<-0.12, y>0.88, extent <=0.3: shells, beads, links, heart,
drop, tassels, the three knots). Vanilla positions: hood_orig.npz 'orig' (game frame) -> Blender frame.
Placement: x = 0 (centred, symmetric), rotation about the left-right axis only, translation in height and
depth; searched on the installed hood D at rest so that, seen from the back (level and 15 deg from above),
no set vertex is hidden by the hood cloth or banner, with the smallest move from the fit to the old x06 set.
Weights: the whole set on Jnt_C_Spine2 1.0. Reads p7.blend, writes p8.blend and chain.json."""
import bpy, numpy as np, json, os, itertools
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H='/home/claude/deliver195/native12/credna-hood/blender/'
L=np.load(H+'hood_comp.npy'); Og=np.load(H+'hood_orig.npz')['orig']
C=np.array([[1,0,0],[0,0,-1],[0,1,0]],float)
ext={k:np.ptp(Og[L==k],0).max() for k in np.unique(L)}
T=np.zeros(len(L),bool)
for k in np.unique(L):
    m=L==k; c=Og[m].mean(0)
    if c[2]<-0.12 and c[1]>0.88 and ext[k]<=0.3: T|=m
X=bpy.data.objects['Credna • Original • CD_006_Dress']; N=bpy.data.objects['Credna • Hood revised']
PX=np.array([v.co for v in X.data.vertices]); PN=np.array([v.co for v in N.data.vertices])
# The three knots on the hood (pieces 16, 71, 73: the gold diamond trim lying on the hood cloth) are not
# part of the chain; they stay as installed with hood D.
DECAL=[16,71,73]
for k in DECAL: T&=~(L==k)
# Uniform scale: the x06 robe is the vanilla robe fitted to the class body; one factor for the whole robe
# (rms radius of every non-set vertex about its centre, x06 / vanilla).
VA=Og@C.T; ns=~T
SC0=float(np.sqrt(((PX[ns]-PX[ns].mean(0))**2).sum(1).mean()/((VA[ns]-VA[ns].mean(0))**2).sum(1).mean()))
SC=1.0  # robe ratio SC0 is 1.012: within fitting noise, so no scale
print('robe size ratio x06/vanilla %.4f; scale used %.1f'%(SC0,SC))
V=VA[T]                            # vanilla set, Blender frame
c0=V.mean(0); V=c0+(V-c0)*SC
# symmetric start: pitch-only fit of the vanilla set to the set as installed with hood D (p7), whose shells sit
# just below the hood's lower corners; the shells (largest discs, 117/118) are weighted 20x so they land there.
def Rx(a): c,s=np.cos(a),np.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
tgt=PN[T]; Wt=np.where(np.isin(L[T],[117,118,111,112,98,99]),20.,1.); Wt/=Wt.sum()
best=None
for a in np.radians(np.arange(-40,20.01,0.25)):
    Q=(V-c0)@Rx(a).T; t=((tgt-Q)*Wt[:,None]).sum(0); t[0]=0; e=(np.linalg.norm(Q+t-tgt,axis=1)*Wt).sum()
    if best is None or e<best[0]: best=(e,a,t)
e0,a0,t0=best
sh=np.isin(L[T],[117,118]); print('shell centre, installed %s'%np.round(tgt[sh].mean(0),3))
print('fit to installed hood D set (shell-weighted): pitch %.2f deg, centre %s, mean residual %.4f m'%(np.degrees(a0),np.round(t0,4),e0))
# hood D at rest: cloth + banner (everything but the set)
me=N.data; me.calc_loop_triangles(); tri=[t.vertices[:] for t in me.loop_triangles if not T[t.vertices[0]]]
bvh=BVHTree.FromPolygons([Vector(p) for p in PN],tri)
# what lies behind the set: hood, banner and the body layers of the outfit (armour plates, pauldrons)
allp=[Vector(p) for p in PN]; allt=list(tri)
for nm in ('Credna • CD_414a_Body','Credna • CD_414a_Dress','Credna • CD_414a_Keep','Credna • CD_414a_Add'):
    ob=bpy.data.objects[nm]; m2=ob.data; m2.calc_loop_triangles(); o=len(allp)
    allp+=[ob.matrix_world@v.co for v in m2.vertices]; allt+=[tuple(o+i for i in t.vertices) for t in m2.loop_triangles]
bvh=BVHTree.FromPolygons(allp,allt)
# hood cloth alone (not banner): the shells must not lie over it, seen straight from the back
cloth=np.array([0.19<=ext[k]<0.5 for k in L])
ctri=[t for t in tri if cloth[t[0]]]
bvc=BVHTree.FromPolygons([Vector(p) for p in PN],ctri)
SHELL=np.isin(L[T],[117,118,111,112,98,99])
def over_hood(P):
    return sum(bvc.ray_cast(Vector(p),Vector((0,-1,0)),0.3)[0] is not None for p in P[SHELL])
el=np.radians(15); VIEWS=[np.array([0,1.,0]),np.array([0,np.cos(el),np.sin(el)])]   # toward the camera behind
OBJ=np.concatenate([np.zeros(len(tri),int)]+[np.full(len(bpy.data.objects[nm].data.loop_triangles),i+1) for i,nm in enumerate(('Credna • CD_414a_Body','Credna • CD_414a_Dress','Credna • CD_414a_Keep','Credna • CD_414a_Add'))])
def hidden(P,who=False):
    h=0; W={}
    for d in VIEWS:
        dv=Vector(d)
        for p in P:
            l,_,fi,_=bvh.ray_cast(Vector(p+d*0.001),dv,1.0)
            if l is not None: h+=1; W[int(OBJ[fi])]=W.get(int(OBJ[fi]),0)+1
    return (h,W) if who else h
def gap(P):
    g=[]
    for p in P:
        l,_,_,dd=bvh.ray_cast(Vector(p),Vector((0,-1,0)),0.3)
        g.append(dd if l is not None else 0.3)
    return np.array(g)
def place(da,dy,dz):
    return (V-c0)@Rx(a0+da).T+t0+np.array([0,dy,dz])
res=[]
# only the visible face of the set matters for the gap: vertices whose ray to the camera is free
for da,dy,dz in itertools.product(np.radians(np.arange(-30,6.1,3)),np.arange(-0.03,0.0301,0.005),np.arange(-0.06,0.0001,0.005)):
    P=place(da,dy,dz)
    if over_hood(P): continue
    h=hidden(P)
    if h: continue
    g=gap(P); gm=float(np.median(g)); res.append((h,abs(dz)*float(os.environ.get("WZ","1"))+gm,da,dy,dz,gm))
res.sort(key=lambda r:r[1])
h,cost,da,dy,dz,_=res[0]
P=place(da,dy,dz); g=gap(P)
print('shell centre, new %s'%np.round(P[sh].mean(0),3)); print('placement: hidden %d, extra pitch %.1f deg, out %.3f m, down %.3f m; gap to hood/banner behind: median %.4f max %.4f'%(h,np.degrees(da),dy,-dz,np.median(g),g.max()))
for k in np.unique(L[T]):
    m=L[T]==k; print('piece %d ctr %s gap behind median %.3f'%(k,np.round(P[m].mean(0),3),np.median(g[m])))
for dy_ in (0,0.01,0.02):
    for da_ in np.radians([-12,-6,0]):
        print('dy %.2f da %.0f -> hidden/by-object'%(dy_,np.degrees(da_)),hidden(place(da_,dy_,dz),True))
print('best eight',[(round(np.degrees(r[2]),1),round(r[3],3),round(r[4],3),round(r[5],3)) for r in res[:8]])
print('no move (fit only): hidden',hidden(place(0,0,0)),'shell verts over the hood',over_hood(place(0,0,0)),'of',SHELL.sum())
# exactness: every piece's offset from the set centre matches the vanilla set up to the one rotation
Rt=Rx(a0+da); dev=np.abs((P-P.mean(0))-(V-V.mean(0))@Rt.T).max(); print('max deviation from the vanilla set after the rigid transform: %.2e m'%dev)
# symmetry: shells (largest discs) and tassels left vs right
idx=np.flatnonzero(T); LP={}
for k in np.unique(L[T]):
    m=L[idx]==k; LP[int(k)]=P[m].mean(0)
pairs=[(a,b) for a in LP for b in LP if a<b and abs(LP[a][0]+LP[b][0])<1e-4 and abs(LP[a][0])>0.01 and abs(LP[a][2]-LP[b][2])<0.02]
print('left/right height difference over %d mirrored pieces: max %.2e m'%(len(pairs),max(abs(LP[a][2]-LP[b][2]) for a,b in pairs)))
for i,p in zip(idx,P): me.vertices[i].co=p
for i in idx:
    for g_ in list(me.vertices[int(i)].groups): N.vertex_groups[g_.group].remove([int(i)])
    N.vertex_groups['Jnt_C_Spine2'].add([int(i)],1.0,'REPLACE')
me.update()
json.dump(dict(scale=SC,pitch_fit=float(np.degrees(a0)),extra_pitch=float(np.degrees(da)),out=dy,down=-dz,centre=[float(x) for x in t0],hidden=h,dev=float(dev)),open(H+'chain.json','w'))
bpy.ops.wm.save_as_mainfile(filepath=H+'p8.blend',relative_remap=False); print('saved p8.blend')
