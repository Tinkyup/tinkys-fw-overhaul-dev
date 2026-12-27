"""CD_031y: black breeches with her orange cord down the side and the gold lozenges of her overskirt above the knee; the olive overskirt with its gold lines and the red ruffles end over the thighs"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;a.ready({D:[0,1,4,11,36]});a.drop([1,36]);[a.coat(i,.80,slim=.5) for i in(4,11)]
    bl=g.fabric(150,150,400,600,size=130);org=g.fabric(1250,1332,1600,1350,size=14);gold=g.fabric(1330,1925,1420,2030,size=40);red=g.fabric(560,920,760,1040,size=60)
    p=a.pants('tight',bl,top=1.04,bare=(.424,1.01),hem=.42,decos=[a.stripe(92,7,org,y0=1.05,y1=.62,edge=(2.4,gold)),a.zig(4,.66,.56,3.4,gold),a.zig(4,.61,.51,3.4,gold,phase=0),a.ring(.485,6,org),a.seam(270)],most=.012,under=[21,22])
    a.tier(0,None,.77,k=.36,top=.97,on=[4,11],tuck=.05,gap=.014);q=g.e.sh[D];v=np.flatnonzero((a.pc()==7)&(q["P"][:,2]>0)&(np.abs(q["P"][:,0])<.09)&(q["P"][:,1]<.95));q["P"][v,2]-=.022*np.clip((.09-np.abs(q["P"][v,0]))/.04,0,1)*np.clip((.95-q["P"][v,1])/.03,0,1);q["done"][v]=True;a.above([4],over=[0,7],low=.7)
    q=g.e.sh[D];P=q['P'];v=np.flatnonzero(a.pc()==11);d=np.abs(np.degrees(np.arctan2(P[v,0],P[v,2])));r=np.hypot(P[v,0],P[v,2]);t=1-.030*np.clip((d-135)/20,0,1)/r;P[v,0]*=t;P[v,2]*=t   # the sash's end stays under the overskirt at the back
