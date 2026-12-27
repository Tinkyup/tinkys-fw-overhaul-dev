"""CD_002x: breeches in the night blue of her bodice that run into the blue of her skirt with its pale lattice, her own light blue hip cloths, fringe and cords; the blue skirt and the front with its gold clasp end over the thighs; her own boots"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;a.ready({D:[0,1,2,6]});a.drop([2]);g.crop(D,[0],.950);a.coat(6,.80,slim=.5)
    night=g.fabric(1180,1370,1260,1560,size=80);blue=g.fabric(260,960,640,1160,size=140);gold=g.fabric(1090,560,1240,660,size=60);pale=blue.dyed((104,190,232));lat=a.lines(170,1262,790,1424,tol=34)
    loop=a.pick(955,1850,1165,2048)
    p=a.pants('tight',night,top=1.05,hem=.32,close=(.47,-.014),decos=[a.grad(blue,.84,.58),a.frieze(lat,.665,.545,n=1,r=.075),a.seam(270,ink=(16,18,40)),a.ring(.505,5,gold)],most=.012,least=.005)
    g.inside(p,D,[7,8],gap=.002,wide=1,deep=.02)
    a.tier(1,[(15,1440,300,2045),(900,335,1275,480),(1070,195,1110,280),(1770,410,1975,480),(1130,240,1200,340),(1140,300,1190,335),(10,1985,42,2040)],.785,k=.42,top=.905,on=[6],hip=True);a.tier(1,[(315,1700,560,1915),(290,1890,390,1985)],.80,k=.6,top=.93,on=[6])
