"""CD_052: his tunic ends on the thigh: a short tunic skirt with the grey border all round, open in front, over his own wide trousers"""
from atelier import *
def build(g):
    a=A(g);a.drop([2]);cr=g.fabric(480,1300,1250,1500,size=90);gr=g.fabric(1330,1960,1600,2000,size=18).dyed((166,160,140));ln=(110,106,96);H=.72;A0=5.
    def border(c):
        for d,w in((.012,.024),):
            m=c.shape(Polygon([(A0-9,H-.05),(200,H-.05),(200,H+.030),(A0+7,H+.030),(A0+7,1.2),(A0-9,1.2)]));m2=c.poly([(A0-9,H-.05),(200,H-.05),(200,H+.030),(A0+7,H+.030),(A0+7,1.2),(A0-9,1.2)]);c.put(m2,gr);c.ink(m2,1.2,ln)
    a.skirt(cr,H,top=1.12,front=.05,back=.125,span=(A0,180.),on=[('Dress',4)],flare=.10,over=[13,12],decos=[border])
