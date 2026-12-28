"""CD_086: dark teal riding trousers with the red border and its teal triangles from his sash, engraved iron at the knee, and buckled leather boots; his leather skirt whole, with the teal middle and the studded band along its hem"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;P=g.e.sh[D]['P'];pc=a.pc();low=[i for i in range(pc.max()+1) if (pc==i).any() and P[pc==i][:,1].max()<.36];a.ready({D:[2,10,11]+low},keep=[0, 3, 6, 21, 22, 23]);a.drop([2,9,10,11,59,80]+low);
    te=g.fabric(480,1530,520,1780,size=60);red=g.fabric(1180,1300,1320,1450,size=70);lea=g.fabric(1450,790,1700,900,size=80);iron=g.fabric(670,1310,780,1420,size=60);fl=a.pick(478,1140,585,1255)
    p=a.pants('regular',te,hem=.42,decos=[a.field([(-125,1.2),(305,1.2),(305,.87),(-125,.87)],lea.dyed(k=.9)),a.field([(-125,.645),(305,.645),(305,.575),(-125,.575)],red),a.zig(11,.638,.582,2.2,te.dyed(k=.6)),a.teeth(11,.630,.590,.578,te.dyed(k=1.25)),a.ring(.572,4,lea),a.ring(.648,4,lea),a.stripe(92,16,te.dyed(k=1.25),y0=1.05,y1=.65,edge=(3,lea))])
    a.boots(lea,.45,[a.band(.013,.010,.41,.22,te,(3.,lea.dyed(k=1.2)))],foot='soft',trims=[],cuff=(lea.dyed(k=.85),.036,[a.ring(.445,3,iron),a.ring(.420,3,iron)]))
    a.strap(.33,.022,lea.dyed(k=.7),[a.studs([(x,.341) for x in range(-60,270,60)],3.6,iron)]) if 0 else None
    a.knee('disc',lea,w=.050,y0=.560,y1=.46,lines=[(0,4.5,iron)],stamps=[(fl,.510,.072,iron.mu)])
    g.inside(p,D,[0],gap=.003,wide=2)
    H=.80;P0=g.e.sh[D]['P0'];g.e.cover(D,np.flatnonzero((pc==3)&(P0[:,1]<1.03)&(P0[:,2]>-.02)));a.drop([0],g.e.named('Inner')[0])   # the sash's point below the belt lay half in the leather
    def plates(c):
        for x in(0,180):
            m=c.poly([(x-15,1.2),(x+15,1.2),(x+15,H-.05),(x-15,H-.05)]);c.put(m,te,up=.5)
            for d in(-15,15):m=c.line([(x+d,1.2),(x+d,H-.05)],7);c.put(m,lea.dyed(k=1.2),up=1.1);c.ink(m,1.1,(24,18,14))
            for y in(H+.045,H+.056):c.groove(c.line([(x-11,y),(x,y+.022),(x+11,y)],1.5),.9,(10,40,40))
        for x in(52,128):c.groove(c.line([(x-20,1.1),(x-20,H+.05),(x,H+.030),(x+20,H+.05),(x+20,1.1)],1.6),.9,(20,14,10))
        m=c.poly([(-10,H+.022),(195,H+.022),(195,H-.05),(-10,H-.05)]);c.put(m,lea.dyed(k=1.15),up=1.);c.ink(m,1.2,(24,18,14))
        for x in np.arange(6,180,14.):c.disc(x,H+.011,.0035,iron) if hasattr(c,'disc') else a.studs([(x,H+.011)],3.4,iron)(c)
    a.skirt(lea.dyed(k=.9),H,front=.06,back=.13,top=1.10,on=[],over=[3],flare=.10,lift=.013,decos=[plates])
    a.above([6],over=[2,3],gap=.005)
    for i in(21,22,23):c_=g.e.sh[D]['P0'][a.pc()==i].mean(0);r=np.hypot(c_[0],c_[2]);a.charm([i],bone={'Jnt_C_Hip':.5,'Jnt_C_Spine1':.5},move=(c_[0]/r*.012,-.016,c_[2]/r*.012))   # the silver rosettes keep their round shape
