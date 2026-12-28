"""CD_090y: the green tunic whole and short with its orange braid, the embroidered strip before it and the dark drape behind; riding shorts in its deep green with the orange braid of its hem; the gold frames at the hips smaller, clear of the thighs, as one piece with the hip"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;a.drop([1,2,19,20]);gr=g.fabric(1500,990,1610,1200,size=80);br=g.fabric(300,260,370,600,size=30)
    a.shorts(gr,decos=[a.ring(.786,4,br),a.seam(90),a.seam(270)])
    n=next(x for x in g.e.sh if 'Dress_PartsB' in x and 'hadow' not in x);pc=a.pc(n);x=np.array([abs(g.e.sh[n]['P0'][pc==i][:,0]).mean() if (pc==i).any() else 0 for i in range(pc.max()+1)])
    a.frame(np.flatnonzero(x>.09),(.15,1.09,.01),.62,25,sh=n)
    a.drop(range(37,59))   # the tassels of the old hem lay about on the thighs
    te=g.fabric(1280,1700,1400,1900,size=70).dyed((58,108,106));dk=g.fabric(560,850,760,1250,size=90).dyed((26,64,74));bd=g.cut(2,6,780,150);st=g.cut(1842,160,2046,768,key=(188,188,188),tol=22,soft=10);H=.735
    a.skirt(te,H,top=1.075,on=[],front=.05,back=.125,flare=.16,pleats=16,depth=.004,decos=[a.pleats(16,1.05,H+.07,(24,60,62)),a.frieze(bd,H+.060,H+.002,r=.21)])
    a.tab(br,st,0,.80,w=11.,top=1.05,point=.035,lift=.018,r=.17,flare=.16)
    a.skirt(dk,lambda x:.865+.10*np.clip((180-x)/52,0,1)**1.3-.012*np.cos(np.radians((180-x)*9)),top=1.075,on=[],span=(126.,180.),flare=.16,lift=.018,name='skirt drape',pleats=20,depth=.003,level=True,decos=[lambda c:[c.groove(c.line([(126+d*.6,1.05),(150+d,.96-d*.001),(180,.90+d*.0012)],1.5),.7,(10,30,36)) for d in(0,14,28,42)]])
    for k in([61,76,77,94,95,96,99],[59,80,81,102,103,104,105],[64,84,85,108,109,112,113]):a.charm(k,group=True,move=(0,-.004,-.026))   # each tassel whole, knot and all
