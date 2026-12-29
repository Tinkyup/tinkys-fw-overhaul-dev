"""CD_094: his own purple kilt and the torn black one below it, only shorter, under belt, chains and dagger as on foot, over his own armoured trousers"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;a.legs([12,6,7,30,31,10,11]);
    bk=g.fabric(60,400,240,900,size=70)
    a.mine(bk,([0],dict(y0=.95,sew=.02,low=('hem',0.))),([1],dict(y0=.99,low=('hem',.08),out=.014)),H=.68,front=.11)
    a.follow([i for i in range(47,79) if i not in(49,55)],1,size=1.)   # the chain, link by link
    a.rigid(range(8),sh=g.e.named('PartsA')[0],move=(0,.140,-.040),lean=-27,pivot=(.16,.95,-.18))   # the dagger lies flatter: its tip went through the saddle
