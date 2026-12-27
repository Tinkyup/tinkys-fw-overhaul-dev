"""CD_x07: teal breeches that pale into the feathers of her skirt, the row of gold-veined feathers with pink tips under the knee; the feather skirt and its long tails end over the thighs with their tips"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;a.ready({D:[0,34,35,36]});a.deep=.12;g.ready(g.e.named('Body1')[0],[0]);a.drop([34,35,36]);a.coat(0,.80,slim=.38)
    te=g.fabric(870,1090,1420,1560,size=90);aq=g.fabric(640,1100,800,1450,size=60);fe=a.straight([(410,1893),(505,1885),(590,1888),(677,1888),(763,1910),(853,1928)],225,105);gold=g.fabric(1944,760,2040,1400,size=60)
    p=a.pants('tight',te,top=1.03,tuck=.97,hem=.27,decos=[a.grad(aq,.62,.52,k=.55),a.frieze(fe,.62,.44,n=1,r=.070),a.ring(.622,3.4,gold),a.ring(.435,3.4,gold),a.ring(.285,7,gold),a.seam(270,ink=(16,70,74))],most=.012)
    q=g.e.sh[D];v=np.flatnonzero((a.pc()==0)&(q["P"][:,2]<-.02)&(q["P"][:,1]<.93));q["P"][v,2]+=.027;q["done"][v]=True
    g.inside(p,D,[2,5,6,9,10,11,18,19],gap=.007,wide=2,deep=.05)
    Q=g.e.sh[D]['P'];v=np.flatnonzero((a.pc()==2)&(Q[:,2]<-.08)&(Q[:,1]<1.0));Q[v,2]-=.055*np.clip((1.0-Q[v,1])/.10,0,1)*np.clip((-.08-Q[v,2])/.06,0,1);g.e.sh[D]['done'][v]=True   # the point of the flounce behind lies over the back edge of the saddle
