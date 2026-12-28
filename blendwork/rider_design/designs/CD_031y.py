"""CD_031y: the layered skirt ends on the thigh with its feathers and frills; black riding shorts with a gold edge"""
from atelier import *
def build(g):
    a=A(g);D=g.shape
    bl=g.fabric(150,150,400,600,size=130);org=g.fabric(1250,1332,1600,1350,size=14);gold=g.fabric(1330,1925,1420,2030,size=40);red=g.fabric(560,920,760,1040,size=60)
    a.drop([11,36]);a.shorts(bl,decos=[a.ring(.786,4,gold),a.seam(90),a.seam(270)])
    g.bare(.79,1.0)
    # her black skirt with the orange seam, short, and the bronze one that opens before it, with its gold lines and the long leaf behind
    a.drop([0,1,4,7,18]);H=.735;br=g.fabric(1080,520,1200,800,size=110);leaf=g.cut(1222,320,1370,870)
    a.skirt(bl,H,front=.05,back=.125,top=.985,flare=.15,lift=.003,on=[],pleats=12,depth=.005,decos=[a.pleats(12,1.0,H+.02,(20,18,16)),lambda c:c.groove(c.line([(-5,H+.012),(190,H+.012)],1.2),.8,(18,16,14))])
    def lines(c):
        l=c.line([(38,1.2),(38,H+.075),(44,H+.052),(60,H+.045),(200,H+.045)],2.6);c.put(l,gold,up=.5);c.ink(l,.7,dark(gold))
        c.stamp(leaf,[(168,1.02),(192,1.02),(192,H+.175),(168,H+.175)],up=.3)
    a.skirt(br,lambda x:H+.030+.10*np.clip((60-x)/25,0,1)**1.5+.125*np.exp(-((180-x)/48)**2),top=1.01,name='bronze',span=(34.,180.),flare=.17,lift=.009,on=[],over=[10,15,16,17],pleats=12,depth=.007,decos=[a.pleats(12,1.0,H+.07,(74,54,26)),lines])
    a.skirt(red,lambda x:.865+.03*np.cos(np.radians(x*9)),top=1.02,name='frill',span=(0.,50.),flare=.17,lift=.016,pleats=30,depth=.006,on=[],over=[10,16,17],decos=[a.pleats(30,.98,.87,(74,14,30))])
