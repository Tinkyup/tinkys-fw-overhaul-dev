"""Do stiff ornaments (cages, plates, buckles) keep their form in the rider version? python3 form_check.py OUT_DIR [CD_050 ...]; OUT_DIR holds what recipes.py built.
A piece of 30 or more vertices that hangs at least 85% on one skirt or cloth bone is an ornament, not cloth. Listed: those bent by more than 1 cm, those cut, those made smaller and those left out."""
import os,sys
from rideredit import *
from multiprocessing import Pool
def one(a):
    m,p=a;e=Edit(m);b=Edit(m,p);o=[]
    for n,q in e.sh.items():
        if 'hadow' in n:continue
        pc=e.pieces(n);f=e.faces(n,0);same=(b.faces(n,0)==f).all(1);u=np.unique(f);left=np.unique(f[same])
        for k in np.flatnonzero(np.bincount(pc[u],minlength=pc.max()+1)>=30):
            v=u[pc[u]==k];w=np.bincount(q['I'][v].ravel(),q['W'][v].ravel(),minlength=len(q['bone']))/len(v);j=w.argmax();z=left[pc[left]==k];g=pc[f[:,0]]==k;gone=1-same[g].mean()
            if w[j]<.85 or not re.search('Sk|Cloth',str(q['bone'][j])) :continue
            if len(z)<10:o.append('%s %s piece %d, %d vertices, %s: gone, was at %s, size %s'%(m,n.split('__')[0],k,len(v),q['bone'][j],q['P0'][v].mean(0).round(2).tolist(),np.ptp(q['P0'][v],axis=0).round(2).tolist()));continue
            A=q['P0'][z];C=b.sh[n]['P0'][z];A=A-A.mean(0);C=C-C.mean(0);U,S,V=np.linalg.svd(A.T@C);size=S.sum()/(A**2).sum();bent=np.linalg.norm(A@(U@V)*size-C,axis=1).max()
            if bent>.01 or gone>.02 or abs(size-1)>.03:o.append('%s %s piece %d, %d vertices, %s: bent %.1f cm, %d%% cut off, size x %.2f'%(m,n.split('__')[0],k,len(v),q['bone'][j],100*bent,100*gone,size))
    return o
if __name__=='__main__':
    D=sys.argv[1];T=[(m,f'{D}/{m}.zst') for m in sys.argv[2:] or sorted(x[:-4] for x in os.listdir(D) if x.endswith('.zst'))]
    with Pool(4) as p:r=[x for o in p.imap(one,T) for x in o]
    print('\n'.join(r));print(len(T),'outfits,',len(r),'ornaments changed')
