"""CD_042: dark green trousers with the gold zigzag of his skirt running down to the knee, in his own greaves; his own zigzag skirt, wrap, trefoil panel and the tail behind, only shorter, the waist as on foot"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;a.ready({D:[2,4,6,17,28,37,38,56,67]});u_=g.e.sh[D]['uv']%1;a.drop([6]+[i for i in range(30,a.pc().max()+1) if (a.pc()==i).any() and .285<u_[a.pc()==i,0].mean()<.345 and .24<u_[a.pc()==i,1].mean()<.36]);H=.785
    gr=g.fabric(760,1330,1000,1420,size=80);dk=g.fabric(600,1880,740,1980,size=80);gold=g.fabric(200,770,240,1000,size=50);tre=g.cut(1860,585,2022,736,only=((222,190,150),90),soft=30);teal=g.fabric(1870,480,1960,570,size=60)
    p=a.pants('regular',gr,hem=.44,bare=(.422,1.045),decos=[a.zig(9,.70,.535,2.8,gold),a.ring(.520,3,gold),a.seam(270)],under=[9,10,14,15])
    a.mine(dk,([4],dict(y0=1.03)),([2],dict(y0=1.03,low=.66,out=.012)),([37,38,56,67],dict(y0=1.03,low=.66,out=.018,lining=False)),H=.66,front=.11,back=.27)
    waist={'Jnt_C_Hip':.4,'Jnt_C_Spine1':.6};a.asis([21]);a.rigid([23],move=(0,0,-.012),bone=waist);a.rigid([28],move=(0,.01,-.016),turn=12,size=.85,bone=waist);a.above([21],over=[16],gap=.004)
    P0=g.e.sh[D]['P0'];pc=a.pc()
    for i in range(34,95):   # the beads over the back lie on the skin, each whole
        k=pc==i
        if k.any() and np.ptp(P0[k],axis=0).max()<.05 and P0[k,1].mean()>1.04 and (P0[k,1].mean()>1.09 or P0[k,2].mean()<.02) and np.hypot(P0[k,0],P0[k,2]).mean()<.25:m=P0[k].mean(0);a.charm([i],move=(m[0]/np.hypot(m[0],m[2])*.012,0,m[2]/np.hypot(m[0],m[2])*.012),bone=waist if m[1]>1.09 else {'Jnt_C_Hip':1.})   # string, clasp and tassel move as one
    g.last=[*getattr(g,'last',[]),lambda:(a.lap([17],y0=0.97,k=0.58,tilt=0.62,at=.10,out=0.024,narrow=.1),)]   # front panels whole over the lap
