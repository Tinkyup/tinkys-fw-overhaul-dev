"""Hood D, step 2 (v2): the charm set follows the new hood as three rigid clusters, so nothing bends or tears.
Decals (pieces lying on the hood cloth in x06: 16, 71, 73) take the nearest new cloth vertex's weights per
vertex, no move. The rest: left cluster (x < -SIDE), right cluster (x > SIDE: shell, its tassel), centre
(|x| < CEN: heart, drop). Each cluster gets one weight set, the Gaussian average (R) of the new hood surface's
weights around its anchor (shell top / heart top), and one outward push (PUSH m along the surface normal
there). String beads between centre and sides take, per piece, the blend of the two sets by |x|, and the
blended push, so the string stays joined. Saves OUT."""
import bpy, numpy as np, os
from scipy.spatial import cKDTree
H='/home/claude/deliver195/native12/credna-hood/blender/'
L=np.load(H+'hood_comp.npy'); Og=np.load(H+'hood_orig.npz')['orig']
N=bpy.data.objects['Credna • Hood revised']
P=np.array([v.co for v in N.data.vertices]); Nm=np.array([v.normal for v in N.data.vertices])
ext={k:np.ptp(Og[L==k],0).max() for k in np.unique(L)}
cloth=np.array([0.19<=ext[k]<0.5 for k in L]); surf=np.array([ext[k]>=0.19 for k in L]); kill=np.zeros(len(L),bool)
for k in np.unique(L):
    m=L==k; c=Og[m].mean(0)
    if c[2]<-0.12 and c[1]>0.88 and ext[k]<=0.3: kill|=m
R=float(os.environ.get('R','0.03')); PUSH=float(os.environ.get('PUSH','0.008'))
SIDE=float(os.environ.get('SIDE','0.14')); CEN=float(os.environ.get('CEN','0.035'))
DECAL=[16,71,73]
def wts(i): return {N.vertex_groups[g.group].name:g.weight for g in N.data.vertices[i].groups if g.weight>0}
si=np.flatnonzero(surf); T=cKDTree(P[surf]); SW=[wts(i) for i in si]
ci=np.flatnonzero(cloth); TC=cKDTree(P[cloth]); CW={i:wts(i) for i in ci}
def setw(i,w):
    i=int(i)
    for g in list(N.data.vertices[i].groups): N.vertex_groups[g.group].remove([i])
    for nm,x in w.items():
        if x<=1e-4: continue
        vg=N.vertex_groups.get(nm) or N.vertex_groups.new(name=nm); vg.add([i],x,'REPLACE')
def norm(w):
    s=sum(w.values()); w={a:b/s for a,b in w.items() if b/s>1e-3}; s=sum(w.values()); return {a:b/s for a,b in w.items()}
def surfw(pt):
    d,j=T.query(pt,k=24); g=np.exp(-(d/R)**2)+1e-12; w={}
    for jj,gg in zip(j,g):
        for nm,x in SW[jj].items(): w[nm]=w.get(nm,0)+gg*x
    n=(Nm[si[j]]*g[:,None]).sum(0); n/=np.linalg.norm(n)+1e-12
    # outward = back (+y) tilted sideways with x; the hood normal at a corner faces down, not out
    n=np.array([pt[0]*float(os.environ.get('TILT','2.0')),1.,0.]); n/=np.linalg.norm(n)
    return norm(w),n
pieces=[int(k) for k in np.unique(L[kill])]
cen={k:P[(L==k)&kill].mean(0) for k in pieces}
def top(ks):
    v=np.concatenate([P[(L==k)&kill] for k in ks]); return v[v[:,2].argmax()]
right=[k for k in pieces if k not in DECAL and cen[k][0]>SIDE]; left=[k for k in pieces if k not in DECAL and cen[k][0]<-SIDE]
centre=[k for k in pieces if k not in DECAL and abs(cen[k][0])<CEN]
mid=[k for k in pieces if k not in DECAL+right+left+centre]
A={'R':surfw(top(right)),'L':surfw(top(left)),'C':surfw(top(centre))}
print('clusters: right',right,'left',left,'centre',centre,'string',mid)
moves={}
for k in DECAL:
    for i in np.flatnonzero((L==k)&kill):
        _,j=TC.query(P[i]); setw(i,CW[ci[j]])
    P[(L==k)&kill]+=float(os.environ.get('DPUSH','0.003'))*np.array([0,1.,0])
for ks,a in ((right,'R'),(left,'L'),(centre,'C')):
    w,n=A[a]
    for k in ks:
        m=(L==k)&kill; P[m]+=PUSH*n; moves[k]=a
        for i in np.flatnonzero(m): setw(i,w)
xs=abs(np.mean([cen[k][0] for k in right]))
for k in mid:
    s='R' if cen[k][0]>0 else 'L'; t=float(np.clip((abs(cen[k][0])-CEN)/(xs-CEN),0,1))
    ws,ns=A[s]; wc,nc=A['C']; w=norm({a:(1-t)*wc.get(a,0)+t*ws.get(a,0) for a in set(ws)|set(wc)})
    n=(1-t)*nc+t*ns; m=(L==k)&kill; P[m]+=PUSH*n; moves[k]='%s%.2f'%(s,t)
    for i in np.flatnonzero(m): setw(i,w)
for i,v in enumerate(N.data.vertices): v.co=P[i]
N.data.update()
for a,(w,n) in A.items(): print(a,'weights',{k:round(v,3) for k,v in sorted(w.items(),key=lambda x:-x[1])[:5]},'push dir',np.round(n,2))
print('string',{k:moves[k] for k in mid})
bpy.ops.wm.save_as_mainfile(filepath=H+os.environ['OUT'],relative_remap=False)
print('saved',os.environ['OUT'])
