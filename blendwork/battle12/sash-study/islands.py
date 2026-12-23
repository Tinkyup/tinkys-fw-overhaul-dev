"""Which parts() islands of the personal CD_004 LOD0 dress (recut.py's REMOVE numbering) are the sash pieces removed
from CD_x04: match by shape (vertex count, bbox size) and nearest position."""
import sys,numpy as np,zstandard
sys.path[:0]=['/home/claude/native12','/home/claude/blendwork']
from divine import read
import armour as A
from recut import parts,REMOVE
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
Z=zstandard.ZstdDecompressor()
_,p0,u0,t0,_=A.bfres_shapes(Z.decompress(open('/mnt/user-data/uploads/131072/romfs/Character/CD/004/CD_004.bfres.zst','rb').read(),max_output_size=1<<30))[1]
lab0=parts(p0,t0)
B=Z.decompress(open('/home/claude/deliver195/native12/sash-study/before/CD_x04.bfres.zst','rb').read(),max_output_size=1<<30)
Aft=Z.decompress(open('/home/claude/deliver195/native12/sash-study/after/CD_x04.bfres.zst','rb').read(),max_output_size=1<<30)
_,p,u,tb,_=A.bfres_shapes(B)[1]; ta=A.bfres_shapes(Aft)[1][3]
gone=np.any(ta[:,:1]!=ta,axis=1)==False  # degenerate in after
gone=(ta[:,0]==ta[:,1])&(ta[:,1]==ta[:,2])&~((tb[:,0]==tb[:,1])&(tb[:,1]==tb[:,2]))
lab=parts(p,tb)
isl0={c:np.unique(t0[lab0==c]) for c in np.unique(lab0)}
for c in np.unique(lab[gone]):
    vs=np.unique(tb[lab==c]); P=p[vs]; ext=np.ptp(P,0); ctr=P.mean(0); uvc=u[vs].mean(0)
    best=[]
    for c0,v0 in isl0.items():
        pass
        Q=p0[v0]; best.append((np.abs(np.ptp(Q,0)-ext).sum()+np.linalg.norm(Q.mean(0)-ctr)+np.linalg.norm(u0[v0].mean(0)-uvc),c0))
    best.sort()
    print([(round(s_,3),c0,len(isl0[c0])) for s_,c0 in best[:4]]); print("x04 island",len(vs),'verts centre',np.round(ctr,3),'-> CD_004 island',best[0][1] if best else None,'score %.3f'%best[0][0] if best else '', 'next %.3f'%best[1][0] if len(best)>1 else '','already in REMOVE' if best and best[0][1] in REMOVE['x04'] else '')
