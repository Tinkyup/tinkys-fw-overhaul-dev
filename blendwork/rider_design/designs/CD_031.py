"""CD_031: brown breeches with the black zigzag of her garter and the lozenge of her skirt, over the black lacing of her shoes; her black panels with the lozenge chains end over the thighs, brown wrap at the hip"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;a.ready({D:[1,2,10,11]});a.drop([2,10,11]);a.coat(1,.80,slim=.6)
    br=g.fabric(150,1350,430,1650,size=110);black=g.fabric(60,2,80,3,size=4) if 0 else g.fabric(460,520,700,560,size=30);gold=g.fabric(1345,1055,1500,1210,size=60);zz=g.cut(232,1045,900,1160);chain=g.cut(950,680,1010,1010,key=(48,42,38),tol=30,soft=30)
    p=a.pants('tight',br,top=1.045,tuck=1.03,bare=(.424,.99),hem=.42,decos=[a.frieze(zz,.62,.575,n=1,r=.075),a.stripe(90,34,black,y0=1.0,y1=.655,edge=(3,gold)),a.emblem(chain,90,.735,.150,r=.09),a.zig(5,.545,.505,2.2,black),a.zig(5,.530,.490,2.2,black),a.seam(270)],most=.012)
    a.over([7,19,20,36,37,38,39,40]);a.hip('wrap','round',92,br,.062,.935,.80,w1=.070,belt=.93,lines=[(5,1.4,black),(9,1.4,black)],stamps=[(g.cut(150,1800,235,1960,key=(110,92,66),tol=22,soft=20),.89,.075,None)])
