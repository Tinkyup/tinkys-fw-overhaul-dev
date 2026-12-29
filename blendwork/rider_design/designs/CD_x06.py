"""CD_x06: his own white coat with the golden wave over the pleated plum skirt with its tabard, only shorter, the waist as on foot; plum riding shorts, the thigh free above his own armoured boots as in the outfit itself"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;K=g.e.named('Keep')[0];a.ready({g.e.named('Add')[0]:[0,1]})
    pu=g.fabric(745,1180,1010,1260,size=60);gold=g.fabric(820,690,980,715,size=20);white=g.fabric(130,255,300,345,size=80).dyed((236,234,240));pl=g.fabric(60,680,440,900,size=100);dk=(34,14,40)
    a.pants('tight',pu,hem=.775,bare=(.80,1.06),decos=[a.ring(.789,5,gold),a.seam(92),a.seam(270)])
    a.shift([0,1],dy=.085,sh=g.e.named('Add')[0])   # the wings behind sit above the back edge of the saddle
    a.mine(pu,([1],dict(y0=1.06,low=.66)),([0],dict(sh=K,y0=1.06,low=.66,fold=True,out=.016)),H=.66,front=.11,back=.27)
    g.nounder=True   # black slivers came at the edge of the white cloth
