"""CD_x06: dark purple breeches with the gold chevrons and the diamond of his tabard, tucked into his own armoured boots; the white half skirt ends over the thighs with its gold double line and diamonds"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;K=g.e.named('Keep')[0];a.ready({D:[1],K:[0],g.e.named('Add')[0]:[0,1]});a.coat(0,.945,slim=.5,sh=K);a.coat(1,.80,slim=.7,cut=False)
    pu=g.fabric(745,1180,1010,1260,size=60);gold=g.fabric(820,690,980,715,size=20)
    def chev(c):
        for y,m in((.712,9),(.684,3.2)):
            l=c.line([(-135+45*i,y+(.030 if i%2 else 0)) for i in range(11)],m);c.put(l,gold,up=1.,ao=.4,aomm=3);c.ink(l,1.,dark(gold))
        for x in(0,90,180,270):
            for k,f in((1,gold),(.5,pu)):
                m=c.poly([(x,.768+.026*k),(x+8*k,.768),(x,.768-.026*k),(x-8*k,.768)]);c.put(m,f,up=1.1);c.ink(m,1.,dark(gold))
    p=a.pants('regular',pu,hem=.50,decos=[chev,a.seam(92),a.seam(270)],under=[7,8,9,10,14,15,21,22,23,24])
    a.shift([0,1],dy=.05,sh=g.e.named('Add')[0])   # the wings behind sit above the back edge of the saddle
    Q=g.e.sh[K]['P'];g.e.cover(K,np.flatnonzero((a.pc(K)==0)&(Q[:,2]<-.03)&(Q[:,1]<.995)&(np.abs(Q[:,0])<.17)))   # and the white cloth under them does not come out below
