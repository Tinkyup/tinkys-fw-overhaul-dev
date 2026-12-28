"""CD_042: dark green trousers with the gold zigzag of his skirt running down to the knee, in his own greaves; a new short kilt with the zigzag along its hem under the green wrap, his trefoil on a short tab"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;a.ready({D:[4,6]});a.drop([4,6,17]);H=.785
    gr=g.fabric(760,1330,1000,1420,size=80);dk=g.fabric(600,1880,740,1980,size=80);gold=g.fabric(200,770,240,1000,size=50);tre=a.lines(1876,585,1990,736,tol=30);teal=g.fabric(1870,480,1960,570,size=60)
    p=a.pants('regular',gr,hem=.44,decos=[a.zig(9,.70,.535,2.8,gold),a.ring(.520,3,gold),a.seam(270)],under=[9,10,14,15])
    k=dict(on=[],over=[2],front=.06,back=.13,top=1.03)
    a.skirt(dk,H,flare=.10,lift=.004,pleats=14,depth=.004,decos=[a.grad(gr,H+.13,H+.03),a.zig(34,H+.075,H+.006,2.4,gold),a.pleats(14,1.0,H+.09,(6,14,14))],**k)
    a.tab(teal,tre,0,.80,w=12.5,top=1.03,point=.020,lift=.014,flare=.10,on=[],side=(1,),r=.15)
    q=g.e.sh[D];v=np.flatnonzero((a.pc()==2)&(q['P'][:,1]<.96)&(q['P'][:,2]<0));y=q['P'][v,1];t=np.clip(-q['P'][v,2]/.06,0,1);q['P'][v,1]=y+(.96-y)*.45*t;q['done'][v]=True   # the green wrap behind ends above the saddle's edge, emblem and all
