"""CD_102: dark trousers and boots with the gold cords and rings of the robe; the robe and its teal panels end over the thighs"""
from atelier import *
def build(g):
    a=A(g);a.lie=dict(H=.5,also=[0,3]);D=g.shape;a.ready({D:[0,3,7]});a.coat(0,.85,top=1.1,slim=.25,snug=1.13,cut=False,cone=.05);a.tier(3,None,.86,k=.48,on=[0],wide=.62,hip=True,top=1.0,tuck=.05);a.tier(7,None,.84,k=.5,on=[0],hip=True)
    dk=g.fabric(560,1300,760,1700,size=130);teal=g.fabric(700,800,760,860,size=60);gold=g.fabric(480,400,760,460,size=60);lea=g.fabric(150,1050,300,1200,size=80)
    def cord(c):
        for s in(1,-1):
            t=np.linspace(0,1,30);l=np.c_[90+s*(22-16*t**2),1.04-.36*t];m=c.line(l,4.5);c.put(m,gold,up=1.2,ao=.4,aomm=3);c.ink(m,1.,dark(gold));t=np.linspace(0,2*np.pi,24);r=c.line(np.c_[90+s*6+5.5*np.cos(t),.668+.008*np.sin(t)],3.6,True);c.put(r,gold,up=1.3);c.ink(r,1.,dark(gold))
    p=a.pants('regular',dk,hem=.42,decos=[a.field([(66,1.05),(114,1.05),(102,.74),(90,.70),(78,.74)],teal),cord,a.field([(-125,.565),(305,.565),(305,.51),(-125,.51)],teal,edge=(3.6,gold)),a.seam(270)])
    q=g.e.sh[D];P=q["P"];g.e.cover(D,np.flatnonzero((a.pc()==0)&(P[:,2]<-.03)&(np.abs(P[:,0])<.125)&(P[:,1]<1.08)))   # nothing of the robe behind the panel: it would come through when she turns
    pc=a.pc();m=(np.arange(len(P))<len(q['P0']))&(P[:,1]>.90)&(P[:,1]<1.08);v=(pc==0)&m&(P[:,2]<-.03)&(np.abs(P[:,0])<.19);P[v]*=np.array([0.88,1,0.88]);v=(pc==3)&(np.abs(P[:,0])<.09)&(P[:,1]>.965)&(P[:,1]<1.12);P[v,2]+=.007   # the robe goes in under the edge of the panel, the panel under the point of the plate
    a.boots(lea,.45,[a.band(.016,.010,.41,.16,teal,(3.,gold))],foot='low' if not a.F else 'Flow',cuff=(teal,.036,[a.ring(.446,3.4,gold),a.ring(.419,3.4,gold)]))
