"""CD_042y: long black trousers with the gold zigzag of his skirt rising from the ankle, over his gold anklets; the black skirt short, with the green teeth and gold zigzag along its hem, and over it the green panel before and behind with the gold eye at its end; belt and pendants are his own"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;P=g.e.sh[D]['P0'];pc=a.pc();a.drop([2,5,17,22,23,75,91,92,93,94,95,97,98,100,101,102,103,105,106,137,165,194,139,166,181])
    bl=g.fabric(530,1700,640,1780,size=70);gold=g.fabric(490,1200,920,1245,size=40);gr=g.fabric(200,120,500,420,size=120);eye=g.cut(204,1190,434,1532);H=.775
    p=a.pants('regular',bl,hem=.32,decos=[a.teeth(8,.74,.57,.20,gr),a.zig(8,.74,.57,2.8,gold),a.ring(.345,4,gold),a.seam(270)])
    lie=[6,25,30,46,47,48]
    a.skirt(bl,H,top=1.10,front=.06,back=.13,flare=.17,lift=.003,on=[],over=lie,pleats=14,depth=.003,decos=[a.teeth(24,H+.095,H+.018,H-.1,gr),a.zig(24,H+.095,H+.018,2.4,gold),a.ring(H+.007,5,gold)])
    def panel(x0,lo):
        def d(c):
            m=c.line([(x0,1.2),(x0,lo+.13)],3.);c.put(m,gold,up=.5)
            for s_ in(-1,1):m=c.line([(x0+s_*12.2,1.2),(x0+s_*12.2,lo-.02)],3.4);c.put(m,gold,up=.6)
            m=c.line([(x0-14,lo+.004),(x0+14,lo+.004)],6);c.put(m,gold,up=.6);a.emblem(eye,x0,lo+.063,.120,r=.17)(c)
        return d
    k=dict(w=13.,top=1.10,point=0.,lift=.012,flare=.18,on=[],over=lie);a.tab(gr,None,0,.815,decos=[panel(0,.815)],**k);a.tab(gr,None,180,.875,decos=[panel(180,.875)],**k)
