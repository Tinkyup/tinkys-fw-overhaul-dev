from lib import *
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
import sys
S420='/home/user/tinkys-fw-overhaul-dev/out143/04007EF01F8AE000/Mods/romfs/Character/CD/420a/CD_420a.bfres.zst'
def comps(p,f):
    _,inv=np.unique(p.round(5),axis=0,return_inverse=True);inv=inv.ravel();g=inv[f];e=np.r_[g[:,:2],g[:,1:]]
    return connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(inv.max()+1,)*2),directed=False)[1][g[:,0]]
def load(path):
    s=B.bfres_shapes(B.zread(path))[1];p,u,f,at=s[1:5];f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])];return p,u,f,comps(p,f),at
if __name__=='__main__':
    p,u,f,lab,at=load(S420)
    for k in np.unique(lab):
        v=np.unique(f[lab==k]);a,b=p[v].min(0),p[v].max(0)
        if b[0]<.02 and a[1]>.6 and b[1]<1.2 and a[0]<-.12 and len(v)>20 and b[1]-a[1]>.03:
            w=u[v]*2048;c=np.load('CD_x04_BC.npy')[(w[:,1]).astype(int)%4096,(w[:,0]).astype(int)%4096,:3].mean(0).round()
            ids=at['_i0'][1][v][:,:4];ws=np.ascontiguousarray(at['_w0'][1][v][:,:8])
            print(k,(lab==k).sum(),len(v),a.round(2),b.round(2),'uv',w.min(0).round(),w.max(0).round(),c,'bones',np.unique(ids[:,0]))
