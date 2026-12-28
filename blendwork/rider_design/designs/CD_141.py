"""CD_141: blue trousers with the stitched chevrons of his tunic's seam, wound from the knee to his cloth shoes with linen like his arms and tied with his rope and its wooden rosette; the cream skirt whole and short with its seam and cut fringe, the blue tunic over it before and behind"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;a.ready({D:[0]});P=g.e.sh[D]['P0'];pc=a.pc();g.e.cover(D,np.flatnonzero((pc==0)&(P[:,1]<1.10)&(np.abs(P[:,0])<.26)));
    bl=g.fabric(960,1180,1160,1500,size=0) if 0 else g.fabric(1000,540,1150,700,size=110);li=g.fabric(1660,1190,1900,1290,size=80);cr=g.fabric(500,300,800,480,size=110);rope=g.fabric(1500,1340,1740,1362,size=20);ro=a.pick(715,1360,975,1620);ink=(18,34,58)
    def chev(c):
        for x in(74,110):c.groove(c.line([(x,1.05),(x,.47)],1.2),.8,ink)
        for y in np.arange(1.03,.48,-.026):c.groove(c.line([(76,y+.012),(92,y),(108,y+.012)],1.4),.9,ink)
    p=a.pants('regular',bl,hem=.39,decos=[chev,a.field([(-125,.60),(305,.60),(305,.545),(-125,.545)],cr),a.ring(.600,2.4,bl.dyed(k=.7)),a.ring(.545,2.4,bl.dyed(k=.7)),a.seam(270,ink=ink)])
    w=a.tube('linen',li,.435,.172,[a.wraps((92,84,88),9,.415,.19)],out=lambda y,q,o:np.interp(y,[.172,.19,.40,.435],[.0125,.0110,.0085,.010]))
    a.tube('rope',rope,.428,.408,[a.wraps((92,66,40),2,.427,.409)],out=.0145)
    g.bare(.20,.42);a.knee('disc',rope.dyed(k=.8),w=.042,y0=.545,y1=.46,lines=[(0,2.,rope.dyed(k=.6))],stamps=[(ro,.503,.078,rope.mu)])
    H=.80;q=g.e.sh[D];col=pictures(g.m)['BC'];n=len(col);uv=q['uv']%1;C=col[np.clip((uv[:,1]*n).astype(int),0,n-1),np.clip((uv[:,0]*col.shape[1]).astype(int),0,col.shape[1]-1),:3].astype(int)
    g.late.append(lambda:g.e.cover(D,np.flatnonzero((pc==0)&(P[:,1]<1.18)&(np.abs(P[:,0])<.26)&(uv[:,0]>.06)&(uv[:,0]<.42)&(uv[:,1]<.13))))   # what was left of the old cream skirt under the tunic's arch
    def seam(c):
        c.groove(c.line([(-10,H+.030),(195,H+.030)],1.4),.9,(120,112,128))
        for x in np.arange(-2,190,7.):m=c.poly([(x-.5,H-.01),(x+.5,H-.01),(x,H+.022)]);c.shade(m*.9);c.groove(c.line([(x,H-.01),(x,H+.022)],1.3),1.,(110,102,118))
    a.skirt(cr,H,front=.06,back=.13,top=1.19,on=[],over=[9],flare=.10,lift=.004,pleats=16,depth=.004,decos=[a.pleats(16,1.1,H+.04,(150,142,150)),seam]);k=dict(top=1.135,on=[],point=0.,lift=.013)
    ed=lambda lo:[lambda c:[c.groove(c.line([(-60,lo+d),(240,lo+d)],1.3),.8,ink) for d in(.010,.018)]]
    a.tab(bl,None,0,.885,w=34.,decos=ed(.885),**k);a.tab(bl,None,180,.955,w=38.,decos=ed(.955),**k)
