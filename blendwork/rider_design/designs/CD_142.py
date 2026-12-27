"""CD_142: a short red skirt with the white triangles of the long one along its hem, under her leather belt and strips, over her own shorts"""
from atelier import *
def build(g):
    a=A(g);K=g.e.named('Keep')[0];a.drop([0],K)
    red=g.fabric(300,40,480,140,size=60).dyed((158,52,62));dr=red.dyed(k=.55);wh=g.fabric(1000,1400,1100,1500,size=40).dyed((222,214,205))
    H=.735;a.skirt(red,H,front=.05,back=.15,over=[0,9,10],flare=.06,lift=.004,decos=[a.field([(-10,H+.034),(190,H+.034),(190,H+.006),(-10,H+.006)],dr),lambda c:c.put(c.poly(*[[(x-5.2,H+.010),(x+5.2,H+.010),(x,H+.030)] for x in range(9,180,18)]),wh)])
