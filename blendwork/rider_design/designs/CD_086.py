"""CD_086: dark teal riding trousers with the red border and its teal triangles from his sash, engraved iron at the knee, and buckled leather boots; his leather skirt stays"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;P=g.e.sh[D]['P'];pc=a.pc();low=[i for i in range(pc.max()+1) if (pc==i).any() and P[pc==i][:,1].max()<.36];a.ready({D:[2,10,11]+low},keep=[0, 3, 6, 21, 22, 23]);a.drop([10,11,59,80]+low);
    te=g.fabric(480,1530,520,1780,size=60);red=g.fabric(1180,1300,1320,1450,size=70);lea=g.fabric(1450,790,1700,900,size=80);iron=g.fabric(670,1310,780,1420,size=60);fl=a.pick(478,1140,585,1255)
    p=a.pants('regular',te,hem=.42,decos=[a.field([(-125,.645),(305,.645),(305,.575),(-125,.575)],red),a.zig(11,.638,.582,2.2,te.dyed(k=.6)),a.teeth(11,.630,.590,.578,te.dyed(k=1.25)),a.ring(.572,4,lea),a.ring(.648,4,lea),a.stripe(92,16,te.dyed(k=1.25),y0=1.05,y1=.65,edge=(3,lea))])
    a.boots(lea,.45,[a.band(.013,.010,.41,.22,te,(3.,lea.dyed(k=1.2)))],foot='soft',trims=[],cuff=(lea.dyed(k=.85),.036,[a.ring(.445,3,iron),a.ring(.420,3,iron)]))
    a.strap(.33,.022,lea.dyed(k=.7),[a.studs([(x,.341) for x in range(-60,270,60)],3.6,iron)]) if 0 else None
    a.knee('disc',lea,w=.050,y0=.560,y1=.46,lines=[(0,4.5,iron)],stamps=[(fl,.510,.072,iron.mu)])
    g.inside(p,D,[0],gap=.003,wide=2)
    q=g.e.sh[D];g.e.cover(D,np.flatnonzero((a.pc()==2)&(q['P'][:,2]<0)&(q['P0'][:,1]<.90)))   # the tip of the leather behind lay on the saddle
