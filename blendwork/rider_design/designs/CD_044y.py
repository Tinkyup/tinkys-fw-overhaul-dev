"""CD_044y: navy breeches with a red band of her shawl's faces and white points above the knee, in her blue greaves; the shawl ends over the thighs with its hem"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;C=g.e.named('Cloth')[0];t=[20,21,22,23,26,27,28,29];a.ready({D:[6]+t,C:[0]});a.drop([6]+t);g.crop(C,[0],.965);a.drop([48,50,46,47])
    nv=g.fabric(1660,300,1980,420,size=80);cr=g.fabric(1420,690,1980,740,size=30);red=g.fabric(400,1580,640,1630,size=50)
    face=a.turn(g.cut(348,1172,688,1478),2)
    pan=a.turn(g.cut(340,1124,700,1492),2)
    p=a.pants('tight',nv,top=1.03,tuck=.97,hem=.46,decos=[a.frieze(face,.72,.575,n=2,r=.080,mirror=True),a.ring(.725,4,cr),a.ring(.572,4,cr),a.seam(270)],most=.012,under=[12,13,37,38])
    for n,at in(('front',40),('back',190)):a.front(red,.080,.966,.745,at=at,name=n,kind='square',w1=.090,lift=.020,belt=.965,lines=[(0,4.5,cr)],stamps=[(pan,.838,.186)])
