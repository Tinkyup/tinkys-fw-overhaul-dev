"""CD_048y: a short teal skirt with the grey knots and the coral scalloped border of the long one, over it the white drape, whole and softly pleated, open before the coral panel with its red figure; white riding shorts; the gold frames at her hips smaller, clear of the thighs, as one piece with the hip"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;n=next(x for x in g.e.sh if 'Dress_PartsB' in x and 'hadow' not in x);pc=a.pc(n);x=np.array([abs(g.e.sh[n]['P0'][pc==i][:,0]).mean() if (pc==i).any() else 0 for i in range(pc.max()+1)])
    a.drop([0,3,21,22])
    teal=g.fabric(820,900,1000,1000,size=60) if 0 else g.fabric(1000,960,1200,1040,size=60);wh=g.fabric(1290,370,1330,560,size=26).dyed((246,226,224));cor=g.fabric(420,100,560,240,size=50);sc=g.cut(1345,76,1895,128);kn=g.cut(806,1035,1196,1262,only=((128,140,134),46),soft=20);fig=g.cut(1900,190,2024,686,only=((168,62,36),40),soft=18);sh=(176,150,160);H=.735
    a.shorts(wh,decos=[a.ring(.786,5,cor),a.seam(90),a.seam(270)])
    hem=lambda x:H+.05*np.exp(-(np.asarray(x)/32.)**2)+.125*np.exp(-((180-np.asarray(x))/48.)**2)
    S=[a.skirt(teal,H,front=.05,back=.125,top=1.10,begin=1.05,on=[],flare=.17,lift=.003,name='skirt',pleats=16,depth=.004,decos=[a.pleats(16,1.0,H+.10,(18,74,72)),a.frieze(kn,H+.125,H+.045,r=.21),a.frieze(sc,H+.040,H-.002,r=.21)])]
    a.tab(cor,None,0,.775,w=13.,top=1.10,point=.03,lift=.014,flare=.16,on=[],decos=[a.emblem(fig,0,.875,.20,r=.17)])
    lo=lambda x:.845+.13*np.clip((50-np.asarray(x))/34,0,1)**1.4+.055*np.exp(-((180-np.asarray(x))/50.)**2)+.012*np.cos(np.radians((np.asarray(x)-20)*4))
    def folds(c):
        x=np.arange(14,184,1.);b=lo(x)
        for i,k in enumerate((.22,.42,.62,.82)):   # soft swags from hip to hip over the seat, fading towards the front
            y=1.05-(1.05-b)*k-.030*np.clip((x-95)/85,0,1)**2*k;u=np.flatnonzero((x>52+9*i)&(x<184));c.groove(c.line(np.c_[x[u],y[u]],5.),.9,(214,192,196));c.light(c.line(np.c_[x[u],y[u]+.012],7.),.10)
        for z,l in((24,.10),(33,.14),(43,.10),(52,.07)):c.groove(c.line([(z,1.06),(z+4,1.06-l)],2.6),1.,(206,182,188))
        m=c.line(np.c_[x,b+.003],2.);c.groove(m,.8,sh)
    S+=[a.skirt(wh,lo,top=1.11,begin=1.05,name='drape',span=(16.,180.),flare=.18,lift=.009,level=True,on=[],pleats=9,depth=.007,ppm=1000,decos=[folds])]
    a.asis([4],out=.013)
    a.frame(np.flatnonzero(x>.09),(.15,1.09,.01),.62,25,sh=n)
    a.drop([11,12])   # the white points of the stockings lay loose in the bent knees
    for k in([58,72,74,89,90,91,94],[57,76,77,99,100,101,102],[62,80,81,105,106,109,110]):a.charm(k,group=True,move=(0,-.004,-.020))   # each tassel whole, knot and all
    g.e.cover(D,np.flatnonzero((a.pc()==0)&(g.e.sh[D]['P0'][:,1]<1.0)))
    for x in(-1,1):a.charm([i for i in(59,61,73,75,78,79,92,93,95,96,103,104,107,108) if g.e.sh[D]['P0'][a.pc()==i,0].mean()*x>0],group=True,move=(0,0,.030))   # the two dark tassels of the lacing before, whole
