import sys,numpy as np,zstandard
sys.path.insert(0,'/home/claude/native12')
from divine import read
import armour as A
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
d=zstandard.ZstdDecompressor().decompress(open('/home/claude/deliver195/native12/sash-study/after/CD_x04.bfres.zst','rb').read(),max_output_size=1<<30)
S=A.bfres_shapes(d); body=S[0][1]
kd=cKDTree(body)
for i in (1,3):
    nm,p,tex,t,a=S[i]; t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])]
    n=len(p); e=np.r_[t[:,[0,1]],t[:,[1,2]]]
    k,lab=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(n,n)),directed=False); tl=lab[t[:,0]]
    for c in np.unique(tl):
        vs=np.unique(t[tl==c]); P=p[vs]
        reg=(P[:,1]>1.1)&(P[:,1]<1.34)&(np.abs(P[:,0])<0.17)&(P[:,2]>0.03)
        if reg.mean()<0.3: continue
        dd,_=kd.query(P[reg])
        print(i,'comp',c,len(vs),'verts',(tl==c).sum(),'tris bbox',np.round(P.min(0),3),np.round(P.max(0),3),'to body median %.4f'%np.median(dd))
