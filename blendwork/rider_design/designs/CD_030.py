"""CD_030: maroon trousers with the flames of his robe's hem, gathered into wrapped boots; at the hips maroon panels with the same flames, his orange apron and black back panel shorter with their hems"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;w=[i for i in range(a.pc().max()+1) if i in(13,14) or i in a.find(.10,.34)];a.ready({D:[1,3,19,23]+w});a.drop([1,3,37,44]+w);
    red=g.fabric(100,850,650,1150,size=120);cream=g.fabric(720,1560,820,1900,size=50);black=g.fabric(1720,320,1980,560,size=80)
    fl=a.lines(80,1180,662,1366,tol=34)
    p=a.pants('baggy',red,hem=.42,decos=[a.frieze(fl,.655,.47,n=2,r=.092),a.seam(92),a.seam(270)])
    a.boots(red,.445,[a.wraps((34,14,16),11,.42,.14)],foot='low',cuff=(red,.045,[a.ring(.435,3,cream),a.ring(.411,3,cream)]))
    # his long coat short: the wine skirt with its woven hem, open before the leather apron with the flame; the loops of the belt hang over both
    a.drop([19,23,*range(83,101)]);H=.765;ap=g.cut(832,802,1030,1376);ink=(60,34,26);lt=g.fabric(860,820,1000,1100,size=70);fm=g.cut(78,1196,664,1366,only=((250,204,152),70),soft=26)
    def hem(c):
        m=c.poly([(-10,H+.016),(195,H+.016),(195,H-.05),(-10,H-.05)]);c.put(m,cream,up=.6);c.ink(m,1.,ink)
        a.frieze(fl,H+.100,H+.022,r=.21)(c)
        m=c.line([(15.5,1.2),(15.5,H-.05)],7);c.put(m,cream,up=.7);c.ink(m,1.,ink)
    a.skirt(red,H,front=.075,back=.13,top=1.10,name='coat',span=(14.,180.),flare=.11,lift=.004,on=[],over=[7,37,38,39,40,41,42,43,44,45,46,48,5],pleats=10,depth=.004,decos=[a.pleats(10,1.04,H+.06,(40,10,12)),hem])
    def side(c):
        for s_ in(-1,1):m=c.line([(s_*15.6,1.2),(s_*15.6,.6)],9);c.put(m,g.fabric(1720,1700,1840,1960,size=40),up=.9);c.ink(m,1.,ink)
    a.tab(lt,None,0,.800,w=17.,top=1.10,point=0.,lift=.012,flare=.12,on=[],over=[48,39,43,7,46],decos=[a.emblem(ap,0,.93,.26,r=.17),side])
    a.rigid([9],turn=22,lean=16,move=(.012,0,0))   # the dagger in its blue sheath is stiff
    P0=g.e.sh[D]['P0'];g.e.cover(D,np.flatnonzero((a.pc()==7)&(P0[:,1]<1.0)&(P0[:,0]>.15)));a.drop([34])   # the loop of the belt that held the sheath where it hung before
    a.drop([35])   # the hook of the belt hung alone behind the sheath
