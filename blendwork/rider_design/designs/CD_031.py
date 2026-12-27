"""CD_031: brown breeches with the black zigzag of her garter and the lozenge of her skirt, over the black lacing of her shoes; her black panels with the lozenge chains end over the thighs, brown wrap at the hip"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;a.ready({D:[1,2,10,11]});a.drop([10,11]);a.coat(2,.81,slim=.5)
    br=g.fabric(150,1350,430,1650,size=110);black=g.fabric(60,2,80,3,size=4) if 0 else g.fabric(460,520,700,560,size=30);gold=g.fabric(1345,1055,1500,1210,size=60);zz=g.cut(232,1045,900,1160);chain=g.cut(950,680,1010,1010,key=(48,42,38),tol=30,soft=30)
    X=g.e.sh[D];th=np.degrees(np.arctan2(X["P0"][:,0],X["P0"][:,2]))%360;g.e.cover(D,np.flatnonzero((a.pc()==2)&(th>235)&(th<320)))
    p=a.pants('tight',br,top=1.0,tuck=.99,bare=(.424,.99),hem=.42,decos=[a.frieze(zz,.62,.575,n=1,r=.075),a.stripe(90,34,black,y0=.80,y1=.655,edge=(3,gold)),a.emblem(chain,90,.735,.150,r=.09),a.zig(5,.545,.505,2.2,black),a.zig(5,.530,.490,2.2,black),a.seam(270)],most=.012)
    a.tier(1,None,.775,k=.38,top=.955,on=[2],tuck=.04)
    a.gone(1,[(820,1670,1012,2042)])
