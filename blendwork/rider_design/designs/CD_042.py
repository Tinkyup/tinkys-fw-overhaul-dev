"""CD_042: dark green trousers with the gold zigzag of his skirt running down to the knee, in his own greaves; the skirt ends over the thighs with its zigzag hem, the trefoil on the side of the leg"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;a.ready({D:[4,6]});a.drop([6]);q=g.e.sh[D];g.e.cover(D,np.flatnonzero((a.pc()==4)&(q['P0'][:,1]>.80)&(q['P0'][:,2]<-.02)));   # under the green wrap
    gr=g.fabric(760,1330,1000,1420,size=80);gold=g.fabric(200,770,240,1000,size=50);tre=a.lines(1876,585,1990,736,tol=30)
    p=a.pants('regular',gr,hem=.44,decos=[a.zig(9,.70,.535,2.8,gold),a.ring(.520,3,gold),a.seam(270)],under=[9,10,14,15])
