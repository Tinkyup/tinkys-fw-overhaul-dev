"""CD_087: his blue skirt with the red meander and the red panels before and behind, made anew and whole for the saddle (owner, 2026-12-30: "WTF is this": the ragged one looked torn), close over the thighs; his lavender trousers, gathered under the knee, over his strapped sandals"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;a.ready({D:[5,6]});a.drop([5,6]);q=g.e.sh[D]
    lav=g.fabric(120,1480,480,1600,size=110);blue=g.fabric(1300,1450,1700,1500,size=80);red=g.fabric(680,1200,740,1500,size=60);navy=g.fabric(1560,1090,1600,1300,size=40)
    a.pants('regular',lav,hem=.31,decos=[a.ring(.335,12,navy),a.seam(270,ink=(96,88,108)),a.seam(90,ink=(96,88,108))])
    g.crop(D,[0],1.052);a.drop([1])
    H,f_,b_,w_=a.short(.70,.09,.12,.05);lo=H;ink=(16,20,34)
    def draw(c):
        x=[];n=9;w=(158-22)/n   # the meander, a hand above the hem
        for i in range(n):s=24+i*w;x+=[(s,lo+.052),(s,lo+.078),(s+w*.55,lo+.078),(s+w*.55,lo+.052),(s+w,lo+.052)]
        m=c.line(x,5.5);c.put(m,red,up=.5);c.ink(m,.9,dark(red))
        for y,mm in((lo+.034,4),(lo+.006,9)):m=c.line([(-9,y),(190,y)],mm);c.put(m,red,up=.6);c.ink(m,1.,dark(red))
        for s,z in((1,0),(-1,180)):   # the panels before and behind: red, bound in blue
            e=lambda y:np.where(y>.98,20+(y-.98)*160,20.);ys=np.linspace(1.12,lo-.02,30);p=lambda d:np.r_[np.c_[np.full(30,z-s*9.),ys],np.c_[z+s*(e(ys)+d),ys][::-1]]
            m=c.poly(p(5));c.put(m,blue,up=2.,ao=.6,aomm=6);c.ink(m,1.4,ink);m=c.poly(p(0));c.put(m,red,up=.4);c.ink(m,1.1,ink)
            f=c.poly([(z-s*9,lo+.024),(z+s*25,lo+.024),(z+s*25,lo-.02),(z-s*9,lo-.02)]);c.put(f,blue,up=.4);c.ink(f,1.1,ink)
            for i in range(9):t=z+s*(-1+i*2.9);c.groove(c.line([(t,lo+.021),(t,lo-.012)],1.2),.8,ink)
        for t in(52,88,128):c.groove(c.line([(t,1.0),(t+2,lo+.09)],1.1),.5,ink)
    a.skirt(blue,H,f_,b_,on=[],top=1.075,flare=w_,lift=.004,ppm=560,decos=[draw])
    g.last=[*getattr(g,'last',[]),lambda:a.asis([9,10,39,40,41,42,45,49,11,12,43,44],out=.004)]   # the gourd and the cords as the game made them
