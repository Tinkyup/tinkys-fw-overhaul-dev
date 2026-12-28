"""CD_005x: his own black and violet legs with their gold lines stay; the long black coat tails are one short coat skirt now, open before the sash, with the broad gold wave along its hem; the violet hip plates,
the sash and the draped cloth with the gold rope lie over it"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;a.ready({D:[1]});a.legs([0]);a.drop([9,10,13]);H=.80
    bk=g.fabric(1100,1100,1300,1500,size=120) if 0 else g.fabric(1130,560,1330,860,size=60);bk=g.fabric(1060,1240,1300,1700,size=140);gold=g.fabric(1010,1840,1060,1980,size=36)
    h=lambda x:H+.06*np.clip((50-np.asarray(x))/25,0,1)**1.5+.115*np.exp(-((180-np.asarray(x))/46)**2)
    def wave(c):
        x=np.arange(20,184,1.);b=h(np.abs(x));t=b+.050+.022*np.cos(np.radians(x*8));m=c.poly(np.r_[np.c_[x,t],np.c_[x,b-.03][::-1]]);c.put(m,gold,up=1.);c.ink(m,1.2,dark(gold))
    a.skirt(bk,h,top=1.10,span=(30.,180.),on=[(D,0)],over=[1],flare=.13,lift=.004,level=True,pleats=12,depth=.005,decos=[a.pleats(12,1.02,H+.08,(8,8,10)),wave])
    a.above([1],gap=.006,low=.60)   # the violet hip cloth with its gold edge lies over the black drapery, as on the long robe
