"""CD_002x: breeches in the night blue of her bodice that run into the blue of her skirt with its pale lattice, blue petals in gold frames from her back over the hips, a short front with the blue chevron; her own boots"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;a.ready({D:[0,1,2,6]});a.drop([1,2,6]);g.crop(D,[0],.99)
    night=g.fabric(1180,1370,1260,1560,size=80);blue=g.fabric(260,960,640,1160,size=140);gold=g.fabric(1090,560,1240,660,size=60);pale=blue.dyed((104,190,232));lat=a.lines(170,1262,790,1424,tol=34)
    loop=a.pick(955,1850,1165,2048)
    p=a.pants('tight',night,top=1.05,hem=.32,close=(.47,-.014),decos=[a.grad(blue,.84,.58),a.frieze(lat,.665,.545,n=1,r=.075),a.seam(270,ink=(16,18,40)),a.ring(.505,5,gold)],most=.012,least=.005)
    g.inside(p,D,[7,8],gap=.002,wide=1,deep=.02)
    for at,w in((130,.050),(50,.048)):a.hip('petal','leaf',at,blue,w,1.0,.80,w1=w+.008,lift=.004,belt=.98,lines=[(0,5.,gold)])
    a.hip('shield','leaf',90,blue,.058,1.0,.775,w1=.070,lift=.017,belt=.98,lines=[(0,5.5,gold)],stamps=[(loop,.885,.075,gold.mu)])
    a.front(night,.046,1.0,.80,lift=.003,lines=[(0,3.6,gold)],more=lambda c:(c.put(c.line([(-.05,.955),(0,.885),(.05,.955)],11),blue,up=.6),c.ink(c.line([(-.05,.955),(0,.885),(.05,.955)],11),1.,dark(blue))))
