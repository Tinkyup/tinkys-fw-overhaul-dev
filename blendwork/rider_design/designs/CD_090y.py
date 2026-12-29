"""CD_090y: his own green tunic with its orange braid, tassels and the dark drape behind, only shorter; riding shorts in its deep green; the gold frames at the hips smaller, clear of the thighs, as one piece with the hip"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;a.drop([19,20]);gr=g.fabric(1500,990,1610,1200,size=80);br=g.fabric(300,260,370,600,size=30)
    a.shorts(gr,decos=[a.ring(.786,4,br),a.seam(90),a.seam(270)])
    n=next(x for x in g.e.sh if 'Dress_PartsB' in x and 'hadow' not in x);pc=a.pc(n);x=np.array([abs(g.e.sh[n]['P0'][pc==i][:,0]).mean() if (pc==i).any() else 0 for i in range(pc.max()+1)])
    a.frame(np.flatnonzero(x>.09),(.15,1.09,.01),.62,25,sh=n)
    a.mine(gr,([1],dict(y0=1.01,low=('hem',0.))))
    a.follow(range(37,59),1,size=.7)
    for k in([61,76,77,94,95,96,99],[59,80,81,102,103,104,105],[64,84,85,108,109,112,113]):a.charm(k,group=True,move=(0,-.004,-.050))   # each tassel whole, knot and all
    g.last=[*getattr(g,'last',[]),lambda:a.lap([2],y0=1.0,k=.36,tilt=.32,out=.024,narrow=0,back=True)]   # the dark drape behind whole
    g.ironed={}   # one line from the belt over the lap
