"""CD_120: dark blue riding trousers with the green nested lozenges and steps of his wrap over the knee, an iron rosette on a leather knee guard and buckled leather boots; the wrap behind ends over the saddle"""
from atelier import *
def out(a,ids,d):
    """each of these plates whole, a little further out from the body, fast on the hip"""
    P=a.g.e.sh[a.D]['P0'];pc=a.pc()
    for i in ids:
        k=pc==i
        if k.any():c=P[k].mean(0);r=max(np.hypot(c[0],c[2]),.05);a.charm([i],bone={'Jnt_C_Hip':1.},move=(c[0]/r*d,0,c[2]/r*d))
def build(g):
    a=A(g);g.late=[];D=g.shape;P=g.e.sh[D]['P'];pc=a.pc();low=[i for i in range(pc.max()+1) if (pc==i).any() and (P[pc==i][:,1].max()<.36 or .74<P[pc==i][:,1].min() and P[pc==i][:,1].max()<.77)];a.ready({D:[1,10,11]+low},keep=[12, 14, 17, 22, 23]);a.drop([10,11,60,77]+low);
    v=np.flatnonzero((pc==0)&(P[:,1]<.93)&(P[:,2]<-.06));g.e.cover(D,v)   # the stiff flap behind stood out over the saddle, the wrap covers the place
    q=g.e.sh[D];v=np.flatnonzero((pc==0)&(q['P0'][:,1]<.89)&(q['P0'][:,2]>.05)&(np.abs(q['P0'][:,0])<.13));q['P'][v,1]=.89-(.89-q['P'][v,1])*.40;q['done'][v]=True   # the apron ends above the saddle horn
    nv=g.fabric(280,790,480,1000,size=110);grn=g.fabric(150,1110,170,1130,size=14).dyed((104,128,58));lea=g.fabric(860,1650,1000,1750,size=80);te=g.fabric(440,1830,570,2000,size=80);iron=g.fabric(1960,40,2030,300,size=50);ro=a.pick(1555,255,1655,350)
    p=a.pants('regular',nv,hem=.42,decos=[a.meander(12,.715,.690,4,grn),a.lozenges(8,.632,.090,4.2,grn,rows=3),a.lozenges(8,.632,.090,4.2,grn,rows=3,phase=22.5) if 0 else a.ring(.578,4,grn),a.seam(92),a.seam(270)])
    a.boots(lea,.45,[a.band(.013,.010,.41,.22,te,(3.,lea.dyed(k=1.25)))],foot='soft',cuff=(lea.dyed(k=.85),.036,[a.ring(.445,3,iron),a.ring(.420,3,iron)]))
    a.knee('disc',lea,w=.050,y0=.560,y1=.46,lines=[(0,4.5,iron)],stamps=[(ro,.510,.072,iron.mu)])
    # the leather apron with its green middle, whole and short: the old one crumpled over the raised thighs
    n_=g.e.named('Pants')[0];g.e.cover(D,np.flatnonzero((a.pc()==0)&(g.e.sh[D]['P0'][:,1]<1.04)&(g.e.sh[D]['P0'][:,2]>.03)&(np.abs(g.e.sh[D]['P0'][:,0])<.16)));lo=.82
    def bands(c):
        m=c.poly([(-8.5,1.2),(8.5,1.2),(8.5,lo-.03),(-8.5,lo-.03)]);c.put(m,te,up=.5);c.ink(m,1.3,(20,14,12))
        for x in(-20.5,-15,15,20.5):c.groove(c.line([(x,1.1),(x,lo-.03)],1.8),1.,(24,16,14))
        c.groove(c.line([(-22,lo+.012),(22,lo+.012)],1.6),1.,(24,16,14))
    a.tab(lea.dyed(k=.72),None,0,lo,w=22.,top=1.09,point=0.,lift=.020,flare=.13,on=[],over=[12,14,26,27,58,59,19,21],decos=[bands])
    # his blue wrap, whole and short, open before the apron, with the green meander
    P0=g.e.sh[D]['P0'];g.e.cover(D,np.flatnonzero((a.pc()==1)&(P0[:,1]<1.05)&(np.abs(P0[:,0])<.42)));H=.80
    a.skirt(nv,H,front=.05,back=.13,top=1.085,name='wrap',span=(26.,180.),flare=.12,lift=.012,ppm=800,on=[],over=[12,14,17,18,19,20,21,22,23,24,25,39],pleats=12,depth=.004,decos=[a.pleats(12,1.04,H+.06,(12,16,28)),a.ring(H+.010,4,grn),a.zig(16,H+.050,H+.026,3.,grn)])
    n_=g.e.named('PartsA')[0];a.rigid([0],n_)
    out(a,range(17,26),.013)   # the silver rosettes lie on the belts, each whole
    g.e.cover(D,np.flatnonzero((a.pc()==0)&(g.e.sh[D]['P0'][:,1]<1.0)&(np.abs(g.e.sh[D]['P0'][:,0])<.40)&(g.e.sh[D]['P0'][:,2]<.06)))   # rags of the old apron's inner side showed behind, under the wrap
