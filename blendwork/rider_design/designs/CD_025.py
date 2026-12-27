"""CD_025: his tunic's blue leaves end over the hips; blue breeches with the tapering beige lines of his skirt, gathered into the boots, a loop of the tunic on the side"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;bd=list(range(18,28));a.ready({D:[3]+bd});a.drop(bd);[a.coat(i,.86,slim=.45) for i in(1,2)]
    a.gone(3,[(700,90,1050,300)])   # a black lining: it would show as a sliver under the leaves when a thigh rises
    blue=g.fabric(1150,640,1350,740,size=90);tan=g.fabric(200,1130,250,1180,size=18).dyed((156,138,114));pale=g.fabric(560,1450,640,1560,size=60)
    zig=lambda c:[(c.put(c.line([(x-24,.482),(x,.80),(x+24,.482)],9),tan,up=.8,ao=.4,aomm=3),c.ink(c.line([(x-24,.482),(x,.80),(x+24,.482)],9),1.,dark(tan))) for x in range(-90,271,72)]
    p=a.pants('straight',blue,hem=.27,decos=[zig,a.field([(-125,.492),(305,.492),(305,.462),(-125,.462)],tan,up=2.),a.ring(.488,2,pale),a.ring(.466,2,pale),a.studs([(x,.440) for x in range(-90,270,40)],7,tan),a.studs([(x,.428) for x in range(-90,270,40)],4,tan),a.ring(.300,6,tan),a.seam(270)],under=[5,6])
    a.tier(3,None,.785,k=.36,on='legs',gap=.007);a.above([1,2],over=[3],gap=.006)
