from lib import *
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
S420='/home/user/tinkys-fw-overhaul-dev/out143/04007EF01F8AE000/Mods/romfs/Character/CD/420a/CD_420a.bfres.zst'
d=B.zread(S420);T=tex(d)
for k,t in T.items():
    print(k,hex(t.fmt),t.w,t.h); np.save('b_'+k[-2:]+'.npy',B.astc_decode(B.level_blocks(t,0),t.fmt==0x3406)[:t.h,:t.w])
em=[np.load('b_EM.npy')][0][:,:,0]
for si,(n,p,u,f,at) in enumerate(B.bfres_shapes(d)):
    print(si,n,len(p),len(f),p.min(0).round(2),p.max(0).round(2),{k:(hex(v[0]),v[1].shape) for k,v in at.items()})
    if 'Shadow' in n or 'Dress' not in n: continue
    f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])]
    _,inv=np.unique(p.round(5),axis=0,return_inverse=True);inv=inv.ravel();g=inv[f];e=np.r_[g[:,:2],g[:,1:]]
    lab=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(inv.max()+1,)*2),directed=False)[1][g[:,0]]
    h,w=em.shape;c=(u[f].mean(1)*[w,h]).astype(int)%w;l=em[c[:,1],c[:,0]]>40
    for k in np.unique(lab[l]):
        s=lab==k;v=np.unique(f[s]);q=u[v]*w;print('  ',k,'tris',s.sum(),'lit',(s&l).sum(),p[v].min(0).round(2),p[v].max(0).round(2),'uv',q.min(0).round(),q.max(0).round())
