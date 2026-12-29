"""CD_086: dark teal riding trousers with the red border and its teal triangles from his sash, engraved iron at the knee, and buckled leather boots; his own leather panels, sash and torn cloth as on foot, laid over the seated legs"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;P=g.e.sh[D]['P'];pc=a.pc();low=[i for i in range(pc.max()+1) if (pc==i).any() and P[pc==i][:,1].max()<.36];a.ready({D:[2,3,9,10,11,20]+low},keep=[0, 6, 21, 22, 23]);a.drop([10,11,59,80]+low);
    te=g.fabric(480,1530,520,1780,size=60);red=g.fabric(1180,1300,1320,1450,size=70);lea=g.fabric(1450,790,1700,900,size=80);iron=g.fabric(670,1310,780,1420,size=60);fl=a.pick(478,1140,585,1255)
    p=a.pants('regular',te,hem=.42,decos=[a.field([(-125,1.2),(305,1.2),(305,.87),(-125,.87)],lea.dyed(k=.9)),a.field([(-125,.645),(305,.645),(305,.575),(-125,.575)],red),a.zig(11,.638,.582,2.2,te.dyed(k=.6)),a.teeth(11,.630,.590,.578,te.dyed(k=1.25)),a.ring(.572,4,lea),a.ring(.648,4,lea),a.stripe(92,16,te.dyed(k=1.25),y0=1.05,y1=.65,edge=(3,lea))])
    a.boots(lea,.45,[a.band(.013,.010,.41,.22,te,(3.,lea.dyed(k=1.2)))],foot='soft',trims=[],cuff=(lea.dyed(k=.85),.036,[a.ring(.445,3,iron),a.ring(.420,3,iron)]))
    a.strap(.33,.022,lea.dyed(k=.7),[a.studs([(x,.341) for x in range(-60,270,60)],3.6,iron)]) if 0 else None
    a.knee('disc',lea,w=.050,y0=.560,y1=.46,lines=[(0,4.5,iron)],stamps=[(fl,.510,.072,iron.mu)])
    a.mine(te,([20],dict(y0=1.04,low=.72,lining=False)),([3],dict(y0=1.04,low=.72,out=.016,lining=False)),([9],dict(y0=1.04,low=.66,out=.022,lining=False)),H=.68,front=.06,back=.27)
    a.drop([0],g.e.named('Inner')[0])
    a.above([6],over=[2,3],gap=.005)
    for i in(21,22,23):c_=g.e.sh[D]['P0'][a.pc()==i].mean(0);r=np.hypot(c_[0],c_[2]);a.charm([i],bone={'Jnt_C_Hip':.5,'Jnt_C_Spine1':.5},move=(c_[0]/r*.012,-.016,c_[2]/r*.012))   # the silver rosettes keep their round shape
    g.last=[*getattr(g,'last',[]),lambda:a.lap([2],y0=.96,k=.52,tilt=.50,out=.020,narrow=.05)]   # the front panel whole over the lap
