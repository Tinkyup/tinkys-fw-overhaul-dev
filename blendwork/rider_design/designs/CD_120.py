"""CD_120: dark blue riding trousers with the green nested lozenges and steps of his wrap over the knee, an iron rosette on a leather knee guard and buckled leather boots; his own wrap and leather apron, only shorter, the waist as on foot"""
from atelier import *
def out(a,ids,d):
    """each of these plates whole, a little further out from the body, fast on the hip"""
    P=a.g.e.sh[a.D]['P0'];pc=a.pc()
    for i in ids:
        k=pc==i
        if k.any():c=P[k].mean(0);r=max(np.hypot(c[0],c[2]),.05);a.charm([i],bone={'Jnt_C_Hip':1.},move=(c[0]/r*d,0,c[2]/r*d))
def build(g):
    a=A(g);g.late=[];D=g.shape;P=g.e.sh[D]['P'];pc=a.pc();low=[i for i in range(pc.max()+1) if (pc==i).any() and (P[pc==i][:,1].max()<.36 or .74<P[pc==i][:,1].min() and P[pc==i][:,1].max()<.77)];a.ready({D:[0,1,10,11]+low},keep=[12, 14, 17, 22, 23]);a.drop([10,11,60,77]+low);
    nv=g.fabric(280,790,480,1000,size=110);grn=g.fabric(150,1110,170,1130,size=14).dyed((104,128,58));lea=g.fabric(860,1650,1000,1750,size=80);te=g.fabric(440,1830,570,2000,size=80);iron=g.fabric(1960,40,2030,300,size=50);ro=a.pick(1555,255,1655,350)
    p=a.pants('regular',nv,hem=.42,decos=[a.meander(12,.715,.690,4,grn),a.lozenges(8,.632,.090,4.2,grn,rows=3),a.lozenges(8,.632,.090,4.2,grn,rows=3,phase=22.5) if 0 else a.ring(.578,4,grn),a.seam(92),a.seam(270)])
    a.boots(lea,.45,[a.band(.013,.010,.41,.22,te,(3.,lea.dyed(k=1.25)))],foot='soft',cuff=(lea.dyed(k=.85),.036,[a.ring(.445,3,iron),a.ring(.420,3,iron)]))
    a.knee('disc',lea,w=.050,y0=.560,y1=.46,lines=[(0,4.5,iron)],stamps=[(ro,.510,.072,iron.mu)])
    a.mine(nv,([1],dict(y0=.99,fold=True,low=.66,relief=.6)),H=.68,front=.11,back=.23)
    n_=g.e.named('PartsA')[0];a.rigid([0],n_)
    out(a,range(17,26),.013)   # the silver rosettes lie on the belts, each whole
    P_=g.e.sh[D]['P0'];pc_=a.pc();g.e.cover(D,np.flatnonzero((pc_==0)&(P_[:,2]<0)&(P_[:,1]<.95)))   # the leather behind came out over the saddle
    g.last=[*getattr(g,'last',[]),lambda:a.lap([0],y0=.98,k=.50,tilt=.46,out=.020,narrow=0,mask=P_[:,2]>0)]   # the leather apron whole over the lap
