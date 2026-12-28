"""CD_120: dark blue riding trousers with the green nested lozenges and steps of his wrap over the knee, an iron rosette on a leather knee guard and buckled leather boots; the wrap behind ends over the saddle"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;P=g.e.sh[D]['P'];pc=a.pc();low=[i for i in range(pc.max()+1) if (pc==i).any() and (P[pc==i][:,1].max()<.36 or .74<P[pc==i][:,1].min() and P[pc==i][:,1].max()<.77)];a.ready({D:[1,10,11]+low},keep=[12, 14, 17, 22, 23]);a.drop([10,11,60,77]+low);
    v=np.flatnonzero((pc==0)&(P[:,1]<.93)&(P[:,2]<-.06));g.e.cover(D,v)   # the stiff flap behind stood out over the saddle, the wrap covers the place
    q=g.e.sh[D];v=np.flatnonzero((pc==0)&(q['P0'][:,1]<.89)&(q['P0'][:,2]>.05)&(np.abs(q['P0'][:,0])<.13));q['P'][v,1]=.89-(.89-q['P'][v,1])*.40;q['done'][v]=True   # the apron ends above the saddle horn
    nv=g.fabric(280,790,480,1000,size=110);grn=g.fabric(150,1110,170,1130,size=14).dyed((104,128,58));lea=g.fabric(860,1650,1000,1750,size=80);te=g.fabric(440,1830,570,2000,size=80);iron=g.fabric(1960,40,2030,300,size=50);ro=a.pick(1555,255,1655,350)
    p=a.pants('regular',nv,hem=.42,decos=[a.meander(12,.715,.690,4,grn),a.lozenges(8,.632,.090,4.2,grn,rows=3),a.lozenges(8,.632,.090,4.2,grn,rows=3,phase=22.5) if 0 else a.ring(.578,4,grn),a.seam(92),a.seam(270)])
    a.boots(lea,.45,[a.band(.013,.010,.41,.22,te,(3.,lea.dyed(k=1.25)))],foot='soft',cuff=(lea.dyed(k=.85),.036,[a.ring(.445,3,iron),a.ring(.420,3,iron)]))
    a.knee('disc',lea,w=.050,y0=.560,y1=.46,lines=[(0,4.5,iron)],stamps=[(ro,.510,.072,iron.mu)])
