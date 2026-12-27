"""CD_113w: (her own legs are fuller here than the body type: 5 mm on average, 22 at most) crimson breeches like the lining of her gown, with her belt's gold braid of rings above the knee and a gold cord at the hem; the gown and its long folds end over the thighs with the ruffle"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;a.ready({D:[0,1,2,9]});a.drop([1]);a.coat(0,.80,slim=.35,snug=1.22,cut=False);a.coat(9,.80,slim=.8);a.coat(2,.80,slim=.5,cut=False)
    red=g.fabric(800,1500,980,1860,size=110);gold=g.fabric(1360,1500,1385,1560,size=24);br=g.cut(1346,1932,1732,2030);cr=g.fabric(260,620,620,860,size=90)
    p=a.pants('tight',red,hem=.31,decos=[a.frieze(br,.640,.575,n=2,r=.076),a.ring(.340,9,gold),a.ring(.358,3,gold),a.stripe(90,16,cr,y0=1.05,y1=.645,edge=(3,gold)),a.seam(270)],ease=lambda y,a_,o:np.interp(y,[.28,.45,.70,.85,1.0],[.025,.022,.018,.012,.008]))
    g.inside(p,a.tube('cuff',gold,p.hem+.026,p.hem-.004,[a.ring(p.hem+.011,3,red)],out=.030),gap=.004,wide=3,deep=.02)
