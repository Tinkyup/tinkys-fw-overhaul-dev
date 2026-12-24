"""How far a panel goes into the mount, its armour or the trousers: python3 sash_check.py MODEL.zst CD_005 -> per class and clip, share of
the panel's vertices inside (more than 5 mm) and the deepest one in cm. The panel = vertices given by the recipe as e.panels {name: ids}."""
import sys,importlib
from tview import *
from scipy.spatial import cKDTree
def depth(p,V,F):
    c=V[F].mean(1);n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);l=np.linalg.norm(n,axis=1);k=l>1e-9;c,n=c[k],n[k]/l[k,None]
    d,i=cKDTree(c).query(p,k=6);s=((p[:,None]-c[i])*n[i]).sum(2);return np.where((s<0).sum(1)>=5,-np.median(s,1),0)*(d[:,0]<.12)
def run(t):
    m,path,ids,tr,arm,cn=t;b=rider(m,path);o=[]
    names=[n for n,_ in b.parts]
    for V,(Vm,Fm),_ in mounted(b,m,plan(),arm,cn,[0,.2,.4,.6,.8]):
        r=[]
        for k,v in ids.items():
            g=np.isin(b.F,tr).all(1);r.append((np.maximum(depth(V[v],Vm,Fm),0),np.maximum(depth(V[v],V,b.F[g]),0)))
        o.append(r)
    return arm,cn,{k:[(round(100*np.mean([(x[j][w]>.005).mean() for x in o])),round(100*max(x[j][w].max() for x in o),1)) for w in(0,1)] for j,k in enumerate(ids)}
def check(e,path,m,shape):
    first=0
    for n,q in e.sh.items():
        if n==shape:break
        if 'hadow' not in n:first+=len(q['P'])
    ids={k:np.asarray(v)+first for k,v in e.panels.items() if k!='trousers'};tr=np.asarray(e.panels['trousers'])+first
    with Pool(4) as p:
        for r in p.map(run,[(m,path,ids,tr,a,c) for a in('CD_290','CD_298','CD_279') for c in('IdleLoop','RunLoop','AttackC')]):print(*r)
if __name__=='__main__':
    m=sys.argv[1];o='/tmp/w/cand/%s.bfres.zst'%m;e=importlib.import_module(m).build(o);check(e,o,m,e.main)
