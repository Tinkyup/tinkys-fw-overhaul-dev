"""CD_002: breeches in the night blue of her gown that run into its bright blue below the knee, blue shields in gold frames from her back over the hips, feather-purple boots with her gold, the short pennant before the saddle"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;a.ready({D:[0]});g.crop(D,[0],1.05);a.drop([17,18,19])
    night=g.fabric(1300,1080,1800,1250,size=140);blue=g.fabric(640,1660,1000,1940,size=140);gold=g.fabric(1720,60,1820,110,size=44);plum=g.fabric(60,170,200,230,size=50);sky=blue.dyed((70,150,226))
    shield=g.cut(1648,250,1905,540,key=(189,189,189),tol=26,soft=16);cross=a.pick(1375,150,1695,600)
    p=a.pants('tight',night,hem=.32,close=(.47,-.014),most=.012,least=.005,decos=[a.grad(blue,.80,.50),a.seam(100,ink=(18,18,44)),a.ring(.585,5,gold),a.ring(.500,5,gold)]+[a.emblem(cross,90,.80,.20,gold.mu)])
    g.bare(-.2,.46);s=a.shoes('Fcourt',plum,[((214,186,110),70,gold),((40,190,190),60,sky)]);g.inside(p,s,gap=.002,wide=1,deep=.02)
    feather=a.hip('petal','leaf',130,plum,.040,.955,.80,w1=.060,lift=.004,belt=.985,lines=[(1.,2.4,plum.dyed(k=1.35))],more=a.barbs(plum));a.hip('petal','leaf',50,plum,.040,.955,.80,w1=.060,lift=.004,belt=.985,lines=[(1.,2.4,plum.dyed(k=1.35))],more=a.barbs(plum))
    q=a.hip('shield','shield',90,blue.dyed((44,74,160)),.062,1.03,.84,lift=.013,belt=1.03,lines=[(0,7,gold),(8.5,1.2,gold)])
