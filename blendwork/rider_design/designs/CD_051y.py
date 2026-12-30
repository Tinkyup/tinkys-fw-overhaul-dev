"""CD_051y: his own black tunic with its strapwork over the cream skirt with its row of meanders, the ribbons and cords, laid over the seated legs, the waist as on foot; full black riding trousers with the same meanders, bound at the shin with taupe gaiters and yellow cords"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;a.ready({D:[0]});K=g.e.named('Keep')[0]
    a.drop([0])
    bl=g.fabric(180,1100,400,1300,size=110);fret=g.cut(62,1888,274,2026);pale=g.fabric(1720,1620,1960,1980,size=110);tau=g.fabric(770,930,980,1180,size=80);yel=g.fabric(1500,40,1560,360,size=40);ln=g.fabric(720,860,920,885,size=30)
    p=a.pants('baggy',bl,hem=.42,decos=[a.frieze(fret,.575,.460,n=3,r=.095),a.ring(.578,5,ln),a.ring(.457,5,ln),a.seam(92,ink=(16,16,18))])
    a.tube('gaiter',tau,.45,.165,[a.wraps((104,86,80),8,.40,.20),a.ring(.437,5,yel),a.ring(.425,3,yel)],out=lambda y,q,o:np.interp(y,[.165,.20,.43,.45],[.004,.0075,.0085,.010]))
    P=g.e.sh[K]['P0'];g.e.cover(K,np.flatnonzero(np.isin(a.pc(K),[0,1])&(P[:,1]<1.2)));a.drop([26,27,49,50,51,52,53,55,136,137,97,98,99,100,101,103,108,109]);H,f_,b_,w_=a.short(.68,.06,.13,.12);lo=H   # tunic and skirt cut short hung in shreds in front (critics, 2026-12-30): made new with the same strapwork, meander hem and yellow points
    def draw(c):
        c.put(c.poly([(-9,lo+.075),(196,lo+.075),(196,lo-.03),(-9,lo-.03)]),pale,up=.2,ao=.4,aomm=4)
        u=7.2;y=lo+.014
        for t in np.arange(-9,196,u):c.groove(c.line([(t,y),(t,y+.042),(t+u*.70,y+.042),(t+u*.70,y+.016),(t+u*.36,y+.016),(t+u*.36,y+.028)],2.6),1.1,(120,112,98))
        k=c.line([(-9,lo+.080),(196,lo+.080)],4);c.put(k,yel,up=.8);c.ink(k,.9,(70,58,20))
        for m in(0,180):
            for l in([(m-18,1.03),(m,.90),(m+18,1.03)],[(m-18,.90),(m,1.03),(m+18,.90)],[(m-18,.90),(m-9,.835),(m,.90),(m+9,.835),(m+18,.90)]):
                k=c.line(l,9);c.put(k,pale,up=.9,ao=.5,aomm=3);c.ink(k,1.,(40,38,34))
        for m in(40,140):
            k=c.line([(m-8,.93),(m,1.0),(m+8,.93),(m,.86),(m-8,.93)],8);c.put(k,pale,up=.9,ao=.5,aomm=3);c.ink(k,1.,(40,38,34))
        for m in(20,):
            q=c.poly([(m-5,1.06),(m+5,1.06),(m+6,.83),(m,.795),(m-6,.83)]);c.put(q,yel,up=1.2,ao=.6,aomm=4);c.ink(q,1.,(90,70,20))
        for t in(62,84,106):c.groove(c.line([(t,1.04),(t+1.5,lo+.09)],1.6),.7,(18,18,20))
    a.skirt(bl,H,f_,b_,on=[],top=1.115,flare=w_,lift=.004,ppm=560,decos=[draw]);g.untangle=True
    a.charm([48,54,57],group=True)
    a.asis([6]);a.charm([60,69,75,80,93,94,95,112,119,126,133],group=True);a.charm([62,66,76,79,89,90,91,111,118,121,132],group=True)   # his sheath stays straight; the knots with their tassels whole
    a.charm([68,70,71,102],group=True)   # the yellow ribbon of the sheath: one end was caught in the tunic and pulled into a sail
