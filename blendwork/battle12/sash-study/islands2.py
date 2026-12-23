import sys,numpy as np,zstandard
sys.path[:0]=['/home/claude/native12','/home/claude/blendwork']
from divine import read
import armour as A
from recut import parts,REMOVE,RETIRED,SOURCE
from scipy.spatial import cKDTree
Z=zstandard.ZstdDecompressor()
B=Z.decompress(open('/home/claude/deliver195/native12/sash-study/before/CD_x04.bfres.zst','rb').read(),max_output_size=1<<30)
Aft=Z.decompress(open('/home/claude/deliver195/native12/sash-study/after/CD_x04.bfres.zst','rb').read(),max_output_size=1<<30)
_,p,u,tb,_=A.bfres_shapes(B)[1]; ta=A.bfres_shapes(Aft)[1][3]
gone=(ta[:,0]==ta[:,1])&(ta[:,1]==ta[:,2])&~((tb[:,0]==tb[:,1])&(tb[:,1]==tb[:,2]))
G=np.unique(tb[gone]); PG=p[G]; UG=u[G]
for name,f in (('CD_004','CD/004/CD_004'),('CD_420a','CD/420a/CD_420a')):
    _,p0,u0,t0,_=A.bfres_shapes(Z.decompress(open('/mnt/user-data/uploads/131072/romfs/Character/'+f+'.bfres.zst','rb').read(),max_output_size=1<<30))[1]
    lab0=parts(p0,t0)
    # UV match (UVs survive fitting better than positions)
    kd=cKDTree(u0); du,iu=kd.query(UG); dp=np.linalg.norm(p0[iu]-PG,axis=1)
    vl=lab0[np.searchsorted(np.arange(len(p0)),0)] if False else None
    vertlab=np.full(len(p0),-1); vertlab[t0.ravel()]=np.repeat(lab0,3)
    import collections
    print(name,'UV nearest: median uv dist %.5f, max %.5f; pos dist median %.3f'%(np.median(du),du.max(),np.median(dp)),'islands',collections.Counter(vertlab[iu][du<1e-3].tolist()).most_common(8))
