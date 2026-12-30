"""CD_036y: the cape ends above the saddle (capelist.py); the dagger is a size smaller, so that its guard stays out of the shorter cape and its tip out of the wing of an Ornius; everything else is its own"""
from atelier import *
import re
def build(g):
    a=A(g);q=g.e.sh[g.shape];P=q['P'];v=np.flatnonzero(np.isin(a.pc(),(6,69,70,71,72,73,81,82)));c=np.array([.165,.965,-.03]);P[v]=c+(P[v]-c)*.72;P[v]+=np.array([0,-.015,0]);q['done'][v]=True
    def calm():   # the lowest joints of the short cape strike the saddle and swing apart: its hem was pulled up into a notch beside the middle point. The hem moves with the joints above them
        for n,q in g.e.sh.items():
            nm=[str(x) for x in q['bone']];up={i:nm.index(b[:-1]+'1') for i,b in enumerate(nm) if re.search(r'ClothCD__Mt_\d[23]$',b) and b[:-1]+'1' in nm}
            if not up:continue
            I,W=q['I'],q['W'];v=np.flatnonzero((np.isin(I,list(up))&(W>0)).any(1));names={}
            if not len(v):continue
            for r in range(I.shape[1]):
                for k,i in enumerate(v):
                    if W[i,r]>0:j=up.get(int(I[i,r]),int(I[i,r]));names.setdefault(nm[j],np.zeros(len(v)))[k]+=W[i,r]
            g.e.weigh(n,v,names)
    def puffs():   # the puffed sleeves came through the cape that lies over them: closer round the arm
        q=g.e.sh[g.shape];b=g.e.b
        for i,s in((8,'L'),(9,'R')):
            v=np.flatnonzero(a.pc()==i);p,e=[b.W0[b.ix['Jnt_%s_%s'%(s,x)],:3,3] for x in('Arm1','Arm2')];u=(e-p)/np.linalg.norm(e-p);X=q['P'][v];h=p+((X-p)@u)[:,None]*u;t=np.clip(((X-p)@u)/np.linalg.norm(e-p),0,1);q['P'][v]=h+(X-h)*(.66+.14*t)[:,None];q['done'][v]=True;print('  puff',i,(X[:,0]).min().round(2),t.min().round(2),t.max().round(2),np.linalg.norm(X-h,axis=1).max().round(3))
    g.last=[*getattr(g,'last',[]),calm,puffs]
