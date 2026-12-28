"""CD_348a: his white tunic skirt, whole and short, with the row of white fringes along its hem; the leather belts, the pouch panel and the three studded tags lie over it"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;P=g.e.sh[D]['P0'];pc=a.pc();None
    wh=g.fabric(1120,1500,1360,1580,size=80).dyed((236,236,242));H=.775;ink=(150,150,170);n=60;lie=[i for i in np.unique(pc) if i not in(0,11) and (lambda k:P[k,1].min()>.80 and P[k,1].max()<1.15 and np.abs(P[k,0]).max()<.26)(pc==i)]
    lea0=g.fabric(1040,40,1180,110,size=40)
    hem=lambda x:H+.010*np.exp(-(np.asarray(x)/32.)**2)+.125*np.exp(-((180-np.asarray(x))/48.)**2)+.012*np.abs(((np.asarray(x)*n/180.)%1)*2-1)
    def fringe(c):
        for i in range(-1,n+2):
            x=(i+.5)*180/n;y=float(hem(min(abs(x),180)));m=c.line([(x,y+.052),(x,y-.02)],2.2);c.groove(m,1.6,ink)
        x=np.arange(-3,184,1.);y=hem(np.abs(x))-.012*np.abs(((np.abs(x)*n/180.)%1)*2-1);c.groove(c.line(np.c_[x,y+.056],1.8),1.,ink)
    a.shorts(g.fabric(1120,1500,1360,1580,size=80).dyed((196,196,206)),hem=.765,top=1.02,decos=[a.ring(.777,5,lea0),a.seam(90),a.seam(270)])   # whole thighs in riding breeches of the tunic's cloth: under the hem was nothing (owner, 2026-12-28)
    HE=lambda x:H-.015+.115*np.exp(-((180-np.asarray(x))/48.)**2)
    p=a.skirt(wh,HE,top=1.10,on=[],over=[i for i in lie if i not in(73,74,75,76,78,79,82,83,84)],flare=.14,lift=.006,pleats=0)
    a.own([0],p,1.03,HE,band=.085)   # his own tunic with its fringe, one piece with the waist as he wears it on foot
    a.drop([11]);a.lining([0])
