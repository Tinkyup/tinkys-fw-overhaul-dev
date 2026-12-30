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
    P1_=g.e.sh[D]['P0'];g.e.cover(D,np.flatnonzero((a.pc()==1)&(P1_[:,1]<1.075)&(P1_[:,1]>.2)&(g.e.on(D,'Arm|Hand')<.2)));H,f_,b_,w_=a.short(.68,.07,.13,.12);lo=H   # the blue tunic cut short was crumpled under the belts (critics, 2026-12-30): made new
    def draw(c):
        m=c.poly([(-9,lo+.026),(196,lo+.026),(196,lo-.03),(-9,lo-.03)]);c.put(m,te,up=.5,ao=.4,aomm=3);c.ink(m,1.,dark(nv,.5))
        k=c.line([(-9,lo+.036),(196,lo+.036)],3);c.put(k,grn,up=.4)
        for t in(30,52,76,100,124,150):c.groove(c.line([(t,1.04),(t+1.5,lo+.04)],1.6),.7,dark(nv,.55))
    a.skirt(nv,H,f_,b_,on=[],top=1.09,flare=w_,lift=.002,ppm=560,decos=[draw]);g.untangle=True
    n_=g.e.named('PartsA')[0];a.rigid([0],n_)
    P_=g.e.sh[D]['P0'];g.e.cover(D,np.flatnonzero((a.pc()==0)&(P_[:,1]<1.02)&(g.e.on(D,'Arm|Hand')<.2)))   # the leather below the belts broke over the lap: made new as a whole apron
    grc=g.fabric(860,1650,1000,1750,size=80).dyed((62,74,62))
    def apron(c):
        m=c.poly([(-13,1.12),(13,1.12),(15,.82),(-15,.82)]);c.put(m,grc,up=-.3,ao=.5,aomm=3);c.ink(m,1.,dark(lea,.5))
        for s_ in(1,-1):
            c.ink(c.line([(s_*52,1.12),(s_*54,.875),(s_*17,.868)],1.4),1.,dark(lea,.45));c.groove(c.line([(s_*34,1.06),(s_*36,.875)],1.4),.7,dark(lea,.5))
    a.gown(lea,top=1.07,hem=lambda x:.850-.0002*np.asarray(x,float),folds=(),out=.99,lift=.009,span=(0.,58.),droop=.4,decos=[apron],name='skirt2')
