"""CD_033y: a short aqua skirt with the stepped diamonds of the long one along its hem, under her own peplum; navy bands and greaves below; teal riding shorts"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;a.drop([0])
    aq=g.fabric(560,640,760,720,size=80);dia=g.cut(470,378,862,628,key=(104,188,184),tol=62,soft=20);yel=g.fabric(1120,1000,1250,1080,size=50);teal=g.fabric(1310,1320,1490,1345,size=24);dk=g.fabric(1120,1240,1230,1270,size=24);H=.725
    a.shorts(teal,decos=[a.ring(.786,4,yel),a.seam(90),a.seam(270)])
    a.skirt(aq,H,top=1.05,front=.05,back=.125,flare=.19,lift=.003,on=[],gap=.012,over=[8,44,45,46,47],pleats=18,depth=.004,decos=[a.pleats(18,1.0,H+.13,(60,130,128)),a.frieze(dia,H+.140,H+.022,r=.21),lambda c:(lambda m:(c.put(m,dk,up=.6),c.ink(m,1.,(16,60,60))))(c.poly([(-10,H+.012),(195,H+.012),(195,H-.05),(-10,H-.05)]))])
    # the woven tabs, whole, as one row under the shells: yellow, the coral step with its window, the teal hem
    a.drop([50,51,54,55,59,60,61,66]);co=g.fabric(1400,800,1470,900,size=40).dyed((226,150,128));ye=g.fabric(1530,920,1660,1000,size=50);te=g.fabric(1530,1180,1660,1205,size=20);lo=.925;ink=(96,40,34)
    def tabs(c):
        m=c.poly([(-20,lo+.030),(200,lo+.030),(200,lo-.03),(-20,lo-.03)]);c.put(m,te,up=.4)
        for x in range(0,200,30):
            m=c.poly([(x-11,lo+.022),(x-6,lo+.022),(x-6,lo+.030),(x+6,lo+.030),(x+6,lo+.022),(x+11,lo+.022),(x+11,lo+.075),(x+7.5,lo+.075),(x+7.5,lo+.088),(x-7.5,lo+.088),(x-7.5,lo+.075),(x-11,lo+.075)]);c.put(m,co,up=.6);c.ink(m,1.1,ink)
            m=c.poly([(x-2.6,lo+.040),(x+2.6,lo+.040),(x+2.6,lo+.073),(x-2.6,lo+.073)]);c.put(m,ye,up=.7);c.ink(m,1.1,ink)
            c.groove(c.line([(x+15,1.1),(x+15,lo-.03)],2.6),1.6,(40,60,58))
    a.skirt(ye,lambda x:lo+.012*np.abs(np.sin(np.radians((np.asarray(x)+15)*6-90)))**6,top=1.065,name="tabs",snug=True,flare=.21,lift=.013,level=True,on=[],over=[8,44,45,46,47],pleats=0,decos=[tabs])
    a.tube('band',teal.dyed((38,36,78)),.772,.722,out=.004,over=False)   # her navy thigh bands, whole
