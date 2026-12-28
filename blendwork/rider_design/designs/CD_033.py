"""CD_033: the petal skirt as it is; aqua riding shorts with a yellow edge"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;a.drop([66])   # the long blue ribbon lay across the lap as a bar
    aq=g.fabric(420,1650,560,1950,size=100);teal=g.fabric(1620,540,1960,710,size=60);yel=g.fabric(100,930,440,1010,size=60);navy=g.fabric(1300,1120,1900,1230,size=60);cor=aq.dyed((236,164,138))
    a.shorts(teal,decos=[a.ring(.786,4,yel),a.seam(90),a.seam(270)])
    # her layered skirt whole: aqua with the stepped yellow band; the five woven tabs lie over it
    a.drop([0]);H=.755;ink=(30,110,110);kt=g.cut(722,1530,1000,1985,key=(116,216,214),tol=46,soft=22);tl=g.fabric(560,1290,820,1370,size=60).dyed((60,122,132))
    st=lambda x,o:H+o+.030*np.round(1.5+1.5*np.cos(np.radians(np.asarray(x)*8.)))/1.
    def steps(c):
        x=np.arange(-12,196,.5)
        m=c.poly(np.r_[np.c_[x,st(x,.075)],[[196,1.3],[-12,1.3]]]);c.put(m,tl,up=.2)
        m=c.poly(np.r_[np.c_[x,st(x,.085)],np.c_[x,st(x,.040)][::-1]]);c.put(m,yel,up=.5);c.ink(m,.8,(120,120,50))
    S=a.skirt(aq,H,front=.05,back=.125,top=1.09,on=[],over=[9,20,21,55,56,57,58,59,60,61,62],flare=.17,lift=.0,pleats=20,depth=.003,decos=[steps,a.pleats(20,1.0,H+.01,(60,150,150))])
    for i in (9,20,21,55,59,60,61,62):   # the woven tabs go with the skirt they lie on
        v=np.flatnonzero(a.pc()==i)
        if len(v):a.drape(D,v)
    a.under_plate(S,[55,59,60,61,62],gap=.006)   # the skirt came through between two tabs on a flying mount
    a.charm([67,68,69,70,71,73,74,75,77,79])   # each shell of the belt keeps its shape
