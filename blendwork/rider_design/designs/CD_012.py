"""CD_012: close breeches of her night-blue leather that burn into red below, with the red threads and lozenges of her dress; the short front of the dress, and boots with her web lines"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;a.ready({D:[0,1,4,18,19,22]});a.drop([4,18,19,22]);g.crop(D,[0],.99);a.over([7,8,9,10,11,15])
    blue=g.fabric(860,60,900,190,size=40).dyed((36,58,82));red=g.fabric(800,800,1000,900,size=70);line=red.dyed((196,58,84));ink=g.fabric(980,1020,1040,1080,size=40).dyed((30,28,46));night=blue.dyed((28,44,64))
    def threads(c):
        for q,mm in(([(90,.99),(122,.86),(90,.64),(58,.86)],4.),([(90,.95),(112,.86),(90,.70),(68,.86)],2.)):m=c.line(q,mm,True);c.put(m,line,up=.7);c.ink(m,.8,(70,20,40))
        for a0 in(0,180):
            for k in(1,-1):m=c.line([(a0+k*30,1.07),(a0+k*14,.93),(a0+k*26,.83),(a0+k*5,.52)],3.);c.put(m,line,up=.7);c.ink(m,.8,(70,20,40))
    p=a.pants('tight',blue,hem=.38,decos=[a.grad(red,.80,.52),threads,a.seam(270,ink=(20,22,40))],most=.010)
    web=lambda c:[a.zig(4,y,y-.035,3.,line)(c) for y in(.45,.395,.34,.285)]
    a.boots(night,.47,[web],foot='Flow',cuff=(red,.030,[a.ring(.466,2.4,ink),a.ring(.444,2.4,ink)]))
    a.knee('leaf',night,w=.034,y0=.600,y1=.455,lines=[(0,3.,line)],gem=(red.dyed((214,60,90),mu=(60,60,255,255)),.535,.020))
    a.front(blue,.056,1.0,.80,kind=Polygon([(.056,1.0),(.056,.853),(0,.80),(-.056,.853),(-.056,1.0),(0,.945)]),lines=[(0,3.,line)],more=lambda c:[c.put(c.line([(k*.040,1.01),(k*.030,.93),(k*.040,.885),(k*.006,.815)],2.6),line,up=.6) for k in(1,-1)])
