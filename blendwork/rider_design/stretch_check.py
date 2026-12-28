"""Cloth that is torn or pulled into a sail when the mount moves: edges much longer than they are cut, by place.
python3 stretch_check.py DIR CD_... : the poses of POSES; prints per outfit how many edges are pulled more than TIMES their length and more than GROW metres, with the place in the standing outfit"""
import sys,numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
POSES=(('CD_283','RunLoop',.3),('CD_290','RunLoop',.3),('CD_286','IdleLoop',.3),('CD_283','AttackC',.3));TIMES,GROW=1.9,.022
def main(d,ids):
    from view import outfit,ride
    for m in ids:
        b=outfit(m,None if d=='van' else '%s/%s.zst'%(d,m));V0=b.V.astype(float).copy();F=np.asarray(b.F);E=np.unique(np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1),axis=0);L0=np.linalg.norm(V0[E[:,0]]-V0[E[:,1]],axis=1);E,L0=E[L0>1e-4],L0[L0>1e-4]
        ix=np.unique(V0.round(4),axis=0,return_inverse=True)[1].ravel();G=ix[E];c=connected_components(coo_matrix((np.ones(len(G)),(G[:,0],G[:,1])),shape=(ix.max()+1,)*2))[1][ix];S={}
        for arm,cn,fr in POSES:
            try:V=np.asarray(ride(b,m,arm,cn,fr)[0],float)
            except Exception as e:print(m,arm,cn,'-',str(e)[:60]);continue
            L=np.linalg.norm(V[E[:,0]]-V[E[:,1]],axis=1);k=(L>TIMES*L0)&(L-L0>GROW)
            for q in np.unique(c[E[k,0]]):
                w=k&(c[E[:,0]]==q);p=V0[E[w].ravel()];S.setdefault(q,[]).append((int(w.sum()),float((L-L0)[w].max()),arm[3:]+cn[0],p.min(0).round(2).tolist(),p.max(0).round(2).tolist()))
        for q,r in sorted(S.items(),key=lambda t:-max(x[1] for x in t[1])):
            t=max(r,key=lambda x:x[1]);v=c==q;print(m,'worst +%.0f mm'%(1000*t[1]),'edges',max(x[0] for x in r),'in',' '.join(x[2] for x in r),'| x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f'%tuple(z for i in range(3) for z in(t[3][i],t[4][i])),'| piece of',int(v.sum()),flush=True)
        if not S:print(m,'ok',flush=True)
if __name__=='__main__':main(sys.argv[1],sys.argv[2:])
