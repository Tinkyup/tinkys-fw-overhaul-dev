"""CD_024y: the long gown and its trains end above the saddle with their feathered hems; white breeches join her own stockings, with an olive and gold feather down the thigh"""
from atelier import *
def gown(a,D):
    """the pleated collar of the gown stays whole; every loose part of the gown that reaches below it goes"""
    from scipy.sparse import csr_matrix;from scipy.sparse.csgraph import connected_components as cc
    q=a.e.sh[D];P=q['P0'];v=np.flatnonzero(a.pc()==0);f=a.e.faces(D,0);f=f[a.pc()[f[:,0]]==0];n=len(P)
    r=np.r_[f[:,0],f[:,1]];c=np.r_[f[:,1],f[:,2]];l=cc(csr_matrix((np.ones(len(r)),(r,c)),(n,n)),directed=False)[1]
    low=np.full(l.max()+1,9.);np.minimum.at(low,l[v],P[v,1]);a.e.cover(D,v[low[l[v]]<.76])
def build(g):
    a=A(g);D=g.shape;K=g.e.named('Keep')[0];Z=g.e.named('Pants')[0];a.ready({D:[0,1,2,10,11],K:[0],Z:[0]});a.drop([11]);a.drop([0],K);a.drop([0],Z);[a.coat(i,h,slim=.4,top=.90) for i,h in((1,.76),(2,.76))];gown(a,D)
    white=g.fabric(1420,620,1500,900,size=70);gold=g.fabric(1220,1790,1300,1830,size=36);olive=g.fabric(1290,900,1320,940,size=24).dyed((96,90,62));plume=g.cut(380,335,530,665)
    g.crop(D,[8,9],.786,below=False)
    p=a.pants('tight',white,hem=.78,decos=[a.ring(.79,8,gold),a.emblem(plume,90,.70,.15,gold.mu),a.seam(270,ink=(150,140,120))],most=.012)
    g.e.cover(D,np.flatnonzero((a.pc()==10)&(g.e.sh[D]['P0'][:,1]<.68)));g.e.cover(D,np.flatnonzero((a.pc()==0)&(g.e.sh[D]["P0"][:,1]<.80)&(g.e.sh[D]["P0"][:,2]<0)&(np.abs(g.e.sh[D]["P0"][:,0])<.175)));a.stiff(np.flatnonzero(a.pc()==10));a.over([10,0,1,2,3,4,5,6,7,15]);a.front(g.fabric(100,130,230,380,size=60),.056,.965,.775,lift=.001,lines=[(0,3,gold)])
