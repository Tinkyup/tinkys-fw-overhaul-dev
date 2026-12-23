import sys,numpy as np
sys.path.insert(0,'/home/claude/native12')
from divine import read,path,work
import armour as A
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
stage=(work/'latest.txt').read_text().strip(); d=bytearray(read(work/stage/'Mods',path('x04','bfres')))
nm,p,tex,t,a=A.bfres_shapes(d)[1]
n=len(p); e=np.r_[t[:,[0,1]],t[:,[1,2]]]
g=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(n,n))
k,lab=connected_components(g,directed=False)
tl=lab[t[:,0]]
rows=[]
for c in np.unique(tl):
    vs=np.unique(t[tl==c]); P=p[vs]
    if np.ptp(P[:,0])>0.2 and P[:,1].min()>1.0 and P[:,1].max()<1.56 and np.ptp(P[:,1])>0.3 and len(vs)<200:
        rows.append((len(vs),(tl==c).sum(),c,np.round(P.min(0),3),np.round(P.max(0),3)))
for r in sorted(rows,reverse=True)[:25]: print(r)
