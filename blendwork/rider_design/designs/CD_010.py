"""CD_010: breeches of her blue gown that turn pink below under its gold tracery, with the lozenge band at the knee; her gold flower plates on blue hip petals, the white panel with its bird, white boots with gold"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;low=a.find(-1,1.035);keep=[1,25,33];low=[i for i in low if i not in keep and i>2];a.ready({D:[0,2]+low});a.drop(low);a.drop([2]);g.crop(D,[0],1.07);a.over([3,25,33])
    blue=g.fabric(700,1440,900,1560,size=90).dyed((94,112,200));pink=g.fabric(760,1980,900,2030,size=40);gold=g.fabric(1360,60,1420,180,size=50);white=g.fabric(300,650,420,760,size=60).dyed((238,238,244));lil=g.fabric(1360,1560,1400,1580,size=16).dyed((150,112,186))
    trace=g.cut(730,1800,935,1970,key=(196,112,150),tol=30,soft=20);loz=g.cut(66,406,710,452);bird=g.cut(334,236,446,388,key=(244,243,248),tol=26,soft=18);plate=a.pick(950,700,1390,1160,1100,840)
    p=a.pants('tight',blue,top=1.14,tuck=1.06,hem=.36,decos=[a.grad(pink,.76,.70),a.motif(trace,4,.665,.13,gold.mu,r=.075),a.frieze(loz,.535,.500,n=1,r=.07)],most=.013,least=.007)
    a.boots(white,.46,[a.band(.014,.010,.45,.16,blue,(2.6,gold))],foot='Flow',cuff=(gold,.032,[a.ring(.455,2,blue),a.ring(.435,2,blue)]))
    pal=lambda c:(c.put(c.poly([(-.2,.875),(-.03,.875),(0,.905),(.03,.875),(.2,.875),(.2,.6),(-.2,.6)]),pink),c.put(c.line([(-.2,.875),(-.03,.875),(0,.905),(.03,.875),(.2,.875)],2.6),gold,up=.8))
    a.hip('petal','round',128,blue,.058,1.055,.80,w1=.070,lift=.004,belt=.985,lines=[(0,3.,gold)],more=pal);a.hip('petal','round',52,blue,.052,1.055,.82,w1=.060,lift=.004,belt=.985,lines=[(0,3.,gold)],more=pal)
    a.hip('plate','round',90,blue,.062,1.055,.80,w1=.072,lift=.016,lines=[(0,3.6,gold)],stamps=[(plate,.905,.135,gold.mu)])
    a.front(white,.050,1.07,.82,kind='round',lines=[(0,3.,gold)],stamps=[(bird,.905,.085)])
