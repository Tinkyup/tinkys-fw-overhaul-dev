"""CD_032: plum trousers with the silver lozenge chain of his robe down the side, black boots with a silver edge; the robe and the violet sash end over the thighs with their hems"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;a.ready({D:[0,2,3,4,5,6,7]});a.drop([4,5,6,7]);a.gone(0,[(24,1365,104,1601),(148,583,162,598)]);a.coat(0,.80,slim=.4,cut=False);[a.coat(i,.82,slim=.7) for i in(2,3)]
    pl=g.fabric(370,520,560,760,size=110);black=g.fabric(1040,120,1350,330,size=110);sil=g.fabric(770,1360,812,1580,size=30);ch=g.cut(300,1290,580,2000,key=(46,34,50),tol=24,soft=24);orn=a.lines(1490,1080,1790,1330,tol=22,soft=22)
    lz=lambda c:[(c.put(c.line([(92,y),(92+13,y-.045),(92,y-.09),(92-13,y-.045)],4.5,True),sil,up=.7),) for y in np.arange(1.02,.50,-.09)]
    p=a.pants('straight',pl,hem=.44,decos=[lz,a.seam(270)])
    a.boots(black,.47,[a.band(.014,.009,.42,.14,pl,(3.,sil))],foot='low',cuff=(pl,.035,[a.ring(.466,3,sil),a.ring(.444,3,sil)]))
