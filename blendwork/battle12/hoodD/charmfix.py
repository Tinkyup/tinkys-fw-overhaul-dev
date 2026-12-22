"""Hood D: banner top tucked under the new hood's lower back edge and the charm set restored, both placed
relative to the new hood the way the installed x06 hood has them. x06 ('Credna • Original • CD_006_Dress')
and 'Credna • Hood revised' share the robe's vertex order, so the hood cloth gives a displacement field
x06 -> new. Charm pieces: each moved rigidly (translation only) by the field at its centroid.
Banner: vertices near the hood moved by the field, fading to unchanged over FADE m. Moved banner vertices
take the nearest cloth vertex's weights in proportion. Saves OUT."""
import bpy, numpy as np, os
from scipy.spatial import cKDTree
H='/home/claude/deliver195/native12/credna-hood/blender/'
L=np.load(H+'hood_comp.npy'); Og=np.load(H+'hood_orig.npz')['orig']
X=bpy.data.objects['Credna • Original • CD_006_Dress']; N=bpy.data.objects['Credna • Hood revised']
assert np.allclose(np.array(X.matrix_world),np.eye(4)) and np.allclose(np.array(N.matrix_world),np.eye(4))
PX=np.array([v.co for v in X.data.vertices]); PN=np.array([v.co for v in N.data.vertices])
assert len(PX)==len(PN)==len(L)
ext={k:np.ptp(Og[L==k],0).max() for k in np.unique(L)}
cloth=np.array([0.19<=ext[k]<0.5 for k in L]); banner=np.array([ext[k]>=0.5 for k in L])
kill=np.zeros(len(L),bool)
for k in np.unique(L):
    m=L==k; c=Og[m].mean(0)
    if c[2]<-0.12 and c[1]>0.88 and ext[k]<=0.3: kill|=m
print('banner x06 vs new max diff %.5f'%np.abs(PX[banner]-PN[banner]).max(),'charm verts',kill.sum(),'cloth',cloth.sum())
# order check: charm pieces in x06 sit on the back at chest height
print('charm x06 centre',np.round(PX[kill].mean(0),3),'extent',np.round(np.ptp(PX[kill],0),3))
D=PN[cloth]-PX[cloth]; T=cKDTree(PX[cloth]); ci=np.flatnonzero(cloth)
R=float(os.environ.get('R','0.04'))
def field(p):
    d,i=T.query(p,k=24); w=np.exp(-(d/R)**2)+1e-12; return (D[i]*w[:,None]).sum(0)/w.sum(), d[0], ci[i[0]]
out=PN.copy()
for k in np.unique(L[kill]):
    m=(L==k)&kill; t,_,_=field(PX[m].mean(0)); out[m]=PX[m]+t
FADE=float(os.environ.get('FADE','0.06')); moved=[]
bw=np.abs(PX[banner,0]).max()
over=kill&(np.abs(PX[:,0])<bw)
zc0=PX[over,2].min()-0.01
print('banner half-width %.3f; charms over the banner down to z %.3f'%(bw,zc0+0.01))
for i in np.flatnonzero(banner):
    t,d0,j=field(PX[i]); f=float(np.clip(1-(zc0-PX[i,2])/FADE,0,1))
    if f>0: out[i]=PX[i]+f*t; moved.append((i,f,j))
print('banner verts moved',len(moved),'max shift %.4f'%max(np.linalg.norm(out[i]-PX[i]) for i,_,_ in moved))
other=~(cloth|banner|kill)
print('other pieces (belt trims etc.) restored to x06:',int(other.sum()),'verts, max move %.4f'%np.abs(PN[other]-PX[other]).max())
out[other]=PX[other]
for i,v in enumerate(N.data.vertices): v.co=out[i]
# charm weights: as on x06 (same bone names)
def wts(ob,i): return {ob.vertex_groups[g.group].name:g.weight for g in ob.data.vertices[i].groups if g.weight>0}
def setw(i,w):
    i=int(i)
    for g in list(N.data.vertices[i].groups): N.vertex_groups[g.group].remove([i])
    for nm,x in w.items():
        if x<=0: continue
        vg=N.vertex_groups.get(nm) or N.vertex_groups.new(name=nm); vg.add([i],x,'REPLACE')
REMAP={'Jnt_C_Mant0':'Jnt_C_Spine2','Jnt_L_CapeFront0':'Jnt_L_Clavicle','Jnt_L_CapeBack0':'Jnt_L_Clavicle','Jnt_R_CapeFront0':'Jnt_R_Clavicle','Jnt_R_CapeBack0':'Jnt_R_Clavicle'}
def rm(w):
    o={}
    for k,x in w.items(): o[REMAP.get(k,k)]=o.get(REMAP.get(k,k),0)+x
    return o
for i in np.flatnonzero(kill|other): setw(i,rm(wts(X,i)))
for i,f,j in moved:
    a=rm(wts(N,i)); b=rm(wts(N,j)); w={k:(1-f)*a.get(k,0)+f*b.get(k,0) for k in set(a)|set(b)}; s=sum(w.values()); setw(i,{k:x/s for k,x in w.items()})
N.data.update()
bad=[g.name for g in N.vertex_groups if g.name in REMAP and any(g.index in [x.group for x in v.groups if x.weight>0] for v in N.data.vertices)]
print('cape/mant groups still weighted:',bad)
bpy.ops.wm.save_as_mainfile(filepath=H+os.environ['OUT'],relative_remap=False)
print('saved',os.environ['OUT'])
