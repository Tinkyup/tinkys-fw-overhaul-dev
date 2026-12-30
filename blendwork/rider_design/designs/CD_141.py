"""CD_141: blue trousers with the stitched chevrons of his tunic's seam, wound from the knee to his cloth shoes with linen like his arms and tied with his rope and its wooden rosette; his own blue robe, only shorter, the waist as on foot, the ends of the stole on it"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;a.ready({D:[0,1,32,33,34,35,40,41,42]})
    bl=g.fabric(960,1180,1160,1500,size=0) if 0 else g.fabric(1000,540,1150,700,size=110);li=g.fabric(1660,1190,1900,1290,size=80);cr=g.fabric(500,300,800,480,size=110);rope=g.fabric(1500,1340,1740,1362,size=20);ro=a.pick(715,1360,975,1620);ink=(18,34,58)
    def chev(c):
        for x in(74,110):c.groove(c.line([(x,1.05),(x,.47)],1.2),.8,ink)
        for y in np.arange(1.03,.48,-.026):c.groove(c.line([(76,y+.012),(92,y),(108,y+.012)],1.4),.9,ink)
    p=a.pants('regular',bl,hem=.39,decos=[chev,a.field([(-125,.60),(305,.60),(305,.545),(-125,.545)],cr),a.ring(.600,2.4,bl.dyed(k=.7)),a.ring(.545,2.4,bl.dyed(k=.7)),a.seam(270,ink=ink)])
    w=a.tube('linen',li,.435,.172,[a.wraps((92,84,88),9,.415,.19)],out=lambda y,q,o:np.interp(y,[.172,.19,.40,.435],[.0125,.0110,.0085,.010]))
    a.tube('rope',rope,.428,.408,[a.wraps((92,66,40),2,.427,.409)],out=.0145)
    g.bare(.20,.42);a.knee('disc',rope.dyed(k=.8),w=.042,y0=.545,y1=.46,lines=[(0,2.,rope.dyed(k=.6))],stamps=[(ro,.503,.078,rope.mu)])
    a.mine(bl,([0],dict(y0=1.06,low=.64,fold=True,relief=1.)),H=.66,front=.11,back=.27)
    P=g.e.sh[D]['P0'];pc=a.pc();fr=[i for i in range(20,pc.max()+1) if (pc==i).any() and P[pc==i,1].min()>.97 and P[pc==i,1].max()<1.06 and P[pc==i,2].mean()>.08]
    g.last=[*getattr(g,'last',[]),lambda:a.asis([1,*fr],out=.004)]   # the stole and its tassels as the game made them: they end at the belt
    lowp=[i for i in range(pc.max()+1) if (pc==i).any() and P[pc==i,1].max()<1.06 and P[pc==i,1].min()>.84 and np.ptp(P[pc==i],0).max()<.14 and P[pc==i,2].mean()>.08 and .03<abs(P[pc==i,0].mean())<.22]
    print('ENDS',lowp,fr)
    g.last.append(lambda:(g.e.cover(D,np.flatnonzero((a.pc()==1)&(P[:,1]<1.035)&(P[:,2]>0))),g.e.cover(D,np.flatnonzero(np.isin(a.pc(),lowp)))))   # the ends of the stole are tucked into the belt behind their discs: hanging they went into the raised thigh
    a.forward(y0=.99,k=.36)   # the front whole over the lap
    #g.ironed={}   # one line from the belt over the lap
