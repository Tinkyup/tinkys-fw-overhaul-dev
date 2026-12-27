"""CD_093: dark green breeches with the tan zigzag of her skirt's hem above the knee and the lozenge of her shorts at the side, tucked into her own laced boots; the skirt ends over the thighs with its border"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;a.ready({D:[0,2]});a.drop([2,40]);
    gr=g.fabric(1360,1330,1400,1440,size=50);tan=g.fabric(1300,1236,1460,1246,size=12).dyed((196,160,128));zz=a.straight([(72,973),(180,978),(300,982),(420,979),(519,974)],50,40);sage=g.fabric(150,560,300,850,size=110)
    p=a.pants('tight',gr,hem=.43,decos=[a.stripe(92,22,sage,y0=1.05,y1=.675,edge=(3.5,tan)),a.frieze(zz,.665,.585,n=1,r=.076),a.zig(8,.535,.505,3,tan),a.seam(270)],most=.012,under=[6,7])
    a.tier(0,None,.80,k=.45,on='legs',gap=.011);a.above([37,39,44]);a.above([9])
