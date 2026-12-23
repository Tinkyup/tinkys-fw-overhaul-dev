exec(open('/home/claude/deliver195/native12/credna-up/common.py').read())
from mathutils.bvhtree import BVHTree
import collections
gx=np.full(len(T),-1); gx[np.flatnonzero(T)]=np.arange(T.sum()); CTr=[tuple(gx[v] for v in x) for x in M0[RN][1] if T[x[0]]]
A=BVHTree.FromPolygons([Vector(p) for p in P0],CTr)
TC=np.load('/home/claude/deliver195/native12/credna-up/dress_comp.npy'); WH=np.load('/home/claude/deliver195/native12/credna-up/white.npz')['white']
for nm in NAMES[1:]+('STOLE',):
    if nm=='STOLE': V=M0[RN][0]; t=STOLET
    else: V,t=M0[nm]
    B=BVHTree.FromPolygons([Vector(p) for p in V],t); c=collections.Counter()
    for i,j in A.overlap(B):
        k=int(lab[CTr[i][0]])
        if k in (98,99,114,116,90,92,45,48,117,118): c[(k,int(TC[j]) if nm.endswith('Dress') else -1, bool(WH[j]) if nm.endswith('Dress') else None)]+=1
    if c: print(nm,dict(c.most_common(12)))
    if nm.endswith('Dress'):
        for comp in sorted(set(k[1] for k in c)):
            m=TC==comp; tri=np.array(t)[m]; print('   comp',comp,'tris',m.sum(),'centre',np.round(V[tri].mean((0,1)),3),'zr',np.round(V[tri][:,:,2].min(),3),np.round(V[tri][:,:,2].max(),3))
