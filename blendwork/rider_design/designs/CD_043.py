"""CD_043: his blue skirt short, with the cream teeth along its hem, and the fur over it shorter behind, above the saddle, with the bone arch and its three plates; everything else is his own; the cape ends above the saddle (capelist.py)"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;q=g.e.sh[D];P=q['P0'];X=q['P'];pc=a.pc()
    bl=g.fabric(1580,560,1840,700,size=100);cr=g.fabric(1900,20,1960,40,size=20).dyed((206,176,134));H=.70
    a.drop([6,62,64,65]);g.nosew=True
    v=np.flatnonzero((pc==0)&(P[:,2]<.02));t=np.clip(-(P[v,2]-.02)/.10,0,1);t=t*t*(3-2*t);X[v,1]=P[v,1]*(1-t)+t*np.interp(P[v,1],[.62,.94],[.815,.955]);q['done'][v]=True
    v=np.flatnonzero(np.isin(pc,[63,66,67,68,81,82,83]));X[v,1]=P[v,1]+.02;X[v,2]=P[v,2]-.030;q['done'][v]=True
    v=np.flatnonzero(np.isin(pc,[0,1,63,66,67,68,81,82,83])&(X[:,2]<-.10));X[v,1]+=.45*(X[v,2]+.10)*.55*np.isin(pc[v],[63,66,67,68,81,82,83])+.028*np.isin(pc[v],[63,66,67,68,81,82,83]);X[v,2]=-.10+(X[v,2]+.10)*.45;q['done'][v]=True   # the fur is thinner behind: high saddle backs stood in it
    def teeth(c):
        for x in np.arange(-6,200,12.):m=c.line([(x-3.6,H-.03),(x,H+.085),(x+3.6,H-.03)],3.);c.put(m,cr,up=.5);c.ink(m,1.,(96,74,50))
    a.skirt(bl,lambda x:H+.16*np.exp(-((180-x)/52.)**2),top=1.02,span=(38.,180.),flare=.24,lift=.006,on=[],over=[0,9],decos=[teeth])
    for k,sg in(([46,73,79],-1),([47,74,80],1)):   # the two skull pendants lie along the thighs, each as one stiff thing
        a.rigid(k,turn=-38,lean=10,move=(0,.004,.012),pivot=(sg*.105,1.02,.12),bone={'Jnt_C_Hip':1.})
    a.drop(range(120,136));g.e.cover(D,np.flatnonzero((pc==9)&(P[:,2]<.06)));a.drape(D,np.flatnonzero((pc==0)&(X[:,1]<.99)))   # the lower fur goes with the skirt it lies on; the white balls between the two furs hung alone
