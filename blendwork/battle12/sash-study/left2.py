import sys,numpy as np,zstandard
sys.path.insert(0,'/home/claude/native12')
from divine import read
import armour as A
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
d=zstandard.ZstdDecompressor().decompress(open('/home/claude/deliver195/native12/sash-study/after/CD_x04.bfres.zst','rb').read(),max_output_size=1<<30)
for i,(nm,p,tex,t,a) in enumerate(A.bfres_shapes(d)):
    if nm.startswith('Shadow') or 'Grad' in nm: continue
    t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])]
    n=len(p); e=np.r_[t[:,[0,1]],t[:,[1,2]]]
    k,lab=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(n,n)),directed=False); tl=lab[t[:,0]]
    for c in np.unique(tl):
        vs=np.unique(t[tl==c]); P=p[vs]
        if len(vs)>2000: continue
        inbox=(P[:,0]>0.03)&(P[:,0]<0.16)&(P[:,1]>1.1)&(P[:,1]<1.32)&(P[:,2]>0.05)
        if inbox.mean()>0.5 and np.ptp(P[:,1])>0.05:
            print(i,nm,'comp',c,len(vs),'verts bbox',np.round(P.min(0),3),np.round(P.max(0),3))
