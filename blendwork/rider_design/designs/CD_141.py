"""CD_141: blue trousers with the stitched chevrons of his tunic's seam, wound from the knee to his cloth shoes with linen like his arms and tied with his rope and its wooden rosette; tunic and cream skirt end over the thighs with the cut fringe"""
from atelier import *
def build(g):
    a=A(g);a.lie=dict(H=.5);D=g.shape;a.ready({D:[0]});a.coat(0,.80,slim=.15,top=1.0,snug=1.0,cone=.10)
    bl=g.fabric(960,1180,1160,1500,size=0) if 0 else g.fabric(1000,540,1150,700,size=110);li=g.fabric(1660,1190,1900,1290,size=80);cr=g.fabric(500,300,800,480,size=110);rope=g.fabric(1500,1340,1740,1362,size=20);ro=a.pick(715,1360,975,1620);ink=(18,34,58)
    def chev(c):
        for x in(74,110):c.groove(c.line([(x,1.05),(x,.47)],1.2),.8,ink)
        for y in np.arange(1.03,.48,-.026):c.groove(c.line([(76,y+.012),(92,y),(108,y+.012)],1.4),.9,ink)
    p=a.pants('regular',bl,hem=.39,decos=[chev,a.field([(-125,.60),(305,.60),(305,.545),(-125,.545)],cr),a.ring(.600,2.4,bl.dyed(k=.7)),a.ring(.545,2.4,bl.dyed(k=.7)),a.seam(270,ink=ink)])
    w=a.tube('linen',li,.435,.172,[a.wraps((92,84,88),9,.415,.19)],out=lambda y,q,o:np.interp(y,[.172,.19,.40,.435],[.0125,.0110,.0085,.010]))
    a.tube('rope',rope,.428,.408,[a.wraps((92,66,40),2,.427,.409)],out=.0145)
    g.bare(.20,.42);a.knee('disc',rope.dyed(k=.8),w=.042,y0=.545,y1=.46,lines=[(0,2.,rope.dyed(k=.6))],stamps=[(ro,.503,.078,rope.mu)])
