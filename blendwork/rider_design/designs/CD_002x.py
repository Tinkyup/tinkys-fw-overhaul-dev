"""CD_002x: her own blue skirt with the midnight panel, only shorter, joined at the hips as on foot; cords, tassels and fringes lie on it; midnight riding shorts with a gold edge, her own stockings and greaves"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;mid=g.fabric(870,1450,1000,1560,size=70);go=g.fabric(1000,520,1200,600,size=50)
    a.legfrom=.80;a.shorts(mid,decos=[lambda c:c.put(c.poly([(100,1.2),(160,1.2),(160,.81),(100,.81)]),mid.dyed((116,186,232))),a.ring(.786,4,go),a.seam(90),a.seam(270)])
    a.drop([1,6,*range(43,63),27,28,29,30])   # her skirt taken up tore open over the seat, its cords stood round the hips (critics, 2026-12-30): made new with the same panels, cords and fringes
    bl=mid.dyed((62,142,222));li=mid.dyed((116,186,232));wh=mid.dyed((226,226,236));H,f_,b_,w_=a.short(.68,.06,.13,.12);lo=H
    def draw(c):
        m=c.poly([(38,1.14),(46,lo+.10),(58,lo-.03),(150,lo-.03),(142,1.14)]);c.put(m,li,up=.3)
        p=c.poly([(150,1.14),(141,lo-.03),(196,lo-.03),(196,1.14)]);c.put(p,mid,up=.8,ao=.5,aomm=5)
        for l in ([(150,1.14),(141,lo-.03)],[(38,1.14),(46,lo+.10),(58,lo-.03)]):k=c.line(l,7);c.put(k,wh,up=.9);c.ink(k,1.,dark(go))
        for z in ([(72,1.02),(90,lo+.10),(110,1.02)],[(80,1.02),(90,lo+.16),(101,1.02)],[(168,1.02),(180,lo+.10),(192,1.02)]):k=c.line(z,5);c.put(k,wh,up=.6);c.ink(k,.9,dark(li))
        x=np.linspace(0,1,17)
        for d,w in ((.115,4.),(.140,4.)):
            k=c.line(np.c_[44+x*96,1.005-d*np.sin(np.pi*x)**.8],w);c.put(k,go,up=1.4,ao=.5,aomm=3);c.ink(k,1.,dark(go))
        for t in np.arange(74,112,2.6):y=1.005-.140*np.sin(np.pi*(t-44)/96)**.8;k=c.line([(t,y),(t+.2,y-.052)],2.6);c.put(k,go,up=1.);c.ink(k,.8,dark(go))
        k=c.line([(-9,lo+.010),(190,lo+.010)],6);c.put(k,go,up=.8);c.ink(k,1.,dark(go))
        for t in (14,28,62,122):c.groove(c.line([(t,1.0),(t+1.5,lo+.02)],1.6),.6,dark(bl,.55))
    a.skirt(bl,H,f_,b_,on=[],top=1.075,flare=w_,lift=.012,ppm=560,decos=[draw]);g.untangle=True
