"""CD_010x: her gown ends short over the thighs with its gold scrollwork and white edge; under it breeches that go from its blue to its pink, with the gold scrolls above her own golden greaves"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;a.ready({D:[0]});a.coat(0,.80,slim=.75,cut=False);g.crop(D,[7,8],.476,below=False)
    blue=g.fabric(560,1200,860,1420,size=120);pink=g.fabric(300,1700,700,1800,size=60);gold=g.fabric(560,300,680,400,size=60);white=g.fabric(1860,150,1980,400,size=90)
    scroll=g.cut(80,1940,1410,2042)
    p=a.pants('tight',blue,hem=.47,decos=[a.grad(pink,.84,.70),a.frieze(scroll,.690,.632,n=2,r=.078)],most=.011,least=.005);g.inside(p,D,[10,11],gap=.003,wide=2);g.inside(p,D,[0],gap=.016,wide=3)
