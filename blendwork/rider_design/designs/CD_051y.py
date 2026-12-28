"""CD_051y: the black tunic short and whole all round, with its pale strapwork behind, its band along the hem and the two yellow ribbons before, over the cream skirt with its row of meanders; full black riding trousers with the same meanders, bound at the shin with taupe gaiters and yellow cords"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;a.ready({D:[0]});K=g.e.named('Keep')[0]
    a.drop([0,26,27,48,57,49,50,51,52,53,55,97,98,99,100,101,103,108,109,136,137]);a.drop([0,1],K)
    bl=g.fabric(180,1100,400,1300,size=110);fret=g.cut(62,1888,274,2026);pale=g.fabric(1720,1620,1960,1980,size=110);tau=g.fabric(770,930,980,1180,size=80);yel=g.fabric(1500,40,1560,360,size=40);ln=g.fabric(720,860,920,885,size=30)
    p=a.pants('baggy',bl,hem=.42,decos=[a.frieze(fret,.575,.460,n=3,r=.095),a.ring(.578,5,ln),a.ring(.457,5,ln),a.seam(92,ink=(16,16,18))])
    a.tube('gaiter',tau,.45,.165,[a.wraps((104,86,80),8,.40,.20),a.ring(.437,5,yel),a.ring(.425,3,yel)],out=lambda y,q,o:np.interp(y,[.165,.20,.43,.45],[.004,.0075,.0085,.010]))
    H=.765;hem=lambda y0,f,b:(lambda x:y0+f*np.exp(-(x/32.)**2)+b*np.exp(-((180-x)/48.)**2));ink=(20,20,24);lt=pale.dyed((158,152,138));g.slimwaist=.8;k=dict(top=1.155,on=[],flare=.17)
    a.skirt(pale,hem(H,.05,.13),lift=.002,decos=[a.frieze(fret,H+.066,H+.002,r=.21)],**k)
    up=hem(H+.070,.050,.085)
    def tunic(c):
        m=c.line([(-20,H+.075),(200,H+.075)],9);c.put(m,lt,up=.7);c.ink(m,1.1,ink)
        S=lambda *z:c.line([(180-x*1.15,y+.045) for x,y in z],9)
        for z in([(-3,.880),(13,.975),(26,1.055)],[(26,1.055),(33,.985),(20,.930),(-3,1.030)]):m=S(*z);c.put(m,lt,up=.6);c.ink(m,1.,ink)
        for x0 in(30,):
            m=c.poly([(x0-3.2,1.16),(x0+3.2,1.16),(x0+4.6,H+.105),(x0,H+.090),(x0-4.6,H+.105)]);c.put(m,yel,up=.8);c.ink(m,1.1,(92,70,14))
            for s_ in(-1,1):c.groove(c.line([(x0+(s_ if i%2 else -s_)*2.,y) for i,y in enumerate(np.arange(1.15,H+.115,-.016))],1.3),.7,(92,70,14))
    a.skirt(bl,up,name='skirt over',lift=.010,pleats=10,depth=.003,decos=[a.pleats(10,1.0,H+.10,ink),tunic],**k)
    a.waist([p for p in g.parts if p.name.startswith('skirt')],y0=1.03,y1=1.10,k=1.)
    a.asis([6]);a.charm([60,69,75,80,93,94,95,112,119,126,133],group=True);a.charm([62,66,76,79,89,90,91,111,118,121,132],group=True)   # his sheath stays straight; the knots with their tassels whole
    a.charm([68,70,71,102],group=True)   # the yellow ribbon of the sheath: one end was caught in the tunic and pulled into a sail
